"""Desenha o capanga: o rato marrom da imagem enviada pelo Pedro, ponto por ponto.

A cabeça e o corpo abaixo copiam as cores e as formas de referencia_capanga.png. Pernas, braços,
rabo e caras são desenhados em cada quadro, para ele correr, fugir assustado e ser pisado.
Sai em assets/sprites/capanga_<animação>.png, com quadros de 32 x 32, virado para a esquerda.
Uso:  python ferramentas/desenhar_capanga.py
"""
import math

import pygame

from desenhar_sprites import CORES as COMUNS
from desenhar_sprites import salvar, tela

LADO = 32
CHAO = 30                   # linha dos pés
CORES = {"A": (143, 86, 59), "B": (217, 160, 102), "C": (238, 195, 154), "D": (0, 0, 0),
         "E": (217, 87, 99), "F": (153, 67, 27), "W": (255, 255, 255), "v": (110, 40, 56), "S": (186, 126, 80)}

CABECA = ["..AA........AA..",
          ".ABBA......ABBA.",
          "ABCCBA....ABCCBA",
          "ABCCBBAAAABBCCBA",
          "ABBCCBBBBBBCCCBA",
          ".ABCCBBBBBBBCCA.",
          "..AAABBBBBBAAA..",
          "....BBBBBBA.....",
          "...FBBBBBBA.....",
          "...BBBBBABA.....",
          "...AAAAABBA....."]
CORPO = ["ABBBBBBBA..",
         "ABBBEBBBSA.",
         "ABBBEBBBSSA",
         "ABBBBBBBSSA",
         "ABBBBBBSSSA",
         ".AAAAAAAAA."]


def ponto(q, x, y, cor):
    x, y = round(x), round(y)
    if 0 <= x < LADO and 0 <= y < LADO:
        q.set_at((x, y), CORES[cor])


def carimbar(q, linhas, x, y, inclinar=0, ate=None):
    """inclinar empurra as linhas de cima para o lado, como orelhas no vento."""
    ate = ate or len(linhas)
    for j, linha in enumerate(linhas):
        empurrao = round(inclinar * max(0, ate - j) / ate)
        for i, letra in enumerate(linha):
            if letra != ".":
                ponto(q, x + i + empurrao, y + j, letra)


def rabo(q, x, y, pontas):
    """Uma curva que passa pelas pontas, contadas a partir da base."""
    a, b, c = pontas
    for i in range(33):
        t = i / 32
        px = 3 * a[0] * t * (1 - t) ** 2 + 3 * b[0] * t * t * (1 - t) + c[0] * t ** 3
        py = 3 * a[1] * t * (1 - t) ** 2 + 3 * b[1] * t * t * (1 - t) + c[1] * t ** 3
        ponto(q, x + px, y + py, "E")


def rosto(q, x, y, olhos="aberto", focinho=0, boca=False):
    """x, y é o canto da cabeça."""
    for coluna in (3, 9) if olhos == "x" else (4, 8):
        if olhos == "aberto":
            ponto(q, x + coluna, y + 7, "D")
        elif olhos == "fechado":
            ponto(q, x + coluna, y + 7, "A")
        elif olhos == "bravo":
            ponto(q, x + coluna, y + 7, "D")
            ponto(q, x + coluna + (1 if coluna == 8 else -1), y + 6, "F")
        elif olhos == "medo":
            for i, j in ((0, 0), (0, 1), (1, 0), (1, 1)):
                ponto(q, x + coluna + i, y + 6 + j, "W")
            ponto(q, x + coluna, y + 7, "D")
        else:                               # x
            for i, j in ((0, 0), (1, 1), (-1, 1), (1, -1), (-1, -1)):
                ponto(q, x + coluna + i, y + 7 + j, "D")
    ponto(q, x + 2, y + 9 + focinho, "E")
    if boca:
        for i in (4, 5, 6):
            ponto(q, x + i, y + 9, "v")
        ponto(q, x + 5, y + 10, "v")
        ponto(q, x + 4, y + 9, "W")


def perna(q, quadril, pe, cor="A"):
    pygame.draw.line(q, CORES[cor], (round(quadril[0]), round(quadril[1])), (round(pe[0]), round(pe[1]) - 1), 2)
    for i in range(-2, 1):
        ponto(q, pe[0] + i, pe[1], "E")


def braco(q, ombro, mao):
    pygame.draw.line(q, CORES["A"], (round(ombro[0]), round(ombro[1])), (round(mao[0]), round(mao[1])))
    ponto(q, mao[0], mao[1], "E")
    ponto(q, mao[0] - 1, mao[1], "E")


