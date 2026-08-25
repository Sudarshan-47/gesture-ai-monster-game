import cv2
import random
import pygame
import os

from PIL import Image, ImageDraw, ImageFont

from hand_tracker import HandTracker
from gesture_logic import detect_gesture


# ============================================================
# PYGAME
# ============================================================

pygame.init()

try:
    pygame.mixer.init()
except Exception as e:
    print("Audio initialization warning:", e)


# ============================================================
# EMOJI / TEXT
# ============================================================

try:
    emoji_font = ImageFont.truetype(
        "C:/Windows/Fonts/seguiemj.ttf",
        28
    )
except Exception:
    emoji_font = ImageFont.truetype(
        "C:/Windows/Fonts/arial.ttf",
        24
    )


def draw_pil_text(
    img,
    text,
    position,
    font,
    fill=(255, 255, 255)
):
    """
    Draw Unicode/emoji text using Pillow.
    This allows the ✋ symbol to display correctly.
    """

    rgb = cv2.cvtColor(
        img,
        cv2.COLOR_BGR2RGB
    )

    pil_img = Image.fromarray(rgb)

    draw = ImageDraw.Draw(pil_img)

    draw.text(
        position,
        text,
        font=font,
        fill=fill
    )

    result = cv2.cvtColor(
        __import__("numpy").array(pil_img),
        cv2.COLOR_RGB2BGR
    )

    img[:, :] = result


# ============================================================
# SOUND
# ============================================================

def load_sound(path):

    try:

        if os.path.exists(path):

            return pygame.mixer.Sound(path)

        print("Sound file not found:", path)

    except Exception as e:

        print("Sound error:", e)

    return None


coin_sound = load_sound("sound/coin.wav")
hit_sound = load_sound("sound/hit.wav")

music1 = "music/bg.mp3"
music2 = "music/level2.mp3"

music_playing = False


# ============================================================
# CAMERA
# ============================================================

cap = cv2.VideoCapture(0)

cap.set(
    cv2.CAP_PROP_FRAME_WIDTH,
    1280
)

cap.set(
    cv2.CAP_PROP_FRAME_HEIGHT,
    720
)

cap.set(
    cv2.CAP_PROP_FPS,
    30
)


if not cap.isOpened():

    print("ERROR: Camera could not be opened.")

    pygame.quit()

    exit()


# ============================================================
# HAND TRACKER
# ============================================================

tracker = HandTracker()


# ============================================================
# GAME STATE
# ============================================================

bx = 800
by = 350

smooth_x = 800.0
smooth_y = 350.0

# Lower = smoother
# Higher = faster response
SMOOTHING = 0.32

game_running = False
game_over = False
ready_to_start = True

score = 0
level = 1


# ============================================================
# GAME OBJECTS
# ============================================================

def create_monsters():

    return [
        [
            random.randint(850, 1400),
            random.randint(80, 650)
        ]
        for _ in range(3)
    ]


def create_coins():

    return [
        [
            random.randint(850, 1400),
            random.randint(80, 650)
        ]
        for _ in range(2)
    ]


monsters = create_monsters()

coins = create_coins()


# ============================================================
# BACKGROUND PARTICLES
# ============================================================

bg_particles = [
    [
        random.randint(350, 1500),
        random.randint(0, 720),
        random.randint(1, 3)
    ]
    for _ in range(30)
]


# ============================================================
# BACKGROUND
# ============================================================

def draw_monster_bg(img, current_level):

    if current_level == 1:

        base = (20, 20, 20)

    else:

        base = (10, 0, 50)


    cv2.rectangle(
        img,
        (350, 0),
        (img.shape[1], img.shape[0]),
        base,
        -1
    )


    for particle in bg_particles:

        particle[0] -= particle[2]


        if particle[0] < 350:

            particle[0] = random.randint(
                1000,
                1500
            )

            particle[1] = random.randint(
                0,
                720
            )


        cv2.circle(
            img,
            (
                int(particle[0]),
                int(particle[1])
            ),
            7,
            (0, 0, 255),
            -1
        )


        cv2.circle(
            img,
            (
                int(particle[0]),
                int(particle[1])
            ),
            3,
            (255, 255, 255),
            -1
        )


