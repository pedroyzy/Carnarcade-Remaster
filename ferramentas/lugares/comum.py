"""O que todos os lugares usam para desenhar."""
import os
import sys

import pygame

_AQUI = os.path.dirname(os.path.abspath(__file__))
for _pasta in (os.path.join(_AQUI, "..", ".."), os.path.join(_AQUI, "..")):
    if _pasta not in sys.path:
        sys.path.insert(0, _pasta)

from desenhar_sprites import CONTORNO, CORES, contornar, tela     # noqa: E402,F401

LARGURA_FUNDO, ALTURA_FUNDO = 1280, 200     # a paisagem de perto
LARGURA_LONGE = 960                         # a paisagem lá atrás


def misturar(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def escurecer(cor, quanto=0.72):
    return tuple(int(c * quanto) for c in cor[:3])


def clarear(cor, quanto=0.3):
    return misturar(cor[:3], (255, 255, 255), quanto)


def ret(q, cor, *area):
    """Retângulo cheio: ret(q, cor, x, y, largura, altura). A cor pode ser uma letra de CORES."""
    pygame.draw.rect(q, CORES[cor] if isinstance(cor, str) else cor, area)


def degrade(q, area, cima, baixo, passos=6):
    """Degradê em faixas, com pontilhado entre uma cor e outra (jeito de pixel art)."""
    x0, y0, largura, altura = area
    for y in range(altura):
        t = y / max(1, altura - 1) * (passos - 1)
        faixa, resto = int(t), t - int(t)
        a = misturar(cima, baixo, faixa / (passos - 1))
        b = misturar(cima, baixo, min(1, (faixa + 1) / (passos - 1)))
        for x in range(largura):
            limite = ((x % 2) * 2 + (y % 2) * (3 - 4 * (x % 2)) % 4) / 4 + .125
            q.set_at((x0 + x, y0 + y), b if resto > limite else a)


def letreiro(q, texto, x, y, cor):
    """Escreve com a mesma fonte do jogo."""
    from fonte import criar_texto
    q.blit(criar_texto(texto, 1, cor, None), (x, y))


def ponta_quebrada(inteiro):
    """Faz, de um bloco de piso inteiro (16 x 46), o da beira do buraco."""
    ponta = inteiro.copy()
    for y in range(46):
        falta = (0, 0, 0, 1, 2, 1, 1, 2, 3, 2)[y % 10] if y < 10 else 2 + y % 3
        pygame.draw.rect(ponta, (0, 0, 0, 0), (16 - falta, y, falta, 1))
        if inteiro.get_at((15 - falta, y))[3]:
            ponta.set_at((15 - falta, y), CONTORNO)
    return ponta
