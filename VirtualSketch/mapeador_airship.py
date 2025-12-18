import utils

# Mapeamento consolidado para o corpo do Dirigível
MAPEAMENTOS = {
    "corpo": {
        "origem": utils.str_to_points("232,758,365,668,511,617,911,585,1331,620,1474,666,1617,756,1474,851,1333,897,911,934,508,899,365,850"),
        "destino": utils.str_to_points("267,987,306,853,329,768,394,536,464,298,488,212,525,78,691,141,781,278,781,654,580,957,437,1017")
    }
}

def processar(imagem_scan, uv_base):
    """
    Processa o Airship tratando o corpo como um polígono único.
    A distorção será feita por triangulação em leque (Fan) baseada nos 12 pontos enviados.
    """
    uv_resultado = uv_base.copy()
    
    for nome_face, dados in MAPEAMENTOS.items():
        # Aplica o mapeamento rigoroso: se a contagem for diferente, o utils aborta.
        uv_resultado = utils.aplicar_mapeamento_face(
            imagem_scan, 
            uv_resultado, 
            dados["origem"], 
            dados["destino"], 
            nome_face
        )
        
    return uv_resultado