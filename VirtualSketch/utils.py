# import cv2
# import numpy as np

# def str_to_points(s):
#     """Converte string 'x1,y1,x2,y2' em array numpy."""
#     nums = list(map(int, s.split(",")))
#     if len(nums) % 2 != 0:
#         nums.pop()
#     return np.float32([(nums[i], nums[i+1]) for i in range(0, len(nums), 2)])

# def warp_triangle(img, src_tri, dst_tri, dsize):
#     """
#     Aplica transformação Afim em um único triângulo.
#     Recorta a área, transforma e cola de volta.
#     """
#     # Encontrar retângulos delimitadores (Bounding Box) para cada triângulo
#     r1 = cv2.boundingRect(np.float32([src_tri]))
#     r2 = cv2.boundingRect(np.float32([dst_tri]))

#     # Offset dos pontos em relação ao Bounding Box
#     src_tri_cropped = []
#     dst_tri_cropped = []

#     for i in range(3):
#         src_tri_cropped.append(((src_tri[i][0] - r1[0]), (src_tri[i][1] - r1[1])))
#         dst_tri_cropped.append(((dst_tri[i][0] - r2[0]), (dst_tri[i][1] - r2[1])))

#     # Recorta a imagem de origem
#     img_crop = img[r1[1]:r1[1] + r1[3], r1[0]:r1[0] + r1[2]]

#     if img_crop.size == 0:
#         return np.zeros((r2[3], r2[2], 3), dtype=np.uint8), r2

#     # Calcula a transformação Afim para os 3 pontos
#     warp_mat = cv2.getAffineTransform(np.float32(src_tri_cropped), np.float32(dst_tri_cropped))

#     # Aplica o Warp na área recortada
#     img_warped = cv2.warpAffine(img_crop, warp_mat, (r2[2], r2[3]), None, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

#     # Cria máscara para o triângulo de destino
#     mask = np.zeros((r2[3], r2[2], 3), dtype=np.float32)
#     cv2.fillConvexPoly(mask, np.int32(dst_tri_cropped), (1.0, 1.0, 1.0), 16, 0)

#     # Aplica a máscara (fundo preto fora do triângulo)
#     img_warped = img_warped * mask

#     return img_warped, r2

# def aplicar_mapeamento_face(imagem, uv, coords_origem, coords_destino, nome_face="Desconhecida"):
#     """
#     Aplica o mapeamento. 
#     Trava o sistema se a quantidade de pontos de origem e destino for diferente.
#     """
#     qtd_origem = len(coords_origem)
#     qtd_destino = len(coords_destino)

#     # --- TRAVA DE SEGURANÇA ---
#     if qtd_origem != qtd_destino:
#         print(f"🛑 ERRO CRÍTICO na face '{nome_face}':")
#         print(f"   Pontos de Origem: {qtd_origem} | Pontos de Destino: {qtd_destino}")
#         print("   O mapeamento foi cancelado para esta face devido à incompatibilidade.")
#         # Retorna o UV original sem processar a face (fazendo o código "não funcionar" para esta parte)
#         return uv 

#     # --- CASO 1: Perspectiva Simples (Exatamente 4 pontos) ---
#     if qtd_origem == 4:
#         M = cv2.getPerspectiveTransform(coords_origem, coords_destino)
#         resultado = cv2.warpPerspective(imagem, M, (uv.shape[1], uv.shape[0]), flags=cv2.INTER_LINEAR)
        
#         mask = np.zeros((uv.shape[0], uv.shape[1]), dtype=np.uint8)
#         cv2.fillConvexPoly(mask, coords_destino.astype(np.int32), 255)
        
#         warp_masked = cv2.bitwise_and(resultado, resultado, mask=mask)
#         mask_inv = cv2.bitwise_not(mask)
#         uv_base_bg = cv2.bitwise_and(uv, uv, mask=mask_inv)
#         return cv2.add(uv_base_bg, warp_masked)

#     # --- CASO 2: Mapeamento Complexo (Triangulação "Pizza Fan") ---
#     # Isso elimina a distorção da homografia em formas orgânicas
#     elif qtd_origem > 4:
#         # Calcular centroide (ponto médio) para criar triângulos
#         centro_origem = np.mean(coords_origem, axis=0)
#         centro_destino = np.mean(coords_destino, axis=0)

#         uv_final = uv.copy()

#         # Cria triângulos conectando: Ponto Atual -> Próximo Ponto -> Centro
#         for i in range(qtd_origem):
#             p_atual_orig = coords_origem[i]
#             p_prox_orig = coords_origem[(i + 1) % qtd_origem] # Loop para o começo
#             tri_origem = np.array([p_atual_orig, p_prox_orig, centro_origem])

#             p_atual_dest = coords_destino[i]
#             p_prox_dest = coords_destino[(i + 1) % qtd_origem]
#             tri_destino = np.array([p_atual_dest, p_prox_dest, centro_destino])

#             # Processa o warp deste triângulo específico
#             img_tri, rect = warp_triangle(imagem, tri_origem, tri_destino, (uv.shape[1], uv.shape[0]))

#             # Cola o triângulo na imagem final (UV)
#             x, y, w, h = rect
            
#             # Recorte da área onde o triângulo vai cair no UV final
#             roi = uv_final[y:y+h, x:x+w]
            
#             if roi.shape[:2] != img_tri.shape[:2]:
#                  continue

#             # Máscara para somar (onde o triângulo warped tem pixels)
#             mask_tri = (img_tri > 0).astype(np.uint8) * 255
#             mask_inv = cv2.bitwise_not(cv2.cvtColor(mask_tri, cv2.COLOR_BGR2GRAY))
            
#             # Limpa a área no fundo e soma o novo triângulo
#             img1_bg = cv2.bitwise_and(roi, roi, mask=mask_inv)
#             img2_fg = cv2.bitwise_and(img_tri, img_tri) # Já está mascarado pela função warp_triangle
            
#             dst = cv2.add(img1_bg, np.uint8(img2_fg))
#             uv_final[y:y+h, x:x+w] = dst

#         return uv_final

#     else:
#         print(f"⚠️ Aviso: Face '{nome_face}' tem pontos insuficientes (<4).")
#         return uv

import cv2
import numpy as np

def str_to_points(s):
    """Converte string 'x1,y1,x2,y2' em array numpy."""
    nums = list(map(int, s.split(",")))
    if len(nums) % 2 != 0:
        nums.pop()
    return np.float32([(nums[i], nums[i+1]) for i in range(0, len(nums), 2)])

def warp_triangle(img, src_tri, dst_tri, dsize):
    """Aplica transformação Afim em um triângulo usando apenas os pontos originais."""
    r1 = cv2.boundingRect(np.float32([src_tri]))
    r2 = cv2.boundingRect(np.float32([dst_tri]))

    src_tri_cropped = []
    dst_tri_cropped = []

    for i in range(3):
        src_tri_cropped.append(((src_tri[i][0] - r1[0]), (src_tri[i][1] - r1[1])))
        dst_tri_cropped.append(((dst_tri[i][0] - r2[0]), (dst_tri[i][1] - r2[1])))

    img_crop = img[r1[1]:r1[1] + r1[3], r1[0]:r1[0] + r1[2]]

    if img_crop.size == 0:
        return np.zeros((r2[3], r2[2], 3), dtype=np.uint8), r2

    warp_mat = cv2.getAffineTransform(np.float32(src_tri_cropped), np.float32(dst_tri_cropped))
    img_warped = cv2.warpAffine(img_crop, warp_mat, (r2[2], r2[3]), None, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

    mask = np.zeros((r2[3], r2[2], 3), dtype=np.float32)
    cv2.fillConvexPoly(mask, np.int32(dst_tri_cropped), (1.0, 1.0, 1.0), 16, 0)
    img_warped = img_warped * mask

    return img_warped, r2

def aplicar_mapeamento_face(imagem, uv, coords_origem, coords_destino, nome_face="Desconhecida"):
    """
    Distorce a face baseada estritamente na quantidade de pontos enviados.
    Não cria pontos extras. Trava se as quantidades forem diferentes.
    """
    qtd_origem = len(coords_origem)
    qtd_destino = len(coords_destino)

    # --- TRAVA DE SEGURANÇA ---
    if qtd_origem != qtd_destino:
        print(f"🛑 ERRO: Contagem divergente na face '{nome_face}' ({qtd_origem} vs {qtd_destino}).")
        return uv

    if qtd_origem < 3:
        return uv

    uv_final = uv.copy()

    # --- TRIANGULAÇÃO POR LEQUE (FAN) ---
    # Usa o primeiro ponto (índice 0) como âncora e conecta aos outros para formar triângulos.
    # Ex: Se enviar 4 pontos, cria triângulos (P0,P1,P2) e (P0,P2,P3).
    for i in range(1, qtd_origem - 1):
        tri_origem = np.array([coords_origem[0], coords_origem[i], coords_origem[i+1]])
        tri_destino = np.array([coords_destino[0], coords_destino[i], coords_destino[i+1]])

        img_tri, rect = warp_triangle(imagem, tri_origem, tri_destino, (uv.shape[1], uv.shape[0]))

        x, y, w, h = rect
        roi = uv_final[y:y+h, x:x+w]
        
        if roi.shape[:2] != img_tri.shape[:2]:
            continue

        mask_tri = (img_tri > 0).astype(np.uint8) * 255
        mask_inv = cv2.bitwise_not(cv2.cvtColor(mask_tri, cv2.COLOR_BGR2GRAY))
        
        img1_bg = cv2.bitwise_and(roi, roi, mask=mask_inv)
        img2_fg = cv2.bitwise_and(img_tri, img_tri)
        
        uv_final[y:y+h, x:x+w] = cv2.add(img1_bg, np.uint8(img2_fg))

    return uv_final