# ============================================================
# PLAYER
# ============================================================

def draw_toy(img, x, y):

    x = int(x)
    y = int(y)


    # Body

    cv2.circle(
        img,
        (x, y),
        18,
        (0, 200, 255),
        -1
    )


    # Wheels

    cv2.circle(
        img,
        (x - 12, y + 18),
        6,
        (40, 40, 40),
        -1
    )


    cv2.circle(
        img,
        (x + 12, y + 18),
        6,
        (40, 40, 40),
        -1
    )


    # Eyes

    cv2.circle(
        img,
        (x - 6, y - 5),
        3,
        (0, 0, 0),
        -1
    )


    cv2.circle(
        img,
        (x + 6, y - 5),
        3,
        (0, 0, 0),
        -1
    )


# ============================================================
# MUSIC
# ============================================================

def play_music(current_level):

    global music_playing

    if music_playing:

        return


    try:

        music_file = (
            music1
            if current_level == 1
            else music2
        )


        if os.path.exists(music_file):

            pygame.mixer.music.load(
                music_file
            )

            pygame.mixer.music.set_volume(
                0.4
            )

            pygame.mixer.music.play(-1)

            music_playing = True

    except Exception as e:

        print(
            "Music error:",
            e
        )


def stop_music():

    global music_playing

    try:

        pygame.mixer.music.stop()

    except Exception:

        pass

    music_playing = False


# ============================================================
# RESET
# ============================================================

def reset_game():

    global bx
    global by
    global smooth_x
    global smooth_y

    global game_running
    global game_over
    global ready_to_start

    global score
    global level

    global monsters
    global coins


    bx = 800
    by = 350

    smooth_x = 800.0
    smooth_y = 350.0

    game_running = False
    game_over = False
    ready_to_start = True

    score = 0
    level = 1

    monsters = create_monsters()
    coins = create_coins()

    stop_music()


# ============================================================
# WINDOW
# ============================================================

cv2.namedWindow(
    "Gesture Game",
    cv2.WINDOW_NORMAL
)

cv2.setWindowProperty(
    "Gesture Game",
    cv2.WND_PROP_FULLSCREEN,
    cv2.WINDOW_FULLSCREEN
)


# ============================================================
# MAIN LOOP
# ============================================================

