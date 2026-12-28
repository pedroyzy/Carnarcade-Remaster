"""Sons, músicas e opções do jogador (volume, tela cheia e personagem)."""
import json
import os

import pygame

from config import ASSETS, PASTA

ARQUIVO = os.path.join(PASTA, "opcoes.json")
EFEITOS = ["moeda", "lixo", "clique", "passo", "parte", "encaixe", "dano", "rato", "alerta",
           "derrota", "vitoria", "pulo", "pisada", "escorregar", "agua", "festa", "tiro",
           "acerto", "compra", "negado", "risada", "queda"]
# As três versões da mesma música tocam juntas; só o volume de cada uma muda
CLIMAS = ["normal", "festa", "suja"]

opcoes = {"musica": 6, "efeitos": 8, "tela_cheia": False, "personagem": "feminino"}

_efeitos = {}
_climas = {}
_volumes = {"normal": 0.0, "festa": 0.0, "suja": 0.0}
_clima = "normal"
_musica = None


def carregar():
    """Lê as opções salvas e os sons. Sem placa de som, o jogo segue mudo."""
    try:
        with open(ARQUIVO, encoding="utf-8") as arquivo:
            salvas = json.load(arquivo)
        for nome in ("musica", "efeitos"):
            opcoes[nome] = max(0, min(10, int(salvas.get(nome, opcoes[nome]))))
        opcoes["tela_cheia"] = bool(salvas.get("tela_cheia", False))
        if salvas.get("personagem") in ("feminino", "masculino"):
            opcoes["personagem"] = salvas["personagem"]
    except (OSError, ValueError, TypeError, AttributeError):
        pass        # primeira vez ou arquivo estragado: usa os valores padrão
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.set_num_channels(16)
        pygame.mixer.set_reserved(len(CLIMAS))
        for nome in EFEITOS:
            _efeitos[nome] = pygame.mixer.Sound(caminho(nome))
        for nome in CLIMAS:
            _climas[nome] = pygame.mixer.Sound(caminho("musica_" + nome))
    except (pygame.error, OSError) as erro:
        print("Jogo sem som:", erro)
        _efeitos.clear()
        _climas.clear()
    aplicar_volume()


def caminho(nome):
    return os.path.join(ASSETS, "sons", nome + ".wav")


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
    """Música de um arquivo só: menu, chefe e final. Pedir a mesma não reinicia."""
    global _musica
    if not _efeitos or nome == _musica:
        return
    parar_musica()
    _musica = nome
    pygame.mixer.music.load(caminho("musica_" + nome))
    pygame.mixer.music.play(-1)


def tocar_fase():
    """Começa as três versões ao mesmo tempo, para a troca não ter emenda."""
    global _musica
    clima("normal")
    if not _climas or _musica == "fase":
        return
    parar_musica()
    _musica = "fase"
    for i, nome in enumerate(CLIMAS):
        _volumes[nome] = 1.0 if nome == "normal" else 0.0
        canal = pygame.mixer.Channel(i)
        canal.play(_climas[nome], loops=-1)
        canal.set_volume(0)
    atualizar()


def clima(nome):
    global _clima
    _clima = nome


def atualizar():
    """Chamado a cada quadro: aproxima os volumes do clima escolhido."""
    if _musica != "fase":
        return
    for i, nome in enumerate(CLIMAS):
        alvo = 1.0 if nome == _clima else 0.0
        _volumes[nome] += max(-0.03, min(0.03, alvo - _volumes[nome]))
        pygame.mixer.Channel(i).set_volume(_volumes[nome] * opcoes["musica"] / 10)


def pausar(ligar):
    if pygame.mixer.get_init():
        if ligar:
            pygame.mixer.pause()
            pygame.mixer.music.pause()
        else:
            pygame.mixer.unpause()
            pygame.mixer.music.unpause()


def parar_musica():
    global _musica
    if pygame.mixer.get_init():
        pygame.mixer.unpause()
        pygame.mixer.music.stop()
        for i in range(len(CLIMAS)):
            pygame.mixer.Channel(i).stop()
    _musica = None
