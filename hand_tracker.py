import cv2
import mediapipe as mp

class HandTracker:
    def __init__(self):
        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(max_num_hands=1)
        self.mpDraw = mp.solutions.drawing_utils

    def detect(self, img):
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        result = self.hands.process(rgb)

        landmarks = []

        if result.multi_hand_landmarks:
            for hand in result.multi_hand_landmarks:
                self.mpDraw.draw_landmarks(img, hand, self.mpHands.HAND_CONNECTIONS)
                for lm in hand.landmark:
                    h, w, _ = img.shape
                    landmarks.append((int(lm.x*w), int(lm.y*h)))

        return img, landmarks
