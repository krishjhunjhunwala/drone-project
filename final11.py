import time, math, random, queue, cv2, mediapipe as mp, speech_recognition as sr
from pymavlink import mavutil
import keyboard, pyttsx3

# ========== CONFIG ==========
SITL_ADDR = "127.0.0.1"
SITL_PORT = 5762
ARRIVAL_RADIUS = 8.0      # meters for "reached waypoint"
UPDATE_INTERVAL = 0.5     # seconds
SPEED = 10                # m/s speed for all movement commands

# ========== GLOBALS ==========
voice_q = queue.Queue(maxsize=20)
active_mode = None
stop_program = False
home_pos = None           # (lat, lon, alt) recorded after takeoff

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.5,
)
mp_draw = mp.solutions.drawing_utils

tts = pyttsx3.init()
tts.setProperty("rate", 170)


# ---------- SPEAK ----------
def speak(msg: str):
    print("[SPEAK]", msg)
    try:
        tts.say(msg)
        tts.runAndWait()
    except Exception:
        pass


# ---------- CONNECT ----------
def connect_drone():
    print(f"[DRONE] Connecting tcp:{SITL_ADDR}:{SITL_PORT}")
    master = mavutil.mavlink_connection(f"tcp:{SITL_ADDR}:{SITL_PORT}")
    master.wait_heartbeat()
    print("[DRONE] ✅ Connected to system", master.target_system)
    master.set_mode_apm("GUIDED")
    master.arducopter_arm()
    master.motors_armed_wait()
    speak("Drone armed and ready for your commands.")
    return master


def safe_takeoff(master, alt=10):
    """Simple automatic takeoff to given altitude."""
    speak(f"Taking off to {alt} meters for control.")
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,
        0,
        0, 0, 0, 0, 0, 0, alt,
    )
    time.sleep(10)
    speak("Reached takeoff altitude.")


def get_position(master):
    msg = master.recv_match(type="GLOBAL_POSITION_INT", blocking=True, timeout=2)
    if not msg:
        return None
    return msg.lat / 1e7, msg.lon / 1e7, msg.relative_alt / 1000.0


# ---------- VOICE ----------
def voice_callback(recognizer, audio):
    try:
        cmd = recognizer.recognize_google(audio).lower()
        print("[VOICE] Heard:", cmd)
        voice_q.put_nowait(cmd)
    except sr.UnknownValueError:
        # ignore noise
        pass
    except Exception as e:
        print("[VOICE ERROR]", e)


def start_voice_listener():
    r = sr.Recognizer()
    mic = sr.Microphone()
    with mic as src:
        print("[MIC] Calibrating (3s)...")
        r.adjust_for_ambient_noise(src, duration=3)
        print("[MIC] Voice ready.")
    stop_listening = r.listen_in_background(mic, voice_callback)
    return stop_listening


def get_latest_voice(timeout=None):
    try:
        return voice_q.get(timeout=timeout)
    except queue.Empty:
        return None


# ---------- GESTURE ----------
def classify_fingers(hand):
    def up(tip, pip):
        return tip.y < pip.y - 0.02

    index = up(hand.landmark[8], hand.landmark[6])
    mid = up(hand.landmark[12], hand.landmark[10])
    ring = up(hand.landmark[16], hand.landmark[14])
    pinky = up(hand.landmark[20], hand.landmark[18])
    count = sum([index, mid, ring, pinky])
    return count, index, mid, ring, pinky


def detect_gesture(frame):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    res = hands.process(rgb)
    if not res.multi_hand_landmarks:
        return "none", 0
    hand = res.multi_hand_landmarks[0]
    mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)
    count, index, mid, ring, pinky = classify_fingers(hand)
    if count == 0:
        return "hover", count
    if count == 1 and index:
        return "up", count
    if count == 2:
        return "down", count
    if count == 3:
        return "forward", count
    if count == 4:
        return "back", count
    if count >= 5:
        return "left", count
    return "none", count


# ---------- ENVIRONMENT SIM ----------
def simulate_environment(lat, lon):
    """Deterministic fake environment numbers for a given location."""
    rnd = random.Random(int(lat * 1000) ^ int(lon * 1000))
    temp = 20 + rnd.random() * 15       # 20–35 °C
    co2 = 400 + rnd.random() * 300      # 400–700 ppm
    heat_index = rnd.randint(0, 10)     # 0–10
    sound_db = 40 + rnd.random() * 30   # 40–70 dB
    return temp, co2, heat_index, sound_db


