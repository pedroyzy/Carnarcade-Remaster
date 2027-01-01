"""Sons, músicas e opções do jogador (volume e personagem)."""
import json
import os

import pygame

from config import ASSETS, PASTA_SALVOS

ARQUIVO = os.path.join(PASTA_SALVOS, "opcoes.json")
EFEITOS = ["moeda", "lixo", "clique", "passo", "parte", "encaixe", "dano", "rato", "alerta",
           "derrota", "vitoria", "pulo", "pisada", "escorregar", "agua", "festa", "tiro",
           "acerto", "compra", "negado", "risada", "queda"]
# Músicas da fase, feitas pelo Pedro: a principal, a mais animada e a principal torta (rua suja).
# Trecho que se repete, em segundos. É o mesmo gravado nos arquivos, em LOOPSTART e LOOPEND
REPETIR = {"normal": (15.92, 139.79), "suja": (15.92, 139.79), "intensa": (50.50, 173.97)}
# A torta continua do ponto em que a principal estava
GRUPO = {"normal": "principal", "suja": "principal", "intensa": "intensa"}

opcoes = {"musica": 6, "efeitos": 8, "personagem": "feminino"}

_efeitos = {}
_clima = "normal"       # a música que a fase pede agora
_faixa = None           # a que está tocando de verdade
_volume = 0.0
_posicoes = {}          # onde cada música parou, em segundos
_musica = None
_pausada = False


def carregar():
    """Lê as opções salvas e os sons. Sem placa de som, o jogo segue mudo."""
    try:
        with open(ARQUIVO, encoding="utf-8") as arquivo:
            salvas = json.load(arquivo)
        for nome in ("musica", "efeitos"):
            opcoes[nome] = max(0, min(10, int(salvas.get(nome, opcoes[nome]))))
        if salvas.get("personagem") in ("feminino", "masculino"):
            opcoes["personagem"] = salvas["personagem"]
    except (OSError, ValueError, TypeError, AttributeError):
        pass        # primeira vez ou arquivo estragado: usa os valores padrão
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.set_num_channels(16)
        for nome in EFEITOS:
            _efeitos[nome] = pygame.mixer.Sound(caminho(nome))
    except (pygame.error, OSError) as erro:
        print("Jogo sem som:", erro)
        _efeitos.clear()
    aplicar_volume()


def caminho(nome):
    return os.path.join(ASSETS, "sons", nome + ".wav")


def caminho_da_musica(nome):
    """As músicas do Pedro são .ogg, que ocupa bem menos; as do menu e do final são .wav."""
    ogg = os.path.join(ASSETS, "sons", "musica_" + nome + ".ogg")
    return ogg if os.path.exists(ogg) else caminho("musica_" + nome)


def salvar():
    try:
        with open(ARQUIVO, "w", encoding="utf-8") as arquivo:
            json.dump(opcoes, arquivo, indent=2)
    except OSError as erro:
        print("Não deu para salvar as opções:", erro)


def aplicar_volume():
    if pygame.mixer.get_init():
        pygame.mixer.music.set_volume(opcoes["musica"] / 10)
        for som in _efeitos.values():
            som.set_volume(opcoes["efeitos"] / 10)


def tocar(nome):
    if nome in _efeitos:
        _efeitos[nome].play()


def tocar_musica(nome):
    """Música que toca do começo ao fim da tela: menu, chefe e final. Pedir a mesma não reinicia."""
    global _musica
    if not _efeitos or nome == _musica:
        return
    parar_musica()
    _musica = nome
    pygame.mixer.music.load(caminho_da_musica(nome))
    pygame.mixer.music.set_volume(opcoes["musica"] / 10)
    pygame.mixer.music.play(-1)


def tocar_fase():
    """Começa a música principal; durante a fase, clima() escolhe qual das três toca."""
    global _musica
    clima("normal")
    if not _efeitos or _musica == "fase":
        return
    parar_musica()
    _musica = "fase"
    _posicoes.clear()
    trocar_faixa("normal")


def trocar_faixa(nome):
    """Troca o arquivo que está tocando. Cada música volta do ponto em que parou."""
    global _faixa, _volume
    if _faixa:
        guardar_posicao()
    comeco, fim = REPETIR[nome]
    inicio = _posicoes.get(GRUPO[nome], 0.0)
    if inicio >= fim:                       # já deu a volta: conta a partir do trecho que repete
        inicio = comeco + (inicio - comeco) % (fim - comeco)
    _posicoes[GRUPO[nome]] = inicio
    _faixa, _volume = nome, 0.0
    pygame.mixer.music.load(caminho_da_musica(nome))
    pygame.mixer.music.set_volume(0)
    pygame.mixer.music.play(-1, inicio)


def guardar_posicao():
    _posicoes[GRUPO[_faixa]] += max(0, pygame.mixer.music.get_pos()) / 1000


def clima(nome):
    global _clima
    _clima = nome


def atualizar():
    """Chamado a cada quadro: abaixa a música que sai, troca e levanta a que entra."""
    global _volume
    if _musica != "fase" or _pausada:
        return
    if _faixa != _clima:
        _volume = max(0.0, _volume - 0.06)
        if _volume == 0:
            trocar_faixa(_clima)
    else:
        _volume = min(1.0, _volume + 0.06)
    pygame.mixer.music.set_volume(_volume * opcoes["musica"] / 10)


def pausar(ligar):
    global _pausada
    _pausada = ligar
    if pygame.mixer.get_init():
        if ligar:
            pygame.mixer.pause()
            pygame.mixer.music.pause()
        else:
            pygame.mixer.unpause()
            pygame.mixer.music.unpause()


def parar_musica():
    global _musica, _faixa, _pausada
    if pygame.mixer.get_init():
        pygame.mixer.unpause()
        pygame.mixer.music.stop()
    _musica = _faixa = None
    _pausada = False
