"""Desenha o professor da Fafire e a prova que ele joga.

Sai em assets/sprites/, com o professor virado para a esquerda:
    professor.png            48 x 40, os pés na linha 38: 0 a 7 corrigindo provas, 8 a 15 jogando.
                             A prova sai da mão no quadro 12 (SOLTAR_PROVA, em enemy.py).
    prova.png                20 x 18: 8 quadros da folha voando.
Uso:  python ferramentas/desenhar_professor.py
"""
import math

import pygame

from desenhar_folioes import dobra, linha, ponto
from desenhar_sprites import CONTORNO, CORES, contornar, salvar, tela

# paletó marrom, calça azul-escura, camisa branca, gravata vermelha e cabelo grisalho
PALETO, PALETO_ESCURO, CALCA, CALCA_ESCURA = "M", "m", "b", "D"
MEIO, CHAO = 24, 38


def folha(q, x, y, largura=7, altura=8):
    """Uma prova vista de frente: as linhas escritas e a nota em vermelho."""
    x, y = round(x), round(y)
    pygame.draw.rect(q, CORES["W"], (x, y, largura, altura))
    for j in range(2, altura - 1, 2):
        ponto(q, x + 1, y + j, "q", largura - 3)
    ponto(q, x + largura - 3, y + 1, "R", 2, 2)


def cabeca(q, x, y, boca):
    """Rosto virado para a esquerda, com 10 x 10, calvo em cima e de bigode."""
    x, y = round(x), round(y)
    pygame.draw.rect(q, CORES["S"], (x, y, 10, 9))
    pygame.draw.rect(q, CORES["S"], (x + 2, y - 2, 6, 2))       # a careca
    ponto(q, x + 3, y - 1, "H" if "H" in CORES else "W", 2)
    ponto(q, x - 1, y + 5, "S", 1, 2)                           # nariz
    pygame.draw.rect(q, CORES["w"], (x + 7, y, 4, 6))           # cabelo dos lados
    pygame.draw.rect(q, CORES["q"], (x + 8, y + 4, 3, 3))
    ponto(q, x + 6, y + 4, "s", 1, 2)                           # orelha
    ponto(q, x, y + 7, "w", 5)                                  # bigode
    if boca:
        ponto(q, x + 1, y + 8, "r", 3, 1 + (boca > 1))


def oculos(q, x, y, bravo):
    """Por cima do contorno, para os óculos aparecerem bem."""
    x, y = round(x), round(y)
    for ox in (x, x + 4):
        pygame.draw.rect(q, CONTORNO, (ox - 1, y + 2, 4, 4))
        pygame.draw.rect(q, CORES["C" if bravo else "W"], (ox, y + 3, 2, 2))
        if not bravo:
            q.set_at((ox, y + 4), CONTORNO)
    ponto(q, x + 7, y + 3, "K", 2)
    if bravo:                                                   # sobrancelha franzida
        ponto(q, x - 1, y, "q", 2)
        ponto(q, x + 1, y + 1, "q", 2)
        ponto(q, x + 4, y + 1, "q", 2)
        ponto(q, x + 6, y, "q", 2)


