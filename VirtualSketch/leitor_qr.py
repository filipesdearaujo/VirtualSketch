from pyzbar.pyzbar import decode
import numpy as np
import cv2

def encontrar_marcador_preto(imagem_cv2):
    """
    Tenta encontrar um quadrado preto sólido no canto inferior direito
    da imagem (Assumindo um tamanho pequeno e escuro).
    Retorna as coordenadas (x, y) do centro ou None.
    """
    # Define uma área de busca (ex: 15% inferior direito)
    h, w = imagem_cv2.shape[:2]
    area_busca = imagem_cv2[int(h * 0.85):h, int(w * 0.85):w] 
    
    # Converte para tons de cinza e aplica binarização para isolar o preto
    gray = cv2.cvtColor(area_busca, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray, 5, 255, cv2.THRESH_BINARY_INV) # Pixels muito escuros
    
    # Encontra contornos na máscara
    contornos, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Filtrar e encontrar o maior contorno (assumindo que é o marcador)
    if contornos:
        maior_contorno = max(contornos, key=cv2.contourArea)
        
        # Calcular o centro de massa (momento)
        M = cv2.moments(maior_contorno)
        
        # Evitar divisão por zero
        if M["m00"] != 0:
            cx = int(M["m10"] / M["m00"]) + int(w * 0.85) # Ajusta coordenadas para a imagem original
            cy = int(M["m01"] / M["m00"]) + int(h * 0.85)
            return np.array([cx, cy])
            
    return None


def detectar_e_orientar(imagem_cv2, objetos_validos):
    """
    Lê o QR Code, orienta a imagem com base no QR e no marcador preto,
    e retorna o tipo de objeto e a imagem orientada.
    Retorna (None, imagem_original) se não for detectado ou orientado.
    """
    resultados = decode(imagem_cv2)
    tipo_objeto = None
    qr_canto_superior_esquerdo = None

    # 1. Detectar o tipo de objeto e a posição do QR Code
    if not resultados:
        return None, imagem_cv2 # Não há QR Code, não podemos orientar

    for r in resultados:
        data = r.data.decode("utf-8")
        if data in objetos_validos:
            tipo_objeto = data
            # Posição do QR: O pyzbar dá um box, pegamos o canto superior esquerdo.
            qr_canto_superior_esquerdo = np.array([r.rect.left, r.rect.top])
            break
            
    if not tipo_objeto:
        return None, imagem_cv2 # QR encontrado, mas objeto inválido

    # 2. Encontrar o marcador preto
    marcador_inferior_direito = encontrar_marcador_preto(imagem_cv2)

    if qr_canto_superior_esquerdo is None or marcador_inferior_direito is None:
        print("⚠️ Aviso: Não foi possível encontrar QR Code ou Marcador Preto.")
        return tipo_objeto, imagem_cv2 # Retorna o tipo, mas a imagem original

    # 3. Orientação (Determinar a rotação necessária)

    # Definir as coordenadas-alvo para uma imagem "orientada" (0, 0)
    # Ex: (w, h) são as dimensões da imagem
    h, w = imagem_cv2.shape[:2]
    
    # O QR Code deve estar em (0, 0) e o marcador preto em (W, H).
    # Se o QR Code está perto de (0, 0) e o marcador perto de (W, H), a imagem está OK (0 graus).
    
    # Vamos calcular qual dos 4 cantos da imagem ORIGINAL está mais próximo do QR Code.
    # O QR Code deve estar sempre no canto superior esquerdo (0, 0) na imagem orientada.
    
    cantos_originais = {
        0: np.array([0, 0]), # Canto real superior esquerdo (0 graus)
        90: np.array([w, 0]), # Canto real superior direito (90 graus)
        180: np.array([w, h]), # Canto real inferior direito (180 graus)
        270: np.array([0, h]) # Canto real inferior esquerdo (270 graus)
    }

    # Calcula a distância do QR Code (qr_canto_superior_esquerdo) para cada canto real da imagem.
    distancias = {}
    for angulo, canto in cantos_originais.items():
        distancias[angulo] = np.linalg.norm(qr_canto_superior_esquerdo - canto)

    # O ângulo com a menor distância é a rotação que a imagem JÁ TEM.
    # A rotação necessária é (360 - angulo_atual) % 360.
    angulo_atual = min(distancias, key=distancias.get)
    angulo_necessario = (360 - angulo_atual) % 360

    # 4. Aplicar a Rotação
    if angulo_necessario != 0:
        centro = (w // 2, h // 2)
        M_rotacao = cv2.getRotationMatrix2D(centro, angulo_necessario, 1.0)
        imagem_orientada = cv2.warpAffine(imagem_cv2, M_rotacao, (w, h))
        print(f"🔄 Imagem girada em {angulo_necessario} graus.")
        return tipo_objeto, imagem_orientada
    else:
        print("✅ Imagem já está na orientação correta (0 graus).")
        return tipo_objeto, imagem_cv2