while True:

    # ========================================================
    # CAMERA
    # ========================================================

    ok, img = cap.read()


    if not ok:

        print(
            "ERROR: Could not read camera frame."
        )

        break


    # Mirror camera

    img = cv2.flip(
        img,
        1
    )


    h, w, _ = img.shape


    # ========================================================
    # LEFT PANEL
    # ========================================================

    for i in range(350):

        cv2.line(
            img,
            (i, 0),
            (i, h),
            (
                i // 2,
                0,
                60 + i // 4
            ),
            1
        )


    # ========================================================
    # HAND TRACKING
    # ========================================================

    img, landmarks = tracker.detect(img)


    # ========================================================
    # GESTURE
    # ========================================================

    current_gesture = detect_gesture(
        landmarks
    )


    # ========================================================
    # GESTURE CONTROL
    # ========================================================

    if landmarks:

        # ----------------------------------------------------
        # INDEX = RESTART
        # ----------------------------------------------------

        if (
            current_gesture == "INDEX"
            and game_over
        ):

            reset_game()


        # ----------------------------------------------------
        # FIST = PAUSE
        # ----------------------------------------------------

        elif current_gesture == "FIST":

            game_running = False

            ready_to_start = True

            stop_music()


        # ----------------------------------------------------
        # OPEN PALM = START
        # ----------------------------------------------------

        elif (
            current_gesture == "OPEN"
            and ready_to_start
            and not game_over
        ):

            game_running = True

            ready_to_start = False

            play_music(level)


        # ----------------------------------------------------
        # OPEN PALM = MOVE
        # ----------------------------------------------------

        elif (
            current_gesture == "OPEN"
            and game_running
            and not game_over
        ):

            # =================================================
            # PALM CENTER
            # =================================================

            palm_points = [
                landmarks[0],
                landmarks[5],
                landmarks[9],
                landmarks[13],
                landmarks[17]
            ]


            palm_x = sum(
                point[0]
                for point in palm_points
            ) / len(palm_points)


            palm_y = sum(
                point[1]
                for point in palm_points
            ) / len(palm_points)


            # =================================================
            # GAME AREA
            # =================================================

            game_left = 350
            game_right = w - 35

            game_top = 40
            game_bottom = h - 35


            # =================================================
            # MAP PALM TO GAME
            # =================================================

            target_x = (
                game_left
                +
                (palm_x / w)
                *
                (game_right - game_left)
            )


            target_y = (
                game_top
                +
                (palm_y / h)
                *
                (game_bottom - game_top)
            )


            # =================================================
            # SMOOTHING
            # =================================================

            smooth_x = (
                smooth_x
                * (1 - SMOOTHING)
                +
                target_x
                * SMOOTHING
            )


            smooth_y = (
                smooth_y
                * (1 - SMOOTHING)
                +
                target_y
                * SMOOTHING
            )


            # =================================================
            # PLAYER POSITION
            # =================================================

            bx = int(smooth_x)

            by = int(smooth_y)


            # =================================================
            # LIMIT PLAYER
            # =================================================

            bx = max(
                game_left + 25,
                min(
                    bx,
                    game_right - 25
                )
            )


            by = max(
                game_top + 25,
                min(
                    by,
                    game_bottom - 25
                )
            )


    # ========================================================
    # LEVEL
    # ========================================================

    if level == 1:

        speed = 6
        points = 1

    else:

        speed = 10
        points = 2


    # ========================================================
    # LEVEL UP
    # ========================================================

    if (
        score >= 30
        and level == 1
    ):

        level = 2

        stop_music()

        play_music(level)


    # ========================================================
    # BACKGROUND
    # ========================================================

    draw_monster_bg(
        img,
        level
    )


    # ========================================================
    # MOVE OBJECTS
    # ========================================================

    if (
        game_running
        and not game_over
    ):

        # ----------------------------------------------------
        # MONSTERS
        # ----------------------------------------------------

        for monster in monsters:

            monster[0] -= speed


            if monster[0] < 380:

                monster[0] = random.randint(
                    1000,
                    1400
                )

                monster[1] = random.randint(
                    80,
                    650
                )


        # ----------------------------------------------------
        # COINS
        # ----------------------------------------------------

        for coin in coins:

            coin[0] -= speed


            if coin[0] < 380:

                coin[0] = random.randint(
                    1000,
                    1400
                )

                coin[1] = random.randint(
                    80,
                    650
                )


    # ========================================================
    # MONSTERS
    # ========================================================

    for monster in monsters:

        mx = int(monster[0])
        my = int(monster[1])


        cv2.circle(
            img,
            (mx, my),
            26,
            (0, 0, 200),
            -1
        )


        cv2.circle(
            img,
            (mx - 9, my - 6),
            5,
            (255, 255, 255),
            -1
        )


        cv2.circle(
            img,
            (mx + 9, my - 6),
            5,
            (255, 255, 255),
            -1
        )


        # ----------------------------------------------------
        # COLLISION
        # ----------------------------------------------------

        if (
            game_running
            and not game_over
            and abs(bx - mx) < 35
            and abs(by - my) < 35
        ):

            game_over = True

            game_running = False

            if hit_sound:

                hit_sound.play()

            stop_music()


    # ========================================================
    # COINS
    # ========================================================

    for coin in coins:

        cx = int(coin[0])
        cy = int(coin[1])


        # ----------------------------------------------------
        # LEVEL 1
        # ----------------------------------------------------

        if level == 1:

            cv2.circle(
                img,
                (cx, cy),
                18,
                (0, 255, 255),
                -1
            )


            cv2.putText(
                img,
                "₹",
                (cx - 8, cy + 7),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 0),
                2
            )


        # ----------------------------------------------------
        # LEVEL 2
        # ----------------------------------------------------

        else:

            cv2.rectangle(
                img,
                (cx - 20, cy - 12),
                (cx + 20, cy + 12),
                (0, 200, 0),
                -1
            )


            cv2.putText(
                img,
                "$",
                (cx - 10, cy + 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2
            )


        # ----------------------------------------------------
        # COIN COLLISION
        # ----------------------------------------------------

        if (
            game_running
            and not game_over
            and abs(bx - cx) < 30
            and abs(by - cy) < 30
        ):

            score += points


            if coin_sound:

                coin_sound.play()


            coin[0] = random.randint(
                1000,
                1400
            )

            coin[1] = random.randint(
                80,
                650
            )


    # ========================================================
    # PLAYER
    # ========================================================

    draw_toy(
        img,
        bx,
        by
    )


    # ========================================================
    # UI
    # ========================================================

    cv2.putText(
        img,
        "GESTURE MONSTER GAME",
        (40, 60),
        cv2.FONT_HERSHEY_DUPLEX,
        1.1,
        (255, 255, 255),
        3
    )


    cv2.putText(
        img,
        "Score: " + str(score),
        (40, 130),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 255),
        2
    )


    cv2.putText(
        img,
        "LEVEL " + str(level),
        (40, 180),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 255, 255),
        2
    )


    # ========================================================
    # GESTURE STATUS
    # ========================================================

    cv2.putText(
        img,
        "Gesture: " + current_gesture,
        (40, 225),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (0, 255, 0),
        2
    )


    # ========================================================
    # INSTRUCTIONS
    # ========================================================

    if not game_running and not game_over:

        draw_pil_text(
            img,
            "✋  OPEN PALM = START / MOVE",
            (35, 270),
            emoji_font
        )


        cv2.putText(
            img,
            "FIST = PAUSE",
            (40, 320),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )


        cv2.putText(
            img,
            "INDEX = RESTART",
            (40, 355),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )


    # ========================================================
    # GAME RUNNING INSTRUCTION
    # ========================================================

    if game_running and not game_over:

        draw_pil_text(
            img,
            "✋  MOVE YOUR PALM",
            (40, 270),
            emoji_font
        )


    # ========================================================
    # PAUSED
    # ========================================================

    if (
        not game_running
        and not game_over
        and not ready_to_start
    ):

        cv2.putText(
            img,
            "PAUSED",
            (560, 350),
            cv2.FONT_HERSHEY_SIMPLEX,
            2,
            (0, 255, 255),
            4
        )


    # ========================================================
    # GAME OVER
    # ========================================================

    if game_over:

        cv2.putText(
            img,
            "GAME OVER",
            (500, 300),
            cv2.FONT_HERSHEY_SIMPLEX,
            2.2,
            (0, 0, 255),
            5
        )


        draw_pil_text(
            img,
            "☝  INDEX FINGER = RESTART",
            (380, 450),
            emoji_font
        )


    # ========================================================
    # DISPLAY
    # ========================================================

    cv2.imshow(
        "Gesture Game",
        img
    )


    # ========================================================
    # ESC
    # ========================================================

    key = cv2.waitKey(1) & 0xFF


    if key == 27:

        break


# ============================================================
# CLEANUP
# ============================================================

cap.release()

tracker.hands.close()

cv2.destroyAllWindows()

stop_music()

pygame.quit()