def professor(inclina=0, abaixa=0, frente=(-8, -15), tras=(5, -15), pes=(-3, 3), cabeca_y=0,
              bravo=False, boca=0, na_mao=False, pilha=5, caneta=None):
    """Um quadro. A mão da frente joga; o braço de trás segura a pilha de provas."""
    q = tela(48, 40)
    x, base = MEIO, CHAO + abaixa
    for n, px in ((1, pes[1]), (0, pes[0])):
        quadril, pe = (x + (-2, 2)[n], base - 12), (x + px, CHAO - 2)
        joelho = dobra(quadril, pe, 5.2, 1)
        cor = (CALCA, CALCA_ESCURA)[n]
        linha(q, cor, quadril, joelho, 4)
        linha(q, cor, joelho, pe, 3)
        ponto(q, pe[0] - 3, pe[1], "m", 5, 2)
    ombro = (x + inclina, base - 21)
    # braço que joga: fica atrás do corpo quando a mão está para trás
    de, mao = (ombro[0] - 3, ombro[1] + 2), (x + frente[0], CHAO + frente[1])
    cotovelo = dobra(de, mao, 6.4, 1 if mao[0] < de[0] else -1)

    def braco():
        linha(q, PALETO_ESCURO, de, cotovelo, 3)
        linha(q, PALETO, cotovelo, mao, 3)
        ponto(q, cotovelo[0] - 1, cotovelo[1] - 1, "y", 2, 2)   # remendo do cotovelo
        ponto(q, mao[0] - 1, mao[1] - 1, "S", 3, 3)
        if na_mao:
            folha(q, mao[0] - 4, mao[1] - 8)
        if caneta is not None:
            linha(q, "R", (mao[0] - 1, mao[1] - 1), (mao[0] + 2, mao[1] - 5), 1)

    if mao[0] > x:
        braco()
    for j in range(12):                                         # paletó aberto
        t = j / 11
        meio = round(ombro[0] + (x - ombro[0]) * t)
        meia = 5 if 0 < j < 10 else 4
        y = base - 21 + j
        pygame.draw.rect(q, CORES[PALETO], (meio - meia, y, meia * 2 + 1, 1))
        pygame.draw.rect(q, CORES[PALETO_ESCURO], (meio + meia - 2, y, 3, 1))
        if j < 8:
            largura = 4 - j // 3
            pygame.draw.rect(q, CORES["W"], (meio - 3, y, largura, 1))
            ponto(q, meio - 2, y, "R" if j != 1 else "r")
        elif j == 9:
            ponto(q, meio - 2, y, "Y")
    # a pilha de provas no outro braço
    mx, my = x + tras[0], CHAO + tras[1]
    for j in range(pilha):
        ponto(q, mx - 5 + j % 2, my - 1 - j, "Ww"[j % 2], 9)
    linha(q, PALETO_ESCURO, (ombro[0] + 4, ombro[1] + 2), (mx + 4, my), 3)
    linha(q, PALETO, (mx + 4, my + 1), (mx - 2, my + 1), 2)
    ponto(q, mx - 4, my, "S", 3, 2)
    if mao[0] <= x:
        braco()
    hx, hy = ombro[0] - 5, base - 31 + cabeca_y
    cabeca(q, hx, hy, boca)
    q = contornar(q)
    oculos(q, hx, hy, bravo)
    return q


def corrigindo():
    """Parado, riscando a pilha com a caneta vermelha e batendo a ponta do pé."""
    quadros = []
    for i in range(8):
        f = 2 * math.pi * i / 8
        respira = (0, 0, 1, 1, 1, 1, 0, 0)[i]
        quadros.append(professor(abaixa=0, cabeca_y=respira, tras=(3, -15 + respira),
                                 frente=(-6 + round(math.sin(2 * f)), -18 + respira), caneta=True,
                                 pes=(-3 - (i in (3, 4)), 3)))
    return quadros


def jogando():
    """Pega a prova, arma o braço para trás, joga e reclama."""
    poses = [
        dict(frente=(-2, -19), cabeca_y=0),
        dict(frente=(6, -24), inclina=1, na_mao=True, bravo=True),
        dict(frente=(11, -27), inclina=2, na_mao=True, bravo=True, pes=(-5, 4)),
        dict(frente=(12, -27), inclina=2, na_mao=True, bravo=True, boca=1, pes=(-6, 4)),
        dict(frente=(-14, -21), inclina=-3, abaixa=1, bravo=True, boca=2, pes=(-8, 5)),
        dict(frente=(-12, -14), inclina=-3, abaixa=1, bravo=True, boca=2, pes=(-8, 5)),
        dict(frente=(-9, -13), inclina=-2, bravo=True, boca=1, pes=(-6, 4)),
        dict(frente=(-6, -15), inclina=-1, pes=(-4, 3)),
    ]
    return [professor(pilha=4 if i else 5, tras=(4 if i < 4 else 6, -15), **p) for i, p in enumerate(poses)]


def prova():
    """A folha girando de leve no ar, com a ponta dobrando."""
    quadros = []
    for i in range(8):
        f = 2 * math.pi * i / 8
        q = tela(20, 18)
        pontos = []
        for u, v in ((-6, -5), (6, -5), (6, 5), (-6, 5)):
            onda = 1.6 * math.sin(f + u * .3)
            pontos.append((10 + u + v * .25, 9 + v * (.8 + .2 * math.cos(f)) + onda))
        a, b, c, d = pontos
        pygame.draw.polygon(q, CORES["W"], pontos)
        for t in (.3, .5, .7):                                  # linhas escritas
            e = (a[0] + (d[0] - a[0]) * t + 2, a[1] + (d[1] - a[1]) * t)
            g = (b[0] + (c[0] - b[0]) * t - (5 if t < .6 else 2), b[1] + (c[1] - b[1]) * t)
            linha(q, "q", e, g, 1)
        zx, zy = round(b[0]) - 4, round((b[1] + c[1]) / 2) - 3
        for dx, dy in ((1, 0), (0, 1), (2, 1), (0, 2), (2, 2), (1, 3)):     # nota zero
            ponto(q, zx + dx, zy + dy, "R")
        quadros.append(contornar(q))
    return quadros


if __name__ == "__main__":
    salvar("professor", corrigindo() + jogando())
    salvar("prova", prova())
    print("Professor e prova prontos em assets/sprites/")
