import cv2
import mediapipe as mp


class HandTracker:

    def __init__(self):

        self.mpHands = mp.solutions.hands

        self.hands = self.mpHands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )

        self.mpDraw = mp.solutions.drawing_utils


    def detect(self, img):

        rgb = cv2.cvtColor(
            img,
            cv2.COLOR_BGR2RGB
        )

        result = self.hands.process(rgb)

        landmarks = []

        if result.multi_hand_landmarks:

            hand = result.multi_hand_landmarks[0]

            self.mpDraw.draw_landmarks(
                img,
                hand,
                self.mpHands.HAND_CONNECTIONS
            )

            h, w, _ = img.shape

            for lm in hand.landmark:

                x = int(lm.x * w)
                y = int(lm.y * h)

                landmarks.append((x, y))

        return img, landmarks