import cv2  # Importa a biblioteca OpenCV para captura de vídeo e manipulação de imagens
import mediapipe as mp  # Importa a biblioteca MediaPipe para detecção de mãos
import webbrowser

# Inicializa os módulos de detecção de mãos e de desenho do MediaPipe
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Cria uma instância do detector de mãos
hands = mp_hands.Hands()

isOpen = False

# Abre a câmera (dispositivo 0, normalmente a webcam padrão)
camera = cv2.VideoCapture(0)

browser_youtube = None

# Define a resolução desejada para a câmera
resoluton_x = 1280
resoluton_y = 720
camera.set(cv2.CAP_PROP_FRAME_WIDTH, resoluton_x)  # Define largura do frame
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, resoluton_y)  # Define altura do frame

def find_coord_hand(img, side_inverted = False):
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # Converte a imagem de BGR para RGB
    result = hands.process(img_rgb)  # Processa a imagem RGB para detectar mãos
    all_hands = []
    # Se foram detectadas mãos no frame
    if result.multi_hand_landmarks:
        # Para cada mão detectada
        for hand_size, hand_landmarks in zip(result.multi_handedness, result.multi_hand_landmarks):
            hand_info = {}
            coords = []
            # Desenha os pontos de referência e conexões da mão sobre o frame
            for mark in hand_landmarks.landmark:
                coord_x = int(mark.x * resoluton_x)
                coord_y = int(mark.y * resoluton_y)
                coord_z = int(mark.z * resoluton_x)
                coords.append((coord_x,coord_y,coord_z))
                hand_info['coordenadas'] = coords
            if side_inverted:
                if hand_size.classification[0].label == "Left":
                    hand_info["side"] = "Right"
                else:
                    hand_info["side"] = "Left"
            else:
                hand_info["side"] = hand_size.classification[0].label
            all_hands.append(hand_info)

            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
    return img, all_hands

def fingers_raised(hand):
    fingers = []
    for fingerTip in [8,12,16,20]:
        if hand["coordenadas"][fingerTip][1] < hand["coordenadas"][fingerTip-2][1]:
            fingers.append(True)
        else:
            fingers.append(False)
    return fingers


# Loop principal enquanto a câmera estiver aberta
while camera.isOpened():
    ret, frame = camera.read()  # Captura um frame da câmera
    frame = cv2.flip(frame, 1)

    # Se a captura do frame falhar, exibe uma mensagem e continua
    if not ret:
        print("Frame failed")
        continue

    img, all_hands = find_coord_hand(frame, True)
    if len(all_hands) == 1:
        info_finger_hand = fingers_raised(all_hands[0])
        if info_finger_hand == [True, True, False, False] and isOpen == False :
            webbrowser.open('https://www.youtube.com/')
            isOpen = True

        elif info_finger_hand == [True, False, False, True]:
            break;


    cv2.imshow("Camera", img)  # Exibe o frame na janela chamada "Camera"
    key = cv2.waitKey(1)  # Espera 1 ms por uma tecla pressionada

    if key == 27:  # Se a tecla pressionada for ESC (código 27), sai do loop
        break
