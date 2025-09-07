import cv2
import mediapipe as mp
import requests

# Cấu hình ESP8266
ESP_IP = "http://192.168.1.226"  # Thay bằng IP ESP8266 của bạn
RELAY_ON = f"{ESP_IP}/relay?state=on"
RELAY_OFF = f"{ESP_IP}/relay?state=off"

# Mediapipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Vùng điều khiển (x1,y1,x2,y2)
control_zone = (100, 100, 250, 250)

relay_state = False   # False = OFF, True = ON
last_trigger = False  # Tránh lặp nhiều lần

cap = cv2.VideoCapture(0)

with mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7) as hands:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)  # Lật gương
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        # Vẽ vùng điều khiển
        x1, y1, x2, y2 = control_zone
        color = (0, 255, 0) if not relay_state else (0, 0, 255)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        text = "ON" if relay_state else "OFF"
        cv2.putText(frame, text, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Lấy tọa độ đầu ngón trỏ (landmark 8)
                x = int(hand_landmarks.landmark[8].x * w)
                y = int(hand_landmarks.landmark[8].y * h)

                cv2.circle(frame, (x, y), 8, (255, 0, 0), -1)

                # Kiểm tra xem ngón tay có trong vùng control_zone không
                if x1 < x < x2 and y1 < y < y2:
                    if not last_trigger:
                        relay_state = not relay_state
                        try:
                            if relay_state:
                                requests.get(RELAY_ON, timeout=1)
                            else:
                                requests.get(RELAY_OFF, timeout=1)
                        except:
                            print("Không gửi được tín hiệu đến ESP8266")
                        last_trigger = True
                else:
                    last_trigger = False

        cv2.imshow("Hand Control", frame)
        if cv2.waitKey(1) & 0xFF == "q":
            break

cap.release()
cv2.destroyAllWindows()
