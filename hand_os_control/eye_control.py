# eye_control.py
import cv2
import time
import mediapipe as mp
import numpy as np
import pyautogui

class EyeController:
    def __init__(self):
        # ---------------- Mediapipe Face Mesh ----------------
        self.face = mp.solutions.face_mesh.FaceMesh(
            refine_landmarks=True,
            max_num_faces=1,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )

        # Left & Right eye landmark indices (for EAR)
        self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]

        # Timing
        self.last_action = 0
        self.COOLDOWN = 1.2  # prevent multiple triggers
        self.BLINK_TIME = 0.18
        self.blink_start = None

    # ---------------- Eye Aspect Ratio (EAR) ----------------
    def ear(self, eye, lm):
        """Compute Eye Aspect Ratio"""
        p = lambda i: np.array([lm[i].x, lm[i].y])

        v1 = np.linalg.norm(p(eye[1]) - p(eye[5]))
        v2 = np.linalg.norm(p(eye[2]) - p(eye[4]))
        h = np.linalg.norm(p(eye[0]) - p(eye[3]))

        return (v1 + v2) / (2.0 * h)

    # ---------------- Process Frame ----------------
    def process(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        res = self.face.process(rgb)

        if not res.multi_face_landmarks:
            return

        lm = res.multi_face_landmarks[0].landmark

        left_ear = self.ear(self.LEFT_EYE, lm)
        right_ear = self.ear(self.RIGHT_EYE, lm)

        # Debug display
        cv2.putText(frame, f"L:{left_ear:.2f} R:{right_ear:.2f}",
                    (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

        TH = 0.20
        now = time.time()

        # Cooldown check
        if now - self.last_action < self.COOLDOWN:
            return

        # ---------------- LEFT EYE BLINK → CLOSE WINDOW ----------------
        if left_ear < TH and right_ear > TH:
            if self.blink_start is None:
                self.blink_start = now
            elif now - self.blink_start >= self.BLINK_TIME:
                pyautogui.hotkey('command', 'w')
                self.last_action = now
                self.blink_start = None

        # ---------------- BOTH EYES BLINK → SWITCH RECENT APPS ----------------
        elif left_ear < TH and right_ear < TH:
            if self.blink_start is None:
                self.blink_start = now
            elif now - self.blink_start >= self.BLINK_TIME:
                pyautogui.hotkey('command', 'tab')
                self.last_action = now
                self.blink_start = None

        else:
            self.blink_start = None
