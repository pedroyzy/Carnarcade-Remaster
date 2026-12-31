"""Abre as imagens de assets/ uma vez só e guarda para reutilizar."""
import os

import pygame

from config import ASSETS

_prontas = {}


def abrir(nome, pasta="sprites"):
    chave = (pasta, nome)
    if chave not in _prontas:
        caminho = os.path.join(ASSETS, pasta, nome + ".png")
        _prontas[chave] = pygame.image.load(caminho).convert_alpha()
    return _prontas[chave]


def existe(nome, pasta="sprites"):
    return os.path.exists(os.path.join(ASSETS, pasta, nome + ".png"))


def cortar(nome, largura, pasta="sprites"):
    """Separa uma tira em quadros de mesma largura. Devolve (normais, espelhados)."""
    chave = (pasta, nome, largura)
    if chave not in _prontas:
        tira = abrir(nome, pasta)
        quadros = [tira.subsurface((x, 0, largura, tira.get_height()))
                   for x in range(0, tira.get_width(), largura)]
        _prontas[chave] = (quadros, [pygame.transform.flip(q, True, False) for q in quadros])
    return _prontas[chave]


def misturar(a, b, t):
    """Cor entre a e b: t = 0 dá a, t = 1 dá b."""
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))
