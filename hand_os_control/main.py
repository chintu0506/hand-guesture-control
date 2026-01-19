import cv2
import time
import mediapipe as mp
import pyautogui
from eye_control import EyeController

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

# ---------------- DESKTOP CONTROL ----------------
def switch_desktop(direction):
    if direction == "LEFT":
        q.hotkey("ctrl", "right")  # macOS virtual desktops
    elif direction == "RIGHT":
        pyautogui.hotkey("ctrl", "left")

def quit_app():
    pyautogui.hotkey("command", "q")

def move_mouse(x, y):
    sw, sh = pyautogui.size()
    pyautogui.moveTo(int(x * sw), int(y * sh), duration=0)

# ---------------- MEDIAPIPE ----------------
cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# ---------------- EYE CONTROLLER ----------------
eye_controller = EyeController()

# ---------------- PARAMETERS ----------------
CLICK_DELAY = 0.6
SMOOTHING = 0.35
SWIPE_HOLD = 0.25
SWIPE_DIST = 0.08
SWIPE_COOLDOWN = 0.6
SCROLL_SENSITIVITY = 5
BUFFER_SIZE = 3

# ---------------- STATE ----------------
last_click = 0
prev_x, prev_y = None, None
swipe_mode = False
swipe_center = None
swipe_start_time = None
last_swipe = 0
scroll_mode = False
scroll_start_y = None
scroll_last = 0
SCROLL_BUFFER = []

# ---------------- GESTURES ----------------
def count_fingers(lm):
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    fingers = 0
    for tip, pip in zip(tips, pips):
        if lm[tip].y < lm[pip].y:
            fingers += 1
    return fingers

def is_fist(lm):
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    return all(lm[tip].y > lm[pip].y for tip, pip in zip(tips, pips))

def is_pinch(lm):
    return ((lm[4].x - lm[8].x)**2 + (lm[4].y - lm[8].y)**2)**0.5 < 0.035

def is_one_finger(lm):
    return count_fingers(lm) == 1

def is_two_fingers(lm):
    return count_fingers(lm) == 2

def is_three_fingers(lm):
    return count_fingers(lm) == 3

def is_five_fingers(lm):
    return count_fingers(lm) == 5

# ---------------- MAIN LOOP ----------------
print("Hand & Eye OS Control Started : ESC to quit")

while True:
    ok, frame = cap.read()
    if not ok:
        break

    frame = cv2.flip(frame, 1)
    eye_controller.process(frame)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    h, w, _ = frame.shape

    if result.multi_hand_landmarks:
        hand = result.multi_hand_landmarks[0]
        lm = hand.landmark
        mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

        # ---------------- FIST → QUIT ----------------
        if is_fist(lm):
            quit_app()


        # ---------------- FIVE FINGERS → LOCK MOUSE ----------------
        if is_five_fingers(lm):
            prev_x, prev_y = None, None
            # skip mouse move
        else:
            # ---------------- ONE FINGER → MOVE MOUSE ----------------
            if is_one_finger(lm):
                x, y = lm[8].x, lm[8].y
                sw, sh = pyautogui.size()
                mx = prev_x + SMOOTHING * ((x * sw) - (prev_x if prev_x else x*sw)) if prev_x else x*sw
                my = prev_y + SMOOTHING * ((y * sh) - (prev_y if prev_y else y*sh)) if prev_y else y*sh
                move_mouse(mx / sw, my / sh)
                prev_x, prev_y = mx, my
            else:
                prev_x, prev_y = None, None

        # ---------------- PINCH → CLICK ----------------
        if is_pinch(lm) and time.time() - last_click > CLICK_DELAY:
            pyautogui.click()
            last_click = time.time()

        # ---------------- TWO FINGERS → SCROLL ----------------
        if is_two_fingers(lm):
            scroll_mode = True
            palm_y = (lm[0].y + lm[9].y)/2
            SCROLL_BUFFER.append(palm_y)
            if len(SCROLL_BUFFER) > BUFFER_SIZE:
                SCROLL_BUFFER.pop(0)
            avg_y = sum(SCROLL_BUFFER)/len(SCROLL_BUFFER)
            if scroll_start_y is None:
                scroll_start_y = avg_y
            dy = avg_y - scroll_start_y
            if abs(dy) > 0.01 and time.time() - scroll_last > 0.03:
                step = max(min(int(-dy * SCROLL_SENSITIVITY * 100), 20), -20)
                pyautogui.scroll(step)
                scroll_start_y = avg_y
                scroll_last = time.time()
        else:
            scroll_mode = False
            scroll_start_y = None
            SCROLL_BUFFER.clear()

        # ---------------- THREE FINGERS → SWIPE DESKTOP ----------------
        if is_three_fingers(lm):
            palm_x = (lm[0].x + lm[9].x)/2
            if not swipe_mode:
                swipe_mode = True
                swipe_center = palm_x
                swipe_start_time = time.time()
            dx = palm_x - swipe_center
            elapsed = time.time() - swipe_start_time
            if elapsed >= SWIPE_HOLD and abs(dx) > SWIPE_DIST and time.time() - last_swipe > SWIPE_COOLDOWN:
                switch_desktop("RIGHT" if dx > 0 else "LEFT")
                last_swipe = time.time()
                swipe_center = palm_x
                swipe_start_time = time.time()
        else:
            swipe_mode = False
            swipe_center = None
            swipe_start_time = None

    # ---------------- UI OVERLAY ----------------
    cv2.rectangle(frame, (10, 10), (500, 200), (0,0,0), -1)
    cv2.putText(frame, "HAND & EYE OS CONTROL", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,255), 2)
    cv2.putText(frame, "Index Finger      : Mouse", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
    cv2.putText(frame, "Pinch             : Click", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
    cv2.putText(frame, "Fist              : Quit App", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
    cv2.putText(frame, "Five Fingers      : Lock Mouse", (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
    cv2.putText(frame, "Two Fingers       : Scroll", (20, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
    cv2.putText(frame, "Three Fingers     : Swipe Desktop", (20, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
    cv2.putText(frame, "Eye Blinks        : Close/Switch Apps", (20, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)

    cv2.imshow("Hand & Eye OS Control (macOS)", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
