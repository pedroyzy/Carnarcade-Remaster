"""Medidas e regras do jogo. Mude aqui para deixar mais fácil ou mais difícil."""
import os

PASTA = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(PASTA, "assets")
# No Android, a pasta do jogo é trocada a cada atualização: o progresso fica fora dela
NO_ANDROID = "ANDROID_ARGUMENT" in os.environ
PASTA_SALVOS = os.environ.get("ANDROID_PRIVATE", PASTA)

# O jogo é desenhado pequeno e a janela amplia sem borrar: cara de 8 bits
LARGURA, ALTURA = 480, 270
FPS = 60
BLOCO = 16              # lado de cada quadradinho do mapa
CHAO = 224              # altura do chão na tela
LINHAS = 7              # linhas do mapa acima do chão

# Movimento (pontos por quadro)
GRAVIDADE = 0.32
FORCA_PULO = 5.9
VELOCIDADE = 1.9
VELOCIDADE_LENTA = 1.4  # com a barra de poluição cheia

# Vidas e pontos
VIDAS = 3
PONTOS_LIXO = 100
PONTOS_PISAR_CAPANGA = 50
PONTOS_LIMPEZA = 20     # por cada 1% de lixo recolhido no fim da fase
PONTOS_VIDA = 300       # por cada vida que sobrou

# Barra de poluição, de 0 a 100
POLUICAO_INICIAL = 20
SUJA_IGNORAR = 12       # quanto sobe por lixo deixado para trás
LIMPA_COLETAR = 5       # quanto desce por lixo recolhido
SAIR_DO_CHEIO = 75      # depois de encher, os efeitos só passam abaixo disto
FESTA_ABAIXO_DE = 15    # com a barra baixa assim, os foliões dançam
FESTA_COLETA_MINIMA = 5 # e com pelo menos esse tanto de lixo recolhido

# Música animada
TEMPO_TENSAO = 720      # quadros tocando depois de levar dano: 12 segundos
RETA_FINAL = 0.7        # e daqui até o fim da fase: 0.7 é quando faltam 30% do caminho

# Sombrinha
SOMBRINHAS = 5          # quantas dá para arremessar em cada fase
DESCANSO_SOMBRINHA = 150    # quadros entre um arremesso e outro: 2 segundos e meio
DANO_SOMBRINHA = 3      # quanto o arremesso tira do chefão
PONTOS_REBATER = 20     # por prova ou latinha derrubada

# Cores
ESCURO = (30, 22, 42)
BRANCO = (255, 255, 255)
AMARELO = (255, 218, 64)
VERDE = (74, 190, 90)
VERMELHO = (226, 58, 66)
AZUL = (40, 78, 184)
ROXO = (98, 52, 156)
CINZA = (116, 110, 140)
ROSA = (244, 104, 176)

# Luta final
VIDA_CHEFE = 84
VIDAS_NA_LUTA = 5
