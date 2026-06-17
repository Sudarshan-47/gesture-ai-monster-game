import cv2, mediapipe as mp, random, pygame

# ---------- SOUND ----------
pygame.mixer.init()

def load_s(p):
    try: return pygame.mixer.Sound(p)
    except: return None

coin_sound=load_s("sound/coin.wav")
hit_sound=load_s("sound/hit.wav")

music1="music/bg.mp3"
music2="music/level2.mp3"
music_playing=False

# ---------- CAMERA ----------
cap=cv2.VideoCapture(0)
cap.set(3,1280)
cap.set(4,720)

# ---------- MEDIAPIPE ----------
print("MP:", mp)
import sys
print(sys.executable)

mpHands = mp.solutions.hands
hands = mpHands.Hands(max_num_hands=1)
mpDraw = mp.solutions.drawing_utils

# ---------- GAME STATE ----------
bx,by=650,350
game_running=False
game_over=False
score=0
level=1
ready_to_start=True

monsters=[[random.randint(700,1200),random.randint(80,650)] for _ in range(3)]
coins=[[random.randint(700,1200),random.randint(80,650)] for _ in range(2)]

# ---------- MONSTER LIVE BACKGROUND ----------
bg_particles=[[random.randint(350,1500),random.randint(0,720),random.randint(1,3)] for _ in range(30)]

def draw_monster_bg(img, level):

    base=(20,20,20) if level==1 else (10,0,50)
    cv2.rectangle(img,(350,0),(1600,900),base,-1)

    for p in bg_particles:
        p[0]-=p[2]
        if p[0]<350:
            p[0]=random.randint(1200,1500)
            p[1]=random.randint(0,720)

        # glowing monster eye
        cv2.circle(img,(p[0],p[1]),7,(0,0,255),-1)
        cv2.circle(img,(p[0],p[1]),3,(255,255,255),-1)

# ---------- HAND STATE ----------
def hand_state(lm):
    tips=[8,12,16,20]
    fingers=[1 if lm[t][1]<lm[t-2][1] else 0 for t in tips]
    total=sum(fingers)
    if total>=3: return "OPEN"
    if total==0: return "FIST"
    if fingers[0]==1 and total==1: return "INDEX"
    return "OTHER"

# ---------- TOY PLAYER ----------
def draw_toy(img,x,y):
    cv2.circle(img,(x,y),18,(0,200,255),-1)
    cv2.circle(img,(x-12,y+18),6,(40,40,40),-1)
    cv2.circle(img,(x+12,y+18),6,(40,40,40),-1)
    cv2.circle(img,(x-6,y-5),3,(0,0,0),-1)
    cv2.circle(img,(x+6,y-5),3,(0,0,0),-1)

# ---------- FULLSCREEN ----------
cv2.namedWindow("Gesture Game",cv2.WINDOW_NORMAL)
cv2.setWindowProperty("Gesture Game",
                      cv2.WND_PROP_FULLSCREEN,
                      cv2.WINDOW_FULLSCREEN)

# ================= LOOP =================
while True:

    ok,img=cap.read()
    if not ok: break
    img=cv2.flip(img,1)

    # ---------- COOL LEFT PANEL ----------
    for i in range(350):
        cv2.line(img,(i,0),(i,720),(i//2,0,60+i//4),1)

    rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
    res=hands.process(rgb)

    if res.multi_hand_landmarks:
        for hand in res.multi_hand_landmarks:

            mpDraw.draw_landmarks(img,hand,mpHands.HAND_CONNECTIONS)

            h,w,_=img.shape
            lm=[(int(p.x*w),int(p.y*h)) for p in hand.landmark]
            state=hand_state(lm)

            # restart
            if state=="INDEX" and game_over:
                game_over=False
                score=0
                level=1
                ready_to_start=True
                music_playing=False

            # pause
            if state=="FIST":
                ready_to_start=True
                game_running=False

            # start once
            if state=="OPEN" and ready_to_start and not game_over:
                game_running=True
                ready_to_start=False

                if not music_playing:
                    try:
                        pygame.mixer.music.load(music1 if level==1 else music2)
                        pygame.mixer.music.set_volume(0.4)
                        pygame.mixer.music.play(-1)
                        music_playing=True
                    except:
                        pass

            # move player
            if game_running and not game_over:
                bx=lm[8][0]+350
                by=lm[8][1]

    # ---------- LEVEL UP ----------
    if score>=30 and level==1:
        level=2
        music_playing=False

    # ---------- BACKGROUND ----------
    draw_monster_bg(img,level)

    # ---------- LEVEL SETTINGS ----------
    speed=6 if level==1 else 10
    points=1 if level==1 else 2

    # ---------- MOVE OBJECTS ----------
    if not game_over:
        for m in monsters:
            m[0]-=speed
            if m[0]<380:
                m[0]=random.randint(1000,1400)
                m[1]=random.randint(80,650)

        for c in coins:
            c[0]-=speed
            if c[0]<380:
                c[0]=random.randint(1000,1400)
                c[1]=random.randint(80,650)

    # ---------- MONSTERS ----------
    for m in monsters:
        cv2.circle(img,(m[0],m[1]),26,(0,0,200),-1)
        cv2.circle(img,(m[0]-9,m[1]-6),5,(255,255,255),-1)
        cv2.circle(img,(m[0]+9,m[1]-6),5,(255,255,255),-1)

        if abs(bx-m[0])<35 and abs(by-m[1])<35:
            game_over=True
            if hit_sound: hit_sound.play()
            pygame.mixer.music.stop()
            music_playing=False

    # ---------- COINS ----------
    for c in coins:

        if level==1:
            cv2.circle(img,(c[0],c[1]),18,(0,255,255),-1)
            cv2.putText(img,"₹",(c[0]-8,c[1]+7),
                        cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,0,0),2)
        else:
            cv2.rectangle(img,(c[0]-20,c[1]-12),(c[0]+20,c[1]+12),(0,200,0),-1)
            cv2.putText(img,"$", (c[0]-10,c[1]+6),
                        cv2.FONT_HERSHEY_SIMPLEX,0.8,(255,255,255),2)

        if abs(bx-c[0])<30 and abs(by-c[1])<30:
            score+=points
            if coin_sound: coin_sound.play()
            c[0]=random.randint(1000,1400)
            c[1]=random.randint(80,650)

    # ---------- PLAYER ----------
    draw_toy(img,bx,by)

    # ---------- UI ----------
    cv2.putText(img,"GESTURE MONSTER GAME",(40,60),
                cv2.FONT_HERSHEY_DUPLEX,1.1,(255,255,255),3)

    cv2.putText(img,"Score: "+str(score),(40,130),
                cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,255),2)

    cv2.putText(img,"LEVEL "+str(level),(40,180),
                cv2.FONT_HERSHEY_SIMPLEX,1,(255,255,255),2)

    if game_over:
        cv2.putText(img,"GAME OVER",(520,300),
                    cv2.FONT_HERSHEY_SIMPLEX,2.2,(0,0,255),5)

        cv2.putText(img,"INDEX FINGER TO RESTART",(380,460),
                    cv2.FONT_HERSHEY_SIMPLEX,1,(255,255,255),2)

    cv2.imshow("Gesture Game",img)

    if cv2.waitKey(1)==27:
        break

cap.release()
cv2.destroyAllWindows() 