def print_env_report(lat, lon, alt, temp, co2, heat_index, sound_db):
    print("\n📍 Waypoint reached:")
    print(f"   Lat: {lat:.6f}, Lon: {lon:.6f}, Alt: {alt:.1f} m")
    print(f"🌡 Temperature: {temp:.2f} °C")
    print(f"🌫 CO₂ Level: {co2:.2f} ppm")
    print(f"🔥 Heat Index: {heat_index}/10")
    print(f"🔊 Sound: {sound_db:.1f} dB\n")
    speak(
        f"At waypoint. Temperature {temp:.1f} degrees. "
        f"CO2 {co2:.0f} P P M. Heat index {heat_index}. "
        f"Sound level {sound_db:.1f} decibels."
    )


# ---------- MISSION / POSITION ----------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def goto_position(master, lat, lon, alt):
    """
    Fly toward lat/lon/alt until within ARRIVAL_RADIUS for a few cycles,
    or a (long) adaptive timeout. Also prints environment when done.
    """
    frame = mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT
    mask = 0b0000111111111000
    lat_int, lon_int = int(lat * 1e7), int(lon * 1e7)

    start_time = time.time()
    first_dist = None
    stable_count = 0

    while True:
        master.mav.set_position_target_global_int_send(
            int(time.time() * 1000) & 0xFFFFFFFF,
            master.target_system,
            master.target_component,
            frame,
            mask,
            lat_int,
            lon_int,
            float(alt),
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
        )

        pos = get_position(master)
        if pos:
            d = haversine(pos[0], pos[1], lat, lon)
            print(f"[TRACK] Dist={d:.1f} m | Alt={pos[2]:.1f}")
            if first_dist is None:
                first_dist = d

            if d <= ARRIVAL_RADIUS:
                stable_count += 1
                if stable_count >= 4:  # stay inside radius for ~2 seconds
                    speak("Reached waypoint.")
                    temp, co2, heat_index, sound_db = simulate_environment(lat, lon)
                    print_env_report(lat, lon, alt, temp, co2, heat_index, sound_db)
                    break
            else:
                stable_count = 0

        # Adaptive timeout only if it’s really taking too long
        if first_dist is not None:
            expected_time = first_dist / max(SPEED, 0.1)
            max_time = max(120, expected_time * 3)
        else:
            max_time = 180

        if time.time() - start_time > max_time:
            print("[MISSION] ⚠ Timeout after long delay. Stopping anyway.")
            temp, co2, heat_index, sound_db = simulate_environment(lat, lon)
            print_env_report(lat, lon, alt, temp, co2, heat_index, sound_db)
            break

        time.sleep(UPDATE_INTERVAL)


# ---------- LAND ----------
def land(master):
    speak("Landing and disarming.")
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_NAV_LAND,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
    )
    time.sleep(10)
    master.arducopter_disarm()
    speak("Drone disarmed.")
    global stop_program
    stop_program = True


# ---------- MODES ----------
def action_mode(master):
    speak("Action mode active. Gesture control on.")
    cap = cv2.VideoCapture(0)

    def send_velocity(vx, vy, vz):
        master.mav.set_position_target_local_ned_send(
            0,
            master.target_system,
            master.target_component,
            mavutil.mavlink.MAV_FRAME_LOCAL_NED,
            0b0000111111000111,
            0,
            0,
            0,
            vx,
            vy,
            vz,
            0,
            0,
            0,
            0,
            0,
        )

    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        gesture, fingers = detect_gesture(frame)
        cv2.putText(
            frame,
            f"Gesture: {gesture} | Fingers: {fingers}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2,
        )
        cv2.imshow("Action Mode - Gesture Control", frame)

        if gesture == "up":
            send_velocity(0, 0, -SPEED)
        elif gesture == "down":
            send_velocity(0, 0, SPEED)
        elif gesture == "forward":
            send_velocity(SPEED, 0, 0)
        elif gesture == "back":
            send_velocity(-SPEED, 0, 0)
        elif gesture == "left":
            send_velocity(0, -SPEED, 0)
        elif gesture == "hover":
            send_velocity(0, 0, 0)

        cmd = get_latest_voice(timeout=0.01)
        if cmd:
            if "stop" in cmd:
                speak("Stopping gesture mode, hovering now.")
                send_velocity(0, 0, 0)
                break
            elif "land" in cmd:
                land(master)
                cap.release()
                cv2.destroyAllWindows()
                return

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
        time.sleep(0.05)

    cap.release()
    cv2.destroyAllWindows()
    speak("Action mode ended.")


