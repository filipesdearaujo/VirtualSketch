import utils

# Coordenadas específicas do CUBO
MAPEAMENTOS = {
    "frente": {"origem": utils.str_to_points("651,929,986,1041,988,599,650,485"), "destino": utils.str_to_points("385,258,638,259,639,511,385,514")},
    "tras": {"origem": utils.str_to_points("651,929,986,1041,988,599,650,485"), "destino": utils.str_to_points("386,771,638,771,638,1022,385,1022")},
    "cima": {"origem": utils.str_to_points("681,470,999,369,1321,470,999,578"), "destino": utils.str_to_points("642,257,893,259,893,510,643,510")},
    "baixo": {"origem": utils.str_to_points("681,470,999,369,1321,470,999,578"), "destino": utils.str_to_points("130,256,381,257,381,510,131,509")},
    "direita": {"origem": utils.str_to_points("1011,597,1340,490,1342,930,1010,1041"), "destino": utils.str_to_points("386,513,636,515,637,762,387,763")},
    "esquerda": {"origem": utils.str_to_points("1011,597,1340,490,1342,930,1010,1041"), "destino": utils.str_to_points("386,2,638,3,638,253,386,252")}
}

def processar(imagem_scan, uv_base):
    """Recebe o scan e o UV base vazio, retorna o UV preenchido."""
    uv_resultado = uv_base.copy()
    
    for nome_face, dados in MAPEAMENTOS.items():
        uv_resultado = utils.aplicar_mapeamento_face(
            imagem_scan, 
            uv_resultado, 
            dados["origem"], 
            dados["destino"], 
            nome_face
        )
        
    return uv_resultado