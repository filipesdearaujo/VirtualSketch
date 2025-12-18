Explicação das Alterações
Separation of Concerns (Separação de Preocupações):

O main.py não fica mais "sujo" com centenas de números de coordenadas.

Se você quiser mudar os pontos de corte do Cubo, você mexe apenas no mapeador_cubo.py. Você não corre o risco de quebrar o código do Golfinho.

Config Centralizado: Se você quiser mudar o nome da pasta de saída de "recortes" para "saida_texturas", você muda apenas uma linha no config.py e todo o sistema entende.

Utils Reutilizáveis: As funções de transformar string em pontos e aplicar perspectiva são ferramentas genéricas. Elas estão isoladas no utils.py.

Escalabilidade: Se amanhã você criar um modelo "T-Rex", basta criar um arquivo mapeador_trex.py, definir os pontos dele e adicionar uma linha no dicionário OBJETOS no main.py. O resto do código não precisa mudar.