def detect_gesture(landmarks):

    if not landmarks:
        return "NONE"

    tips = [8, 12, 16, 20]
    fingers = []

    for tip in tips:
        if landmarks[tip][1] < landmarks[tip - 2][1]:
            fingers.append(1)
        else:
            fingers.append(0)

    total = sum(fingers)

    if total == 0:
        return "FIST"

    elif total >= 4:
        return "OPEN"

    elif fingers[0] == 1 and total == 1:
        return "INDEX"

    return "UNKNOWN"