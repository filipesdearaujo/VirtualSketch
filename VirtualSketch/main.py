import os
import cv2
import config
import leitor_qr
import mapeador_cubo
import mapeador_golfinho
import mapeador_airship 

# Registro dos objetos
OBJETOS = {
    "Cube": {"arquivo_uv_base": "Cube.png", "processador": mapeador_cubo, "subpasta": "Cubo"},
    "Dolphin": {"arquivo_uv_base": "Dolphin.png", "processador": mapeador_golfinho, "subpasta": "Golfinho"},
    "Airship": {"arquivo_uv_base": "Airship.png", "processador": mapeador_airship, "subpasta": "Dirigivel"}
}

def main():
    print("🚀 Processando scans...")

    # 1. Lista arquivos
    arquivos = [f for f in os.listdir(config.PASTA_IMAGENS) if f.lower().endswith(('.jpg', '.png', '.jpeg'))]

    if not arquivos:
        return

    # 2. Processamento
    for nome_arquivo in arquivos:
        caminho_img = os.path.join(config.PASTA_IMAGENS, nome_arquivo)
        imagem_original = cv2.imread(caminho_img)

        if imagem_original is None:
            continue
        
        tipo_objeto, imagem_orientada = leitor_qr.detectar_e_orientar(imagem_original, OBJETOS.keys()) 
        
        if not tipo_objeto:
            continue
        
        info_obj = OBJETOS[tipo_objeto]
        
        # 3. Carregar Base UV
        caminho_uv = os.path.join(config.PASTA_UV, info_obj["arquivo_uv_base"])
        uv_base = cv2.imread(caminho_uv)
        
        # 4. Gerar UV Map Final
        uv_final = info_obj["processador"].processar(imagem_orientada, uv_base)

        # 5. Salvar na subpasta direta (Assume que a pasta existe)
        caminho_textura_final = os.path.join(config.PASTA_BLENDER, info_obj["subpasta"], f"{tipo_objeto}_uv_final.png")
        
        cv2.imwrite(caminho_textura_final, uv_final)
        print(f"💾 {tipo_objeto} salvo em {info_obj['subpasta']}.")
        
        # 6. Limpeza
        os.remove(caminho_img)

    print("\n✅ Finalizado.")

if __name__ == "__main__":
    main()