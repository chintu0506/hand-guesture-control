# os_control.py
import pyautogui

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0  # ultra-smooth, no lag

# ---------------- MOUSE ----------------
def move_mouse(x, y):
    screen_w, screen_h = pyautogui.size()
    pyautogui.moveTo(
        int(x * screen_w),
        int(y * screen_h),
        duration=0
    )

def click():
    pyautogui.click()

# ---------------- WINDOW / APP ----------------
def close_window():
    pyautogui.hotkey("command", "w")

def quit_app():
    pyautogui.hotkey("command", "q")

# ---------------- DESKTOP CONTROL ----------------
def next_desktop():
    pyautogui.hotkey("ctrl", "right")

def prev_desktop():
    pyautogui.hotkey("ctrl", "left")
