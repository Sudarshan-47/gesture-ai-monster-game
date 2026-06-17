def detect_gesture(landmarks):

    if len(landmarks) == 0:
        return "None"

    # finger tip y positions
    tips = [8,12,16,20]

    fingers = []

    for tip in tips:
        if landmarks[tip][1] < landmarks[tip-2][1]:
            fingers.append(1)
        else:
            fingers.append(0)

    total = sum(fingers)

    if total == 0:
        return "FIST"
    elif total == 4:
        return "OPEN"
    elif fingers[0] == 1 and sum(fingers)==1:
        return "POINT"
    else:
        return "UNKNOWN"