def parado():
    """Fareja, pisca, mexe a orelha e balança o rabo."""
    quadros = []
    for i in range(8):
        q = tela(LADO, LADO)
        f = 2 * math.pi * i / 8
        respira = (0, 0, 1, 1, 1, 0, 0, 0)[i]
        rabo(q, 20, CHAO - 3, ((5, 1), (3, -5 + math.sin(f)), (5 + 1.6 * math.sin(f), -10 + math.cos(f))))
        carimbar(q, CORPO, 11, CHAO - 6)
        for x in (10, 11, 16, 17):
            ponto(q, x, CHAO, "E")
        ponto(q, 10, CHAO - 5 + respira, "E")
        ponto(q, 10, CHAO - 4 + respira, "E")
        topo = CHAO - 17 + respira
        carimbar(q, CABECA, 8, topo, (0, 0, 0, 0, 0, 1, -1, 0)[i], 4)
        rosto(q, 8, topo, "fechado" if i == 3 else "aberto", focinho=-(i in (5, 7)))
        quadros.append(q)
    return quadros


# um pé em cada quadro da corrida: x e altura; o outro está meia volta adiante
PASSO = [(-6, -1), (-3, 0), (1, 0), (5, 0), (7, -3), (4, -5), (0, -5), (-4, -3)]


def correr(medo=False):
    """Dispara inclinado para a frente. Com medo, joga os braços para cima e arregala os olhos."""
    quadros = []
    for i in range(8):
        q = tela(LADO, LADO)
        f = 2 * math.pi * i / 8
        sobe = (-4, -3, -4, -6)[i % 4]
        atras = (-4, -3, -4, -6)[(i - 1) % 4]
        inclina = 0 if medo else -3
        y = CHAO - 5 + sobe
        rabo(q, 20, y + 3, ((5, 2), (6, -4 + 3 * math.sin(f)), (9, -3 - 3 * math.sin(f - 1.2))))
        longe, perto = PASSO[(i + 4) % 8], PASSO[i]
        if not medo:
            braco(q, (13, y - 1), (10 + 3 * math.cos(f), y + 1))
        perna(q, (16, y + 4), (15 + longe[0], CHAO + longe[1]), "F")
        carimbar(q, CORPO, 11, y - 1, inclina * .5)
        perna(q, (17, y + 4), (16 + perto[0], CHAO + perto[1]))
        topo = y - 11 + (atras - sobe) // 2
        x = 8 + inclina
        if medo:                            # orelhas para trás e mãos na cabeça
            carimbar(q, CABECA, x, topo, 2, 4)
            rosto(q, x, topo, "medo", boca=True)
            aceno = i % 2
            braco(q, (11, y), (5 + aceno, y - 5 - aceno))
            braco(q, (19, y), (23 - aceno, y - 6 + aceno))
            if i % 4 < 2:                   # gota de suor
                q.set_at((x + 15, topo + 4 - i % 4), COMUNS["C"])
        else:
            carimbar(q, CABECA, x, topo, 1.6 + (atras - sobe) * .3, 4)
            rosto(q, x, topo, "bravo")
            braco(q, (15, y + 1), (13 - 4 * math.cos(f), y + 2 - abs(math.cos(f))))
        quadros.append(q)
    return quadros


def pisado():
    """Amassa, vira panqueca, vê estrelas e desamassa."""
    quadros = []
    for linhas, corpo, larga, olhos in (((0, 2, 3, 5, 6, 7, 8, 10), (0, 2, 5), 0, "x"), ((1, 3, 5, 7, 9), (4,), 3, "x"),
                                        ((2, 4, 7, 9), (4,), 4, "x"), ((0, 2, 3, 5, 6, 7, 8, 10), (0, 2, 5), 1, "medo")):
        q = tela(LADO, LADO)
        rabo(q, 21, CHAO - 1, ((4, 0), (6, -1), (8, -3 if larga < 3 else 0)))
        base = CHAO - len(corpo)
        for j, n in enumerate(corpo):
            linha = CORPO[n]
            for i in range(-larga, len(linha) + larga):
                letra = linha[max(0, min(len(linha) - 1, i))]
                ponto(q, 11 + i, base + j, "A" if letra == "." or i in (-larga, len(linha) + larga - 1) else letra)
        topo = base - len(linhas)
        for j, n in enumerate(linhas):      # a cabeça espalha para os dois lados do meio
            for i, letra in enumerate(CABECA[n]):
                if letra != ".":
                    fora = round((i - 7.5) / 7.5 * larga)
                    ponto(q, 8 + i + fora, topo + j, letra)
                    if larga:
                        ponto(q, 8 + i + fora + (1 if fora < larga else 0), topo + j, letra)
        rosto(q, 8, topo + (3 if larga > 2 else 5) - 7, olhos)
        for x in (9, 10, 19, 20):
            ponto(q, x + (0 if larga < 3 else (x - 14) // 4), CHAO, "E")
        if larga > 2:
            for n in range(3):
                volta = n * 2.1 + larga * 1.4
                ex, ey = 15 + 8 * math.cos(volta), topo - 5 + 2 * math.sin(volta)
                for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    q.set_at((round(ex) + i, round(ey) + j), COMUNS["Y" if (i, j) != (0, 0) else "W"])
        quadros.append(q)
    return quadros


def main():
    salvar("capanga_parado", parado())
    salvar("capanga_correr", correr())
    salvar("capanga_fuga", correr(medo=True))
    salvar("capanga_pisado", pisado())
    print("Capanga pronto em assets/sprites/")


if __name__ == "__main__":
    main()