def manual_mode(master):
    speak("Manual control active. Use U D L R F B keys.")

    def send_velocity(vx, vy, vz):
        master.mav.set_position_target_local_ned_send(
            0,
            master.target_system,
            master.target_component,
            mavutil.mavlink.MAV_FRAME_LOCAL_NED,
            0b0000111111000111,
            0,
            0,
            0,
            vx,
            vy,
            vz,
            0,
            0,
            0,
            0,
            0,
        )

    while True:
        if keyboard.is_pressed("u"):
            send_velocity(0, 0, -SPEED)
        elif keyboard.is_pressed("d"):
            send_velocity(0, 0, SPEED)
        elif keyboard.is_pressed("l"):
            send_velocity(0, -SPEED, 0)
        elif keyboard.is_pressed("r"):
            send_velocity(0, SPEED, 0)
        elif keyboard.is_pressed("f"):
            send_velocity(SPEED, 0, 0)
        elif keyboard.is_pressed("b"):
            send_velocity(-SPEED, 0, 0)
        else:
            send_velocity(0, 0, 0)

        cmd = get_latest_voice(timeout=0.01)
        if cmd:
            if "stop" in cmd:
                speak("Manual mode stopped, hovering now.")
                send_velocity(0, 0, 0)
                break
            elif "land" in cmd:
                land(master)
                return
        time.sleep(0.05)


def mission_mode(master):
    global home_pos
    speak("Mission mode started. Show QR code 'lat,lon,alt'.")
    detector = cv2.QRCodeDetector()
    cap = cv2.VideoCapture(0)
    wp = None

    # --- Scan QR ---
    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            continue
        try:
            data, bbox, _ = detector.detectAndDecode(frame)
        except cv2.error:
            continue

        cv2.imshow("QR Mission", frame)

        if data:
            try:
                p = [float(x.strip()) for x in data.split(",")]
                if len(p) == 3:
                    wp = (p[0], p[1], p[2])
                    speak("Waypoint received.")
                    break
            except Exception:
                pass

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

    if not wp:
        speak("No valid QR detected. Exiting mission mode.")
        return

    # --- Fly to waypoint & report env ---
    lat, lon, alt = wp
    goto_position(master, lat, lon, alt)

    speak("Say complete to return home or land to finish.")

    # --- Wait for 'complete' or 'land' ---
    while True:
        cmd = get_latest_voice(timeout=0.5)
        if not cmd:
            continue
        if "land" in cmd:
            land(master)
            return
        if "complete" in cmd:
            speak("Mission complete. Returning home and hovering at fifty meters.")
            if home_pos is not None:
                h_lat, h_lon, _ = home_pos
                goto_position(master, h_lat, h_lon, 50.0)
                speak("Holding position at fifty metres. Mission mode deactivated.")
            else:
                # no recorded home – fallback to RTL then adjust altitude
                master.set_mode_apm("RTL")
                time.sleep(20)
                pos = get_position(master)
                if pos:
                    goto_position(master, pos[0], pos[1], 50.0)
                    speak("Holding position at fifty metres. Mission mode deactivated.")
            break


# ---------- MAIN ----------
def main():
    global active_mode, home_pos
    master = connect_drone()
    safe_takeoff(master, 10)

    # record home after takeoff
    home_pos = get_position(master)
    print("[HOME] Recorded home position:", home_pos)

    listener = start_voice_listener()
    speak("Voice control ready. Say action, manual, mission, or land.")
    print("\n===== VOICE DRONE CONTROLLER READY =====\n")

    while not stop_program:
        cmd = get_latest_voice(timeout=0.1)
        if not cmd:
            continue
        if "land" in cmd:
            land(master)
            break

        if active_mode is None:
            if "action" in cmd:
                active_mode = "action"
                action_mode(master)
                active_mode = None
            elif "manual" in cmd:
                active_mode = "manual"
                manual_mode(master)
                active_mode = None
            elif "mission" in cmd:
                active_mode = "mission"
                mission_mode(master)
                active_mode = None

    speak("Program finished.")
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
