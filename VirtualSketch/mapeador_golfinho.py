import cv2
import utils

# Coordenadas de ORIGEM (Fonte Única)
origem = {
    "dorso": utils.str_to_points("920,990,815,1054,719,1103,594,1138,474,1204,444,1198,438,1181,442,1159,519,1082,519,1035,566,940,766,732,971,571,1098,500,1175,492,1227,487,1265,485,1332,487,1411,524,1310,603,1248,661,1154,775,999,923"), 
    "dorsal": utils.str_to_points("970,569,991,521,1009,454,1037,383,1069,334,1079,334,1070,420,1076,465,1102,496"), 
    "peitoral": utils.str_to_points("924,992,977,1026,1033,1037,1104,1030,1164,1001,1189,980,1189,973,1108,971,1025,950,1002,922"), 
    "caudal_cima_orig": utils.str_to_points("1365,505,1448,481,1455,488,1514,503,1542,505,1588,498,1589,505,1529,521,1408,521"),
    "caudal_baixo_orig": utils.str_to_points("1362,506,1449,481,1421,484,1390,478,1359,464,1345,453,1331,455,1322,469,1331,484")
}

# Mapeamentos Nova tentativa
MAPEAMENTOS = {
    "dorso": {"origem": origem["dorso"], "destino": utils.str_to_points("437,739,427,844,424,883,417,920,408,981,399,1016,378,1013,359,989,354,953,310,923,273,841,254,720,243,612,259,473,284,387,332,289,379,206,463,5,514,3,488,223,462,502,460,613,440,691")},
    "dorsal": {"origem": origem["dorsal"], "destino": utils.str_to_points("247,607,221,577,175,536,161,517,146,483,148,469,184,482,234,490,260,475")},
    "peitoral_cima": {"origem": origem["peitoral"], "destino": utils.str_to_points("220,740,175,745,138,755,99,779,73,816,65,842,74,853,123,842,174,845,221,847")},
    "peitoral_baixo": {"origem": origem["peitoral"], "destino": utils.str_to_points("222,714,175,717,137,707,101,679,77,640,73,614,83,601,128,623,195,629,219,641")},
    "caudal_cima": {"origem": origem["caudal_cima_orig"], "destino": utils.str_to_points("225,296,229,418,183,411,131,419,98,433,89,428,88,411,101,374,125,344")},
    "caudal_baixo": {"origem": origem["caudal_baixo_orig"], "destino": utils.str_to_points("237,289,134,209,104,258,67,295,36,311,33,321,45,330,85,343,127,345")}
}

def processar(imagem_scan, uv_base):
    """Processa o Dolphin, incluindo a lógica de espelhamento."""
    uv_resultado = uv_base.copy()
    
    # 1. Aplica mapeamentos normais
    for nome_face, dados in MAPEAMENTOS.items():
        uv_resultado = utils.aplicar_mapeamento_face(
            imagem_scan, 
            uv_resultado, 
            dados["origem"], 
            dados["destino"], 
            nome_face
        )
    
    # 2. Lógica Específica: Espelhamento
    h, w, _ = uv_resultado.shape
    meio = w // 2
    lado_mapeado = uv_resultado[:, :meio]
    lado_espelhado = cv2.flip(lado_mapeado, 1)
    uv_resultado[:, meio:] = lado_espelhado

    return uv_resultado