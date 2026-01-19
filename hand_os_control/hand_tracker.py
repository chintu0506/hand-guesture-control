# hand_tracker.py
import mediapipe as mp
import cv2

class HandTracker:
    def __init__(self, max_hands=1, detection_confidence=0.7, tracking_confidence=0.7):
        """
        Initialize the Mediapipe Hands module
        """
        self.hands = mp.solutions.hands.Hands(
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )
        self.draw = mp.solutions.drawing_utils

    def get_hands(self, frame):
        """
        Process a BGR frame and return Mediapipe results
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        return results
