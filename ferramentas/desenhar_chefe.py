"""Desenha o chefão em pixel art, quadro a quadro, com poses de verdade.

Nada é recortado das imagens do Pedro: elas só servem de modelo. Cada quadro diz onde estão
os pés, o quadril, os ombros, as mãos e a cabeça, e o corpo inteiro é redesenhado naquela pose.
Os quadros têm 144 x 128, com os pés na linha 123 e o chefão virado para a esquerda.
Sai em assets/sprites/chefe_<animação>.png.
Uso:  python ferramentas/desenhar_chefe.py [outra pasta]     (não precisa do numpy)
"""
import math
import os
import sys

import pygame

from desenhar_sprites import CONTORNO, PASTA, contornar, tela

QUADRO = (144, 128)
FINO = 4                    # as formas nascem 4 vezes maiores, para a borda sair limpa
CHAO = 121                  # última linha da sola; o contorno ocupa as duas de baixo

PELO, PELO_CLARO, PELO_ESCURO = (168, 178, 200), (206, 214, 230), (124, 124, 150)
ORELHA, ORELHA_ESCURA = (164, 138, 146), (112, 88, 106)
MAO, MAO_CLARA, MAO_ESCURA = (128, 114, 122), (160, 146, 152), (92, 78, 92)
LOIRO, LOIRO_CLARO, LOIRO_ESCURO = (240, 226, 188), (255, 250, 232), (196, 172, 136)
VERDE, VERDE_CLARO, VERDE_ESCURO, VERDE_FUNDO = (10, 196, 78), (72, 226, 112), (8, 146, 76), (8, 104, 74)
AZUL, AZUL_CLARO, AZUL_ESCURO, LILAS = (52, 108, 212), (66, 190, 240), (46, 66, 156), (146, 112, 220)
BRANCO, PRATA, PRATA_ESCURA = (255, 255, 255), (212, 218, 232), (128, 134, 162)
LENTE, LENTE_CLARA, REFLEXO = (44, 52, 78), (84, 98, 134), (186, 198, 220)
VERMELHO, VERMELHO_ESCURO = (218, 46, 60), (150, 36, 62)
MARINHO, MARINHO_ESCURO = (72, 108, 160), (48, 70, 116)


# ---------------------------------------------------------------- formas
def curva(pontos, passos=6):
    """Contorno arredondado que passa por todos os pontos."""
    saida, n = [], len(pontos)
    for i in range(n):
        a, b, c, d = (pontos[(i + j) % n] for j in (-1, 0, 1, 2))
        for k in range(passos):
            t = k / passos
            saida.append(tuple(
                0.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t
                       + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)))
    return saida


def bola(x, y, rx, ry=None, giro=0):
    ry = ry or rx
    c, s = math.cos(giro), math.sin(giro)
    voltas = [2 * math.pi * i / 28 for i in range(28)]
    return [(x + rx * math.cos(v) * c - ry * math.sin(v) * s,
             y + rx * math.cos(v) * s + ry * math.sin(v) * c) for v in voltas]


def tubo(a, b, ra, rb):
    """Pedaço de braço, perna ou rabo: grossura ra em a e rb em b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d, dx / d
    return [[(a[0] + nx * ra, a[1] + ny * ra), (b[0] + nx * rb, b[1] + ny * rb),
             (b[0] - nx * rb, b[1] - ny * rb), (a[0] - nx * ra, a[1] - ny * ra)],
            bola(*a, ra), bola(*b, rb)]


def mascara(formas):
    grande = tela(QUADRO[0] * FINO, QUADRO[1] * FINO)
    for forma in formas:
        pygame.draw.polygon(grande, BRANCO, [(x * FINO, y * FINO) for x, y in forma])
    m = pygame.mask.from_surface(pygame.transform.smoothscale(grande, QUADRO), 120)
    # tira os pontinhos soltos que sobram na borda das curvas
    for x, y in m.outline():
        vizinhos = sum(m.get_at((x + a, y + b)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
                       if 0 <= x + a < QUADRO[0] and 0 <= y + b < QUADRO[1])
        if vizinhos <= 1 and m.count() > 12:
            m.set_at((x, y), 0)
    return m


class Desenho:
    def __init__(self):
        self.q = tela(*QUADRO)

    def colar(self, m, cor, onde=(0, 0)):
        self.q.blit(m.to_surface(setcolor=cor, unsetcolor=(0, 0, 0, 0)), onde)

    def parte(self, formas, cor, contorno=True):
        m = mascara(formas)
        if contorno:
            for passo in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                self.colar(m, CONTORNO, passo)
        self.colar(m, cor)
        return m

    def dentro(self, m, formas, cor):
        """Pinta só onde as formas caem dentro da parte m: sombras, luzes e estampas."""
        self.colar(m.overlap_mask(mascara(formas), (0, 0)), cor)

    def risco(self, m, pontos, cor):
        """Linha de um ponto de grossura, sem sair da parte m."""
        linha = tela(*QUADRO)
        pygame.draw.lines(linha, BRANCO, False, [(round(x), round(y)) for x, y in pontos])
        self.colar(m.overlap_mask(pygame.mask.from_surface(linha), (0, 0)), cor)

    def ponto(self, x, y, cor, largura=1, altura=1):
        self.q.fill(cor, (round(x), round(y), largura, altura))


def juntar(a, b, comprido_a, comprido_b, lado):
    """Onde fica o joelho ou o cotovelo entre a e b. lado escolhe para onde ele dobra."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(0.01, math.hypot(dx, dy))
    d2 = min(d, comprido_a + comprido_b - 0.01)
    ao_longo = (comprido_a ** 2 - comprido_b ** 2 + d2 * d2) / (2 * d2)
    fora = math.sqrt(max(0, comprido_a ** 2 - ao_longo ** 2)) * lado
    ux, uy = dx / d, dy / d
    return a[0] + ux * ao_longo - uy * fora, a[1] + uy * ao_longo + ux * fora


# ---------------------------------------------------------------- partes do corpo
def rabo(d, base, pontos):
    """pontos: por onde o rabo passa, contados a partir da base."""
    p = [(base[0] + x, base[1] + y) for x, y in pontos]
    p = [p[0]] + p + [p[-1]]
    caminho = []
    for i in range(1, len(p) - 2):
        a, b, c, e = p[i - 1:i + 3]
        for k in range(8):
            t = k / 8
            caminho.append(tuple(
                0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t
                       + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3) for j in (0, 1)))
    caminho.append(p[-1])
    n = len(caminho)
    formas, luz = [], []
    for i in range(n - 1):
        r, r2 = 2.7 - 1.9 * i / n, 2.7 - 1.9 * (i + 1) / n
        formas += tubo(caminho[i], caminho[i + 1], r, r2)
        if i < n * .8:
            luz += tubo((caminho[i][0], caminho[i][1] - .9), (caminho[i + 1][0], caminho[i + 1][1] - .9),
                        r * .45, r2 * .45)
    m = d.parte(formas, MAO_ESCURA)
    d.dentro(m, luz, MAO)


def no_tenis(tornozelo, giro, espelho):
    c, s = math.cos(giro), math.sin(giro)

    def por(*pontos):
        saida = []
        for x, y in pontos:
            x, y = x * TAMANHO_TENIS, y * TAMANHO_TENIS
            x, y = x * c - y * s, x * s + y * c
            saida.append((tornozelo[0] + (-x if espelho else x), tornozelo[1] + y))
        return saida
    return por


TAMANHO_TENIS = .92
FORMA_TENIS = [(6.8, .2), (1.6, -.6), (-3, -5), (-7, -4), (-8, 2), (-12, 4.5), (-17, 7), (-19.5, 10.5),
               (-19.5, 14), (-18, 16), (-8, 16), (7, 16), (8.8, 14), (8.5, 9), (7.5, 3)]


def tornozelo_no_chao(x, altura, giro):
    """Põe o ponto mais baixo do tênis a essa altura do chão e devolve o tornozelo."""
    baixo = max(px * math.sin(giro) + py * math.cos(giro) for px, py in FORMA_TENIS) * TAMANHO_TENIS
    return x, CHAO - altura - baixo


def tenis(d, tornozelo, giro=0, espelho=False, longe=False):
    por = no_tenis(tornozelo, giro, espelho)
    branco, prata = (PRATA, PRATA_ESCURA) if longe else (BRANCO, PRATA)
    m = d.parte([curva(por(*FORMA_TENIS), 4)], branco)
    d.dentro(m, [por((-6, 3), (9, 1), (10, 13), (-12, 13))], prata)
    d.dentro(m, [por((-21, 7.5), (-14.5, 7), (-11.5, 9.5), (-10.5, 13), (-21, 13))], MARINHO)       # bico
    d.dentro(m, [por((-21, 11), (-11, 11.5), (-10.5, 13), (-21, 13))], MARINHO_ESCURO)
    d.dentro(m, [por((2.5, 3), (10, 2), (10, 13), (4.5, 13), (4.5, 8))], MARINHO)                  # calcanhar
    d.dentro(m, [por((6.5, 3), (10, 2), (10, 13), (6.5, 13))], MARINHO_ESCURO)
    d.dentro(m, [por((-8.5, 6.5), (-4, 3.5), (1.5, 3), (3, 8), (0, 13), (-5, 13), (-3, 9))], VERMELHO)
    d.dentro(m, [por((-2.5, 9), (2.5, 8), (0, 13), (-4.5, 13))], VERMELHO_ESCURO)
    d.dentro(m, [por((-1.5, 4.5), (.6, 4.2), (-3.5, 12), (-6, 12))], branco)                        # faixa
    d.risco(m, por((-7.5, 4.5), (-2.5, 1.5)), CONTORNO)                                             # cadarço
    d.risco(m, por((-10.5, 6.3), (-6, 5)), PRATA_ESCURA)
    d.dentro(m, [por((-6.2, -3.5), (-2.4, -4), (-2.4, -.6), (-6.2, 0))], VERMELHO)                 # etiqueta
    d.risco(m, por((-1.4, -3), (0, 3), (6.5, 2.6)), PRATA_ESCURA)
    d.dentro(m, [por((-21, 11.8), (10, 11.8), (10, 17), (-21, 17))], branco)                        # sola
    d.dentro(m, [por((-21, 15), (10, 15), (10, 17), (-21, 17))], PRATA_ESCURA)
    d.risco(m, por((-20, 11.6), (9, 11.6)), CONTORNO)


# estampa: (ao longo da perna, de lado, tamanho, cor); anda junto com o pano
ESTAMPA = [(1, -5, 2.2, AZUL_CLARO), (3, 3, 1.7, LILAS), (5, -1, 1.5, AZUL_CLARO), (7, 6, 2.3, AZUL_CLARO),
           (8, -6, 1.6, LILAS), (10, 1, 2.3, AZUL_CLARO), (12, -4, 1.5, AZUL_CLARO), (13, 5, 1.5, LILAS),
           (6, 2, .8, BRANCO), (2, -1, .7, BRANCO), (11, -7, .8, BRANCO), (13, .5, .7, AZUL_ESCURO)]


def perna(d, quadril, pe, giro=0, espelho=False, longe=False, joelho=1, altura_do_pano=14.2):
    """Canela, tênis e perna da bermuda. pe é o tornozelo."""
    dobra = juntar(quadril, pe, 9.5, 10, joelho)
    m = d.parte(tubo(dobra, (pe[0], pe[1] + 1), 5, 4.4), MAO_ESCURA if longe else MAO)
    d.dentro(m, tubo((dobra[0] + 3, dobra[1]), (pe[0] + 3, pe[1]), 2.4, 2), MAO_ESCURA)
    tenis(d, pe, giro, espelho, longe)
    # a bermuda segue a coxa e cai um pouco para a canela
    alvo = (dobra[0] * .55 + pe[0] * .45 - quadril[0], dobra[1] * .55 + pe[1] * .45 - quadril[1])
    t = math.hypot(*alvo) or 1
    ux, uy = alvo[0] / t, max(.5, alvo[1] / t)

    def no_pano(ao_longo, de_lado):         # o pano pende: a barra inclina menos que a coxa
        return quadril[0] + ux * ao_longo - de_lado, quadril[1] + uy * ao_longo + ux * de_lado * .45
    h = altura_do_pano
    pano = [no_pano(-4, -8), no_pano(-4, 8), no_pano(h * .5, 9.4), no_pano(h, 10.3), no_pano(h + 1, 4),
            no_pano(h + .7, -4), no_pano(h - .2, -10.3), no_pano(h * .5, -9.4)]
    m = d.parte([pano], AZUL_ESCURO if longe else AZUL)
    for a, s, r, cor in ESTAMPA:
        if longe:
            cor = {AZUL_CLARO: AZUL, LILAS: (104, 84, 176), BRANCO: AZUL_CLARO}.get(cor, cor)
        d.dentro(m, [bola(*no_pano(a, s), r * 1.2, r * .8, a)], cor)
    lado_escuro = -1
    d.dentro(m, [[no_pano(-4, 7 * lado_escuro), no_pano(h + 2, 7.4 * lado_escuro),
                  no_pano(h + 2, 12 * lado_escuro), no_pano(-4, 12 * lado_escuro)]], AZUL_ESCURO)
    d.risco(m, [no_pano(h - 1.6, -11), no_pano(h - .8, 0), no_pano(h - 1.6, 11)], AZUL_ESCURO)
    return m


def bacia(d, esq, dir, topo):
    """Junta as duas pernas da bermuda, sem linha preta no meio."""
    m = d.parte([[(topo[0] - 15.5, topo[1] - 2), (topo[0] + 15.5, topo[1] - 2), (dir[0] + 7.6, dir[1] + 2),
                  ((esq[0] + dir[0]) / 2, max(esq[1], dir[1]) + 6), (esq[0] - 7.6, esq[1] + 2)]], AZUL, False)
    meio = (esq[0] + dir[0]) / 2
    for x, y, r, cor in ((-9, 2, 2, AZUL_CLARO), (-3, 5, 1.6, LILAS), (6, 3, 2.2, AZUL_CLARO), (11, 6, 1.4, LILAS),
                         (2, 1, 1, BRANCO), (-12, 6, 1.3, AZUL_CLARO)):
        d.dentro(m, [bola(topo[0] + x, topo[1] + y, r * 1.2, r * .8, x)], cor)
    d.risco(m, [(topo[0] - 1, topo[1]), (meio, max(esq[1], dir[1]) + 6)], CONTORNO)


def blusa(d, ombro, quadril, puxar=0):
    """Tronco: ombro e quadril são os meios de cima e de baixo. puxar mexe a barra."""
    ox, oy = ombro
    qx, qy = quadril

    comprido = math.hypot(qx - ox, qy - oy) or 1
    vx, vy = (qx - ox) / comprido, (qy - oy) / comprido

    def lado(t, s):         # t desce do ombro até a barra; s vai para os lados
        return ox + (qx - ox) * t + s * vy, oy + (qy - oy) * t - s * vx
    contorno = [lado(-.08, -6), lado(.03, -14), lado(.18, -17), lado(.55, -16.5), lado(.86, -18),
                lado(1, -18.4 + puxar), lado(1.045, -17 + puxar), lado(1.07, puxar), lado(1.045, 17 + puxar),
                lado(1, 18.4 + puxar),
                lado(.86, 18), lado(.55, 16.5), lado(.18, 17), lado(.03, 14), lado(-.08, 6)]
    m = d.parte([curva(contorno, 5)], VERDE)
    d.dentro(m, [curva([lado(.1, 13), lado(.4, 11), lado(.75, 13), lado(1.1, 9), lado(1.1, 24), lado(.1, 24)])],
             VERDE_ESCURO)
    d.dentro(m, [curva([lado(.3, 15.5), lado(.6, 14.5), lado(1, 16), lado(1.1, 24), lado(.3, 24)])], VERDE_FUNDO)
    d.dentro(m, [curva([lado(.9, -20), lado(.95, -4), lado(.89, 6), lado(.95, 20), lado(1.2, 20),
                        lado(1.2, -20)])], VERDE_ESCURO)
    d.dentro(m, [curva([lado(.08, -13), lado(.1, -9), lado(.35, -13), lado(.6, -14.5), lado(.3, -16)])], VERDE_CLARO)
    d.risco(m, [lado(.5, -20), lado(.53, 0), lado(.5, 20)], VERDE_ESCURO)            # costura
    d.risco(m, [lado(.72, -17), lado(.77, -9)], VERDE_ESCURO)                        # dobras do pano
    d.risco(m, [lado(.82, 4), lado(.77, 12)], VERDE_FUNDO)
    return m


def pescoco(d, m, ombro, balanco=0, giro=.3):
    """Gola, pescoço e as três correntes. balanco joga as correntes para o lado."""
    x, y = ombro[0] - 5 * math.sin(giro), ombro[1]
    d.dentro(m, [bola(x, y - 2, 11, 6.5)], VERDE_ESCURO)
    d.parte([bola(x, y - 4, 9, 6)], PELO_ESCURO, False)
    for largura, fundo in ((11, 23), (10, 17), (8.8, 11.5)):
        elos = []
        for i in range(91):
            volta = math.pi * i / 90
            t, queda = -math.cos(volta), math.sin(volta) ** .9
            px = round(x + largura * t + balanco * queda * fundo / 21)
            py = round(y - 4 + fundo * queda)
            if (px, py) not in elos:
                elos.append((px, py))
        for px, py in elos:                 # primeiro a sombra, depois os elos
            d.ponto(px, py + 1, CONTORNO)
        for px, py in elos:
            d.ponto(px, py, PRATA_ESCURA if (px + py) % 4 == 0 else BRANCO if (px + py) % 4 == 2 else PRATA)


def braco(d, ombro, cotovelo, punho, longe=False, corpo=None):
    """Manga inteira. corpo é a máscara da blusa: apaga a linha preta no ombro."""
    base, escuro, claro = (VERDE_ESCURO, VERDE_FUNDO, VERDE) if longe else (VERDE, VERDE_ESCURO, VERDE_CLARO)
    formas = tubo(ombro, cotovelo, 7.2, 6.2) + tubo(cotovelo, punho, 6.2, 5)
    m = d.parte(formas, base)
    d.dentro(m, tubo((ombro[0] + 3.5, ombro[1] + 4), (cotovelo[0] + 2.5, cotovelo[1] + 4), 5, 4)
             + tubo((cotovelo[0] + 2, cotovelo[1] + 4), (punho[0] + 2, punho[1] + 3.6), 4, 2.6), escuro)
    d.dentro(m, tubo((ombro[0] - 3, ombro[1] - 3), (cotovelo[0] - 3.4, cotovelo[1] - 3), 1.6, .8), claro)
    # dobras no cotovelo e o punho da blusa
    dx, dy = punho[0] - cotovelo[0], punho[1] - cotovelo[1]
    t = math.hypot(dx, dy) or 1
    nx, ny = -dy / t, dx / t
    for ao_longo in (.8, ):
        cx, cy = cotovelo[0] + dx * ao_longo, cotovelo[1] + dy * ao_longo
        d.risco(m, [(cx + nx * 6, cy + ny * 6), (cx - nx * 6, cy - ny * 6)], escuro)
    d.risco(m, [(cotovelo[0] - 1, cotovelo[1] - 3), (cotovelo[0] + 2, cotovelo[1] + 1)], VERDE_FUNDO)
    if corpo:
        corpo = corpo.copy()
        corpo.draw(m, (0, 0))
        d.dentro(corpo, [bola(ombro[0], ombro[1] - 1, 6)], base)
    return m


def mao(d, x, y, pose, giro=0, espelho=False):
    """pose: joia, cintura ou fechada. x, y é o punho; giro 0 aponta os dedos para cima."""
    c, s = math.cos(giro), math.sin(giro)

    def por(*pontos):
        saida = []
        for px, py in pontos:
            px = -px if espelho else px
            saida.append((x + px * c - py * s, y + px * s + py * c))
        return saida
    if pose == "aberta":
        dedos = []
        for ponta in ((-6.4, -11.5), (-2.4, -14.5), (2, -14.5), (6, -12)):
            raiz, fim = por((ponta[0] * .6, -6), ponta)
            dedos.append(d.parte(tubo(raiz, fim, 1.9, 1.6), MAO))
        d.parte(tubo(*por((4, -3), (9, -6.5)), 2, 1.6), MAO)
        m = d.parte([curva(por((-4.4, 0), (-5, -5), (-3, -8), (3, -8), (5, -4), (4, 0)))], MAO)
        d.dentro(m, [curva(por((-2.6, -2), (-2.8, -5), (0, -6), (2.6, -5), (2, -2)))], MAO_CLARA)
        return m
    if pose == "joia":
        dedao = d.parte([curva(por((-1, -9), (-1.4, -14), (-.4, -17.5), (2, -18), (3.4, -16), (3.6, -11), (4.5, -8)))], MAO)
        d.dentro(dedao, [curva(por((-1, -11), (-.9, -15), (.4, -17), (1, -14), (.8, -11)))], MAO_CLARA)
    palma = [(-5, 1), (-6.4, -3), (-6, -8), (-3, -10.4), (2, -10.4), (5.4, -8.4), (6, -4), (4.6, 1), (0, 2)]
    m = d.parte([curva(por(*palma))], MAO)
    d.dentro(m, [curva(por((1, 2), (3, -3), (4, -9), (8, -9), (8, 3)))], MAO_ESCURA)
    d.dentro(m, [curva(por((-5, -5), (-4.5, -8.5), (-1, -9.4), (-2, -7.4), (-4, -4)))], MAO_CLARA)
    if pose == "joia":
        for linha in (-7.2, -4.4, -1.6):
            d.risco(m, por((-6.5, linha), (.6, linha + .4)), CONTORNO)
    else:
        for coluna in (-3.2, 0, 3):
            d.risco(m, por((coluna, -10.5), (coluna * .9, -5)), CONTORNO)
        if pose == "cintura":               # anéis
            for coluna in (-1.6, 1.6):
                ax, ay = por((coluna, -6))[0]
                d.ponto(ax, ay, BRANCO, 2, 1)
                d.ponto(ax, ay + 1, PRATA_ESCURA, 2, 1)
    return m


def cabeca(d, x, y, giro=.3, tombo=0, aceno=0, cabelo=0, orelhas=0, boca="sorriso", oculos=(0, 0, 0),
           costas=False):
    """x, y é o queixo. giro vira o rosto para a esquerda, tombo inclina a cabeça,
    aceno positivo olha para baixo; cabelo e orelhas balançam atrasados."""
    cg, sg, ct, st = math.cos(giro), math.sin(giro), math.cos(tombo), math.sin(tombo)

    def p(px, py, pz=0):
        px, py = px * cg - pz * sg, py + pz * aceno
        return x + px * ct - py * st, y + px * st + py * ct

    # orelhas: a de longe fica mais estreita
    for lado in (-1, 1):
        estreita = 1 - (.28 if lado < 0 else .05) * giro / .4
        cx, cy = p(16.5 * lado, -26.5 + orelhas * lado * .5, -4)
        m = d.parte([bola(cx, cy, 7.2 * estreita, 8, .35 * lado + tombo + orelhas * .05)], PELO)
        dentro = [bola(cx + 1.2 * lado * estreita, cy + .8, 4.7 * estreita, 5.8, .35 * lado + tombo)]
        if costas:
            d.dentro(m, [bola(cx + 2 * lado, cy + 3, 5, 6)], PELO_ESCURO)
        else:
            d.dentro(m, dentro, ORELHA)
            d.dentro(m, [bola(cx - 1.6 * lado, cy + 2.4, 3.4 * estreita, 5, .35 * lado + tombo)], ORELHA_ESCURA)
        d.dentro(m, [bola(cx - 6 * lado, cy + 4, 4.4, 8, .35 * lado)], PELO)
        if lado < 0:                        # o picotado da orelha esquerda
            ax, ay = p(-23.4, -24, -4)
            pygame.draw.polygon(d.q, (0, 0, 0, 0), [(ax - 3, ay - 1), (ax + 2, ay + 1), (ax - 3, ay + 3)])
            d.q.set_at((round(ax + 2), round(ay + 1)), CONTORNO)

    # crânio com os tufos da bochecha, mais o focinho que avança para o lado do rosto
    cranio = [p(-5, .2, 3), p(-12, -3.4), p(-20.4, -9.2), p(-17.4, -10.8), p(-20.2, -13.8), p(-15.6, -18),
              p(-14, -24), p(-9, -29.5), p(0, -31), p(9, -29.5), p(14, -24), p(15.6, -18), p(20.2, -13.8),
              p(17.4, -10.8), p(20.4, -9.2), p(12, -3.4), p(5, .2, 3)]
    fx, fy = p(0, -6.4, 7)
    m = d.parte([cranio, bola(fx, fy, 9.5, 6.6, tombo)], PELO)
    d.dentro(m, [[p(23, -11), p(15, -10.5), p(10, -5.8, 3), p(2, -1.7, 6), p(-6, -1.6, 5), p(-13, -5.6),
                  p(-23, -9), p(-14, 3), p(10, 3)]], PELO_ESCURO)
    d.dentro(m, [curva([p(16, -25), p(12.5, -21), p(14, -15), p(19, -13), p(20, -20)])], PELO_ESCURO)
    d.dentro(m, [bola(*p(0, -10.6, 10), 5, 3.4, tombo), bola(*p(-11, -11.4, 5), 3.2, 1.6, tombo),
                 bola(*p(11, -11.4, 5), 3.4, 1.7, tombo)], PELO_CLARO)
    d.dentro(m, [curva([p(-8, -25, 6), p(0, -23, 8), p(7, -25, 6), p(0, -21.6, 8)])], PELO_CLARO)

    if costas:
        nuca(d, p, m, cabelo)
        return

    # sobrancelhas bravas
    for lado in (-1, 1):
        d.dentro(m, [[p(1.4 * lado, -20.8, 9), p(3 * lado, -23.4, 9), p(8 * lado, -26, 8), p(11 * lado, -25.4, 6),
                      p(6 * lado, -22.6, 8)]], PELO_CLARO)
        d.dentro(m, [[p(1.4 * lado, -20.4, 9), p(5.8 * lado, -23.2, 8), p(11.6 * lado, -24.4, 6), p(9.4 * lado, -22.6, 7),
                      p(4.6 * lado, -20.6, 9), p(2 * lado, -19.4, 9)]], CONTORNO)

    torto = oculos != (0, 0, 0)
    if torto:                               # sem os óculos no lugar, aparecem os olhos em X
        for lado in (-1, 1):
            for a, b in (((5, -18.4), (9.6, -13.8)), ((9.6, -18.4), (5, -13.8))):
                d.risco(m, [p(a[0] * lado, a[1], 8), p(b[0] * lado, b[1], 8)], CONTORNO)
    p_rosto = p

    def p(px, py, pz=0):
        c, s = math.cos(oculos[2]), math.sin(oculos[2])
        a, b = px, py + 15
        return p_rosto(oculos[0] + a * c - b * s, oculos[1] - 15 + a * s + b * c, pz)

    # óculos escuros: armação, lentes e reflexos
    hastes = [[p(-15.8, -19.6, 2), p(-12, -19.6, 6), p(-12, -17.6, 6), p(-15.8, -17.8, 2)],
              [p(15.8, -19.6, 0), p(12, -19.6, 6), p(12, -17.4, 6), p(15.8, -17.6, 0)],
              [p(-4, -18, 9), p(4, -18, 9), p(4, -16.4, 9), p(-4, -16.4, 9)]]
    d.parte(hastes, CONTORNO, False)
    for lado in (-1, 1):
        def lente(f, desce=0):
            return [p(lado * a, b, c) for a, b, c in (
                (1.9 + f, -19.2 + f, 9.6), (14 - f, -19.2 + f, 5.4), (13.8 - f, -14.6 + desce, 5.6),
                (11 - f * .6, -10.4 - f, 7), (4.8 + f * .6, -10.4 - f, 9), (2.1 + f, -14, 9.6))]
        d.parte([lente(0)], CONTORNO, False)
        vidro = d.parte([lente(1.05)], LENTE, False)
        centro = lado * 8
        d.dentro(vidro, [[p(centro - 2.6, -10, 8), p(centro + 1.6, -20, 8), p(centro + 3.4, -20, 8),
                          p(centro - .8, -10, 8)]], LENTE_CLARA)
        d.dentro(vidro, [[p(centro - 4.6, -12.6, 8), p(centro - 1.4, -20, 8), p(centro + .2, -20, 8),
                          p(centro - 3.6, -11, 8)]], REFLEXO)

    # nariz, boca e os dois dentes
    p = p_rosto
    nariz = d.parte([curva([p(-3.4, -10.6, 13), p(0, -11.6, 14), p(3.4, -10.6, 13), p(2.6, -8.2, 13),
                            p(0, -6.4, 13), p(-2.6, -8.2, 13)])], ORELHA_ESCURA, False)
    d.dentro(nariz, [bola(*p(-.6, -10.4, 14), 1.8, .8, tombo)], (206, 178, 186))
    d.risco(m, [p(0, -6.4, 13), p(0, -4.6, 11.5)], CONTORNO)
    if boca == "sorriso":
        d.risco(m, [p(-9.4, -9.8, 7), p(-7.6, -6.8, 9), p(-4, -4.6, 10.5), p(0, -3.8, 11), p(4, -4.6, 10.5),
                    p(7.8, -7, 9), p(9.8, -10, 7)], CONTORNO)
        d.risco(m, [p(8.8, -10.4, 7), p(10.8, -9.8, 7)], CONTORNO)
        dentes = p(0, -3.6, 11)
        d.ponto(dentes[0] - 2, dentes[1], BRANCO, 5, 2)
        d.ponto(dentes[0], dentes[1], PRATA_ESCURA, 1, 2)
        d.ponto(dentes[0] - 2, dentes[1] + 2, CONTORNO, 5, 1)
    else:                                   # gargalhada, grito ou dor
        larga, funda = {"gargalhada": (9.4, 4.6), "riso": (8.4, 1.6), "grito": (5, 3.6), "dor": (7, .4)}[boca]
        sobe = -9 if boca in ("gargalhada", "riso") else -5.4
        aberta = d.parte([curva([p(-larga, sobe, 8), p(-larga * .5, -5.6, 10.5), p(0, -5, 11), p(larga * .5, -5.6, 10.5),
                                 p(larga, sobe, 8), p(larga * .7, funda - 3, 9.5), p(0, funda, 10.5),
                                 p(-larga * .7, funda - 3, 9.5)], 4)], (92, 28, 50))
        if boca == "dor":                   # dentes cerrados
            d.dentro(aberta, [[p(-9, -9, 10), p(9, -9, 10), p(9, 3, 10), p(-9, 3, 10)]], BRANCO)
            for coluna in (-4, -1.4, 1.4, 4):
                d.risco(aberta, [p(coluna, -8, 10.5), p(coluna, 2, 10.5)], PRATA_ESCURA)
        else:
            d.dentro(aberta, [bola(*p(0, funda + .6, 10.5), larga * .6, 2.8, tombo)], VERMELHO)
            d.dentro(aberta, [[p(-2.4, -7, 11), p(2.4, -7, 11), p(2.2, -2.4, 11), p(-2.2, -2.4, 11)]], BRANCO)
            d.risco(aberta, [p(0, -6, 11), p(0, -2.4, 11)], PRATA_ESCURA)

    # topete: as pontas de cima balançam mais que a raiz
    def t(px, py, pz=5):
        solto = max(0, -28 - py) / 11
        return p(px + cabelo * solto * 1.6, py + abs(cabelo) * solto * .25, pz)
    m = d.parte([[t(-11.4, -26.4), t(-6, -26.6, 7), t(-2.4, -25, 8), t(0, -23, 9), t(2.4, -25.4, 8), t(6, -26.6, 7),
                  t(12, -26.4), t(13.4, -30), t(12, -30.6), t(13, -33.4), t(10, -33.4), t(10, -36.4), t(6.4, -35.6),
                  t(5, -38.6), t(1.4, -37), t(-1.4, -39.4), t(-3.8, -37), t(-7.4, -38), t(-7.8, -35.4),
                  t(-11, -35), t(-10.8, -32), t(-12.8, -30.6)]], LOIRO)
    d.dentro(m, [[t(12, -25), t(14, -31), t(13, -34), t(9.6, -32), t(7, -27.4, 7), t(2, -25.6, 8), t(0, -22, 9)]],
             LOIRO_ESCURO)
    d.dentro(m, [[t(5, -27.5, 7), t(9.4, -30), t(10, -33), t(6, -32)]], LOIRO)
    d.dentro(m, [curva([t(-9, -31), t(-6, -35), t(-3, -35.6), t(-5, -31)]),
                 curva([t(-2, -30), t(-.6, -36), t(2.4, -35.6), t(1.4, -31)])], LOIRO_CLARO)
    for fio in (((-9, -27), (-8, -31), (-5.6, -34.6)), ((-4, -26.4), (-3.4, -31), (-1, -35.6)),
                ((1.6, -26.4), (3.2, -31), (6, -34.6)), ((6, -27.4), (8, -30.6), (10.4, -32.4))):
        d.risco(m, [t(*f, 6) for f in fio], LOIRO_ESCURO)


def nuca(d, p, m, cabelo):
    """A cabeça vista de trás: o loiro desce até a nuca, como na segunda imagem do Pedro."""
    d.dentro(m, [curva([p(-15, -4), p(0, -1), p(15, -4), p(12, 3), p(-12, 3)])], PELO_ESCURO)

    def t(px, py):
        solto = max(0, -26 - py) / 12
        return p(px * 1.22 + cabelo * solto * 1.6, py)
    m = d.parte([[t(-11, -26), t(-11.6, -19), t(-9.6, -12), t(-6.4, -8), t(-4.6, -9.6), t(-2, -6), t(.4, -8.6),
                  t(3, -6), t(5, -9.4), t(7.4, -8.4), t(10, -13), t(11.6, -19), t(11.4, -26), t(12.8, -30),
                  t(10.4, -33), t(9.6, -36), t(6, -35.6), t(4, -38.6), t(1, -37), t(-2, -39.4), t(-4.4, -37),
                  t(-8, -37.4), t(-8.6, -34.4), t(-12, -32.6), t(-11.4, -29)]], LOIRO)
    d.dentro(m, [curva([t(12, -32), t(7, -24), t(6, -14), t(0, -9), t(8, -4), t(16, -18)])], LOIRO_ESCURO)
    d.dentro(m, [curva([t(-8, -30), t(-3, -35), t(0, -30), t(-4, -20), t(-7, -18)])], LOIRO_CLARO)
    for fio in (((-7, -34), (-8, -24), (-6, -12)), ((-1, -37), (-2, -24), (-1, -9)), ((5, -35), (4, -24), (4, -11)),
                ((9, -32), (9, -22), (7, -12))):
        d.risco(m, [t(*f) for f in fio], LOIRO_ESCURO)


def saco(d, x, y, giro=0):
    c, s = math.cos(giro), math.sin(giro)

    def por(*pontos):
        return [(x + a * c - b * s, y + a * s + b * c) for a, b in pontos]
    d.parte([por((-2, -7), (-5, -13), (0, -11.6), (5, -13), (2, -7))], VERMELHO)
    m = d.parte([curva(por((0, -8.6), (6, -6), (9.4, 1), (7.6, 7.6), (0, 9.4), (-7.6, 7.6), (-9.4, 1), (-6, -6)))],
                (62, 56, 86))
    d.dentro(m, [curva(por((9, -4), (5, 1), (3, 8), (0, 12), (12, 12)))], (44, 38, 64))
    d.dentro(m, [bola(*por((-4, -1))[0], 2, 3.4, giro + .5)], (116, 110, 140))
    d.risco(m, por((-1, -7), (-2, -2)), (44, 38, 64))
    d.risco(m, por((2, -7), (4, -3)), (44, 38, 64))


# ---------------------------------------------------------------- as animações
def pronto(d):
    return contornar(d.q)


def parado():
    """Gingando no ritmo: joga o peso de um lado para o outro, bate o pé e balança o joia."""
    quadros = []
    #        quadril     ombro       joia          bico   cabeça: x, y, giro, tombo, aceno  cabelo corrente
    tabela = [
        (0.0, 0.0,   0.0, 0.0,   0.0, 0.0, .00,    0,    0.0, 0.0, .28, .00, .00,    .0, 0.0),
        (-.7, 0.8,  -.8, 1.0,   -.4, 1.6, .05,     0,   -.8, 1.6, .33, -.03, .06,   .5, 0.6),
        (-1.5, 1.6, -2.0, 2.2,  -1.0, 3.4, .10,    0,   -2.4, 3.2, .38, -.07, .12,   .9, 0.9),
        (-1.2, 1.0, -1.8, 1.0,  -1.6, 0.4, .02,   .16,  -2.6, 1.2, .36, -.08, .03,   .2, 0.3),
        (-.4, 0.0,  -.6, -.6,   -2.0, -2.6, -.08, .28,  -1.0, -1.0, .30, -.03, -.04, -.7, -.5),
        (.6, 0.8,    .8, 0.8,   -1.2, -1.0, -.04, .16,   1.0, 1.2, .24, .03, .05,  -.9, -.9),
        (1.4, 1.6,   1.8, 2.0,   -.2, 1.8, .06,    0,    2.2, 3.0, .20, .07, .12,  -.4, -.8),
        (.8, 0.8,    1.0, 0.8,    .2, 0.8, .02,    0,    1.4, 1.2, .23, .04, .03,   .3, -.2)]
    rabos = [[(0, 0), (9, 9), (21, 13), (33, 9), (41, 11)], [(0, 0), (9, 10), (21, 14), (33, 11), (42, 8)],
             [(0, 0), (9, 11), (22, 14), (34, 10), (41, 3)], [(0, 0), (10, 11), (23, 12), (33, 5), (37, -4)],
             [(0, 0), (10, 10), (23, 10), (32, 2), (39, -5)], [(0, 0), (10, 9), (22, 9), (33, 4), (42, 0)],
             [(0, 0), (9, 8), (21, 10), (33, 8), (43, 6)], [(0, 0), (9, 8), (21, 12), (33, 9), (42, 10)]]
    for i, (qx, qy, ox, oy, jx, jy, jg, bico, cx, cy, giro, tombo, aceno, cabelo, corrente) in enumerate(tabela):
        d = Desenho()
        quadril, ombro = (73 + qx, 84 + qy), (73 + ox, 49 + oy)
        rabo(d, (quadril[0] + 10, 91 + qy), rabos[i])
        pe_e = tornozelo_no_chao(57, 0, 0)
        # bate a ponta do pé: o calcanhar fica no lugar e o bico sobe
        pe_d = tornozelo_no_chao(91, 0, bico)
        esq, dir = (quadril[0] - 9, 88 + qy), (quadril[0] + 9, 88 + qy)
        perna(d, dir, pe_d, bico, espelho=True, joelho=-1)
        perna(d, esq, pe_e, joelho=1)
        bacia(d, esq, dir, quadril)
        # braço de trás na cintura
        corpo = blusa(d, ombro, quadril, -qx * .3)
        od, md = (ombro[0] + 14, ombro[1] + 6), (quadril[0] + 18.5, quadril[1] - 4)
        cot = juntar(od, (md[0] + 4, md[1] - 2), 19, 16, -1)
        braco(d, od, cot, (md[0] + 4, md[1] - 2), corpo=corpo)
        mao(d, md[0] + 4, md[1] - 1.4, "cintura", -2.0)
        # braço do joia
        oe, me = (ombro[0] - 13.5, ombro[1] + 6), (42 + jx, 61 + jy)
        cot = juntar(oe, me, 17, 14.5, -1)
        braco(d, oe, cot, me, corpo=corpo)
        mao(d, me[0] - .6, me[1] - 1, "joia", jg)
        pescoco(d, corpo, ombro, corrente, giro)
        cabeca(d, 72 + cx, 49 + cy, giro, tombo, aceno, cabelo, cabelo)
        quadros.append(pronto(d))
    return quadros


# um passo inteiro do pé: x, altura do chão e giro (positivo levanta o bico)
# 6 pontos por quadro no chão: com 7 voltas por quadro, o pé não escorrega
PASSO = [(-15, 0, .32), (-9, 0, .0), (-3, 0, .0), (3, 0, .0), (9, 0, -.36),
         (9, 5, -.62), (-2, 7, -.2), (-13, 4, .24)]


def andar():
    """Marra: passada de calcanhar, corpo que sobe e desce e ombros que giram contra o quadril."""
    quadros = []
    sobe = [0.4, 2.2, .4, -1.4]             # encosta, afunda, passa, sobe
    for i in range(8):
        d = Desenho()
        f = 2 * math.pi * i / 8
        vai = math.cos(f)                   # 1: pé de cá na frente
        y = sobe[i % 4]
        quadril, ombro = (75 + .8 * vai, 84 + y), (72 - .6 * vai, 49 + y * 1.1)
        ponta = 5 * math.sin(f * 2 - 1)
        rabo(d, (quadril[0] + 12, 91 + y),
             [(0, 0), (10, 4 + ponta * .2), (21, 1 - ponta * .3), (31, -6 + ponta * .5), (38, -13 + ponta)])

        def pe(n, base):
            x, altura, giro = PASSO[n % 8]
            return tornozelo_no_chao(base + x, altura, giro), giro
        (perto, giro_p), (longe, giro_l) = pe(i, 79), pe(i + 4, 74)
        ql, qp = (quadril[0] - 5.6 + 1.6 * vai, 88 + y), (quadril[0] + 5.6 - 1.6 * vai, 88.6 + y)

        # braço de longe, por trás do corpo
        ol = (ombro[0] - 12, ombro[1] + 7)
        ml = (ol[0] - 2 - 13 * vai, ol[1] + 26 - 8 * max(0, vai))
        cot = juntar(ol, ml, 15, 14, -1)
        braco(d, ol, cot, ml, longe=True)
        mao(d, ml[0], ml[1], "fechada", math.pi + .7 * vai)

        perna(d, ql, longe, giro_l, longe=True, joelho=1)
        perna(d, qp, perto, giro_p, joelho=1)
        bacia(d, ql, qp, quadril)
        corpo = blusa(d, ombro, quadril, 1.2 * math.sin(f * 2))
        pescoco(d, corpo, ombro, 2.2 * math.sin(f + .6), .42)

        cabeca(d, 68 - .8 * vai, 49.5 + sobe[(i - 1) % 4] * 1.1, .46, -.04 + .05 * math.sin(f),
               .05 * sobe[(i - 1) % 4], 1.4 * math.sin(f * 2 - .8), 1.2 * math.sin(f * 2 - 1.2))

        # braço de cá, por cima de tudo
        op = (ombro[0] + 13, ombro[1] + 7)
        mp = (op[0] - 1 + 13 * vai, op[1] + 26 - 8 * max(0, -vai) - 2 * max(0, vai))
        cot = juntar(op, mp, 16, 14.5, -1)
        braco(d, op, cot, mp, corpo=corpo)
        mao(d, mp[0], mp[1], "fechada", math.pi - .6 * vai)
        quadros.append(pronto(d))
    return quadros


def figura(quadril, ombro, cab, pe_e, pe_d, mao_e, mao_d, cauda, corrente=0, cabelo=0, orelhas=None,
           boca="sorriso", oculos=(0, 0, 0), e_atras=False, d_frente=False, objeto=None, pernas=(9, 9), costas=False,
           perna_na_frente=False):
    """Monta o corpo inteiro em uma pose.

    cab: x e y do queixo, giro, tombo e aceno.      pe: x, altura do chão, giro e se aponta para a direita.
    mao: x e y do punho, pose, giro e para onde o cotovelo dobra.      objeto: saco na mão direita (x, y, giro).
    """
    d = Desenho()
    if not costas:
        rabo(d, (quadril[0] + 10, quadril[1] + 7), cauda)
    ql, qr = (quadril[0] - pernas[0], quadril[1] + 4), (quadril[0] + pernas[1], quadril[1] + 4)

    def as_pernas():
        for q, (x, alto, giro, direita), joelho in ((qr, pe_d, -1), (ql, pe_e, 1)):
            perna(d, q, tornozelo_no_chao(x, alto, giro), giro, espelho=direita, joelho=joelho)
        bacia(d, ql, qr, quadril)

    coluna = math.atan2(ombro[0] - quadril[0], quadril[1] - ombro[1])
    c, s = math.cos(coluna), math.sin(coluna)

    def do_ombro(x, y):
        return ombro[0] + x * c - y * s, ombro[1] + x * s + y * c

    def membro(mao_, lado, corpo):
        x, y, pose, giro, dobra = mao_
        inicio = do_ombro(13.6 * lado, 6)
        braco(d, inicio, juntar(inicio, (x, y), 17.5, 15.5, dobra), (x, y), corpo=corpo)
        mao(d, x, y, pose, giro, espelho=lado > 0)

    if objeto and not d_frente:
        saco(d, *objeto)
    if e_atras:
        membro(mao_e, -1, None)
    if not perna_na_frente:
        as_pernas()
    corpo = blusa(d, ombro, quadril)
    if perna_na_frente:
        as_pernas()
    if not d_frente:
        membro(mao_d, 1, corpo)
    if not e_atras:
        membro(mao_e, -1, corpo)
    if not costas:
        pescoco(d, corpo, ombro, corrente, cab[2])
    else:
        d.parte([bola(ombro[0], ombro[1] - 3, 9, 4)], PELO_ESCURO, False)
        for i in range(-9, 10):
            y = ombro[1] + 1 + 1.6 * (1 - (i / 9) ** 2)
            d.ponto(ombro[0] + i, y + 1, CONTORNO)
            d.ponto(ombro[0] + i, y, PRATA if i % 2 else PRATA_ESCURA)
        rabo(d, (quadril[0], quadril[1] + 7), cauda)
    cabeca(d, *cab, cabelo, cabelo if orelhas is None else orelhas, boca, oculos, costas)
    if d_frente:
        if objeto:
            saco(d, *objeto)
        membro(mao_d, 1, corpo)
    return pronto(d)


CAUDA = [(0, 0), (9, 9), (21, 13), (33, 9), (41, 6)]


def arremesso():
    """Pega o saco atrás do corpo, toma impulso, joga por cima e o corpo vai junto."""
    f = math.pi
    return [
        # abaixa para pegar
        figura((74, 89), (78, 57), (74, 58, .15, .16, .12), (56, 0, 0, False), (93, 0, 0, True),
               (48, 74, "fechada", -.9, -1), (108, 99, "fechada", f - .3, -1), CAUDA, .8, -.6, objeto=(110, 108, 2.3)),
        figura((74, 86), (77, 52), (74, 53, .2, .10, .06), (56, 0, 0, False), (92, 0, 0, True),
               (47, 66, "fechada", -.6, -1), (113, 74, "fechada", 1.7, -1), [(0, 0), (9, 10), (21, 14), (33, 12), (42, 12)],
               1, .8, objeto=(123, 77, 1.7)),
        # impulso para trás, com o pé da frente saindo do chão
        figura((78, 85), (84, 51), (82, 51, .30, .14, 0), (56, 1, .3, False), (94, 0, 0, True),
               (54, 50, "aberta", -.7, -1), (117, 43, "fechada", .9, -1), [(0, 0), (8, 10), (18, 15), (28, 14), (36, 16)],
               2, 1.2, boca="riso", objeto=(125, 34, .9)),
        figura((79, 85), (87, 51), (86, 51, .34, .18, -.04), (53, 6, .34, False), (94, 0, 0, True),
               (56, 44, "aberta", -.5, -1), (117, 34, "fechada", .6, -1), [(0, 0), (7, 11), (16, 16), (26, 17), (34, 21)],
               2.4, .6, boca="riso", objeto=(122, 24, .6)),
        figura((76, 85), (82, 50), (79, 50, .40, .08, 0), (46, 3, .24, False), (93, 0, -.12, True),
               (50, 62, "aberta", -.9, -1), (107, 25, "fechada", 0, -1), [(0, 0), (8, 11), (18, 14), (29, 13), (39, 17)],
               1, -1.2, boca="grito", objeto=(106, 16, 0)),
        # solta: o braço passa na frente do peito
        figura((69, 86), (62, 52), (63, 50, .55, -.10, .04), (42, 0, 0, False), (94, 0, -.34, True),
               (50, 82, "fechada", -2.2, -1), (42, 60, "aberta", -1.3, -1), [(0, 0), (11, 6), (24, 3), (35, -5), (43, -13)],
               -3, -1.8, boca="grito", d_frente=True),
        figura((67, 87), (57, 55), (56, 54, .55, -.16, .10), (41, 0, 0, False), (95, 0, -.46, True),
               (52, 88, "fechada", -2.4, -1), (37, 74, "aberta", -1.9, -1), [(0, 0), (11, 4), (24, -1), (34, -10), (40, -19)],
               -3.4, -1.2, boca="grito", d_frente=True),
        figura((69, 86.5), (62, 54), (61, 53, .48, -.10, .08), (43, 0, 0, False), (94, 0, -.24, True),
               (50, 84, "fechada", -2.2, -1), (52, 84, "fechada", -2.4, -1), [(0, 0), (11, 6), (24, 5), (35, 0), (42, -8)],
               -1, .8, boca="riso", d_frente=True),
        figura((72, 85), (70, 50), (69, 50, .36, -.03, .02), (51, 0, 0, False), (92, 0, 0, True),
               (44, 72, "fechada", -.8, -1), (91, 82, "fechada", -2.2, -1), CAUDA, .6, .6)]


def salto():
    """0 e 1 agacha; 2 sobe; 3 encolhe no alto; 4 cai com tudo; 5 bate no chão; 6 levanta."""
    f = math.pi
    return [
        figura((73, 88), (73, 55), (72, 56, .24, 0, .10), (55, 0, 0, False), (92, 0, 0, True),
               (46, 84, "fechada", -2.6, 1), (101, 84, "fechada", 2.6, -1), CAUDA, 0, .6),
        figura((74, 97), (72, 66), (70, 69, .28, -.03, .16), (52, 0, 0, False), (95, 0, 0, True),
               (42, 98, "fechada", -2.4, 1), (106, 98, "fechada", 2.4, -1), [(0, 0), (11, 5), (24, 6), (36, 2), (43, -5)], 0, 1),
        figura((74, 82), (71, 46), (70, 45, .30, -.05, -.10), (50, 0, -.55, False), (99, 3, -.5, True),
               (38, 32, "fechada", -.4, -1), (104, 32, "fechada", .4, 1), [(0, 0), (8, 8), (12, 17), (10, 25), (14, 32)],
               0, -1.6, boca="grito"),
        figura((74, 84), (72, 50), (71, 50, .28, .02, 0), (54, 17, .15, False), (94, 19, .15, True),
               (36, 48, "aberta", -.8, -1), (108, 48, "aberta", .8, 1), [(0, 0), (11, 7), (22, 7), (32, 0), (36, -10)],
               0, .3, boca="riso"),
        figura((74, 82), (73, 47), (72, 48, .24, .03, .16), (54, 5, .22, False), (94, 3, .22, True),
               (36, 26, "aberta", -.4, -1), (109, 26, "aberta", .4, 1), [(0, 0), (12, 0), (22, -9), (27, -21), (33, -31)],
               0, .6, boca="gargalhada"),
        figura((73, 101), (72, 72), (71, 77, .24, 0, .18), (48, 0, 0, False), (98, 0, 0, True),
               (38, 105, "fechada", -2.6, 1), (108, 105, "fechada", 2.6, -1), [(0, 0), (12, 8), (25, 8), (37, 4), (45, 7)],
               0, -1.4, boca="dor"),
        figura((73, 91), (73, 58), (72, 60, .24, 0, .08), (52, 0, 0, False), (94, 0, 0, True),
               (45, 86, "fechada", -2.6, 1), (102, 86, "fechada", 2.6, -1), CAUDA, 0, .8, boca="riso")]


def dano():
    """0 e 1: o tranco. De 2 em diante, tonto: a cabeça roda e o corpo procura o equilíbrio."""
    quadros = [
        figura((77, 86), (85, 53), (89, 52, .10, .30, -.06), (56, 5, .4, False), (94, 0, 0, True),
               (52, 34, "aberta", -.7, -1), (116, 42, "aberta", .7, 1), [(0, 0), (7, 11), (16, 17), (27, 16), (35, 20)],
               -3, -2, boca="grito", oculos=(1, -3, .10)),
        figura((77, 87), (83, 54), (86, 55, .14, .22, .02), (54, 2, .2, False), (95, 0, 0, True),
               (49, 46, "aberta", -.9, -1), (114, 56, "aberta", 1, 1), [(0, 0), (8, 11), (18, 16), (29, 13), (38, 15)],
               -2, 1.6, boca="dor", oculos=(1, -2, .16))]
    for i in range(6):
        v = 2 * math.pi * i / 6
        c, s = math.cos(v), math.sin(v)
        quadros.append(figura(
            (73 + 2 * c, 87 + s), (73 + 4.4 * c, 54 + 1.4 * s), (73 + 8 * c, 54 + 2.4 * s, .2 - .3 * c, .20 * c, .08 * s),
            (54, max(0, 2.4 * c), .16 * max(0, c), False), (94, max(0, -2.4 * c), .16 * max(0, -c), True),
            (45 + 3 * c, 74 + 5 * s, "aberta", -1.5 + .3 * s, -1), (104 + 3 * c, 74 - 5 * s, "aberta", 1.5 + .3 * s, 1),
            [(0, 0), (9, 9), (20, 11 + 2 * s), (31, 7 - 3 * s), (39, 6 + 4 * c)],
            -2.4 * s, 1.4 * s, boca="grito" if i % 3 else "dor", oculos=(-.6, 1.6 + s, .13 + .05 * c)))
    return quadros


def risada():
    """Joga a cabeça para trás, segura a barriga e aponta; os ombros sacodem a cada ha."""
    quadros = []
    sobe = [0, -2, 1.4, -1.6, 1.8, -1.6, 1.6, 0]
    tras = [.4, 1, .8, 1.1, .5, .1, .5, .3]          # quanto a cabeça vai para trás
    for i in range(8):
        y, a = sobe[i], tras[i]
        quadros.append(figura(
            (74, 85 + max(0, y) * .6), (75 + 3 * a, 51 + y), (75 + 6 * a, 51.4 + y * 1.5, .32, .17 * a - .05, -.10 * a + .04),
            (55, 0, 0, False), (92, 0, .2 if i in (1, 3, 5) else 0, True),
            (37 + (i % 2) * 1.6, 65 + y * 1.2, "aberta", -1.1 + .12 * (i % 2), -1),
            (84, 77 + y, "fechada", -1.5, -1),
            [(0, 0), (9, 9), (21, 12 + y), (32, 6 - y), (37, -4 + 2 * y)],
            (-1) ** i * 1.4, -y * .7, boca="gargalhada" if i % 2 or a > .7 else "riso"))
    return quadros


def derrota():
    """Tranco, perde o equilíbrio, os joelhos cedem, cai sentado e fica no chão com os óculos tortos."""
    f = math.pi
    return [
        figura((77, 86), (85, 52), (89, 51, .10, .30, -.06), (56, 6, .4, False), (94, 0, 0, True),
               (52, 32, "aberta", -.6, -1), (116, 38, "aberta", .7, 1), [(0, 0), (7, 11), (16, 17), (27, 16), (35, 20)],
               -3, -2, boca="grito", oculos=(1, -3, .10)),
        figura((75, 88), (69, 56), (64, 57, .34, -.22, .06), (50, 0, 0, False), (94, 0, -.3, True),
               (38, 66, "aberta", -1.2, -1), (100, 50, "aberta", .9, 1), [(0, 0), (11, 5), (23, 3), (33, -5), (39, -14)],
               3, 2, boca="dor", oculos=(-1, 0, -.12)),
        figura((76, 94), (81, 62), (84, 63, .16, .16, .10), (54, 0, 0, False), (97, 0, 0, True),
               (52, 92, "aberta", -2.4, 1), (110, 90, "aberta", 2.4, -1), [(0, 0), (9, 8), (21, 10), (33, 7), (41, 9)],
               -1.6, -1, boca="dor", oculos=(0, 1, .10)),
        figura((82, 97), (89, 65), (91, 64, .10, .20, -.04), (52, 9, .7, False), (106, 10, .7, True),
               (56, 58, "aberta", -.6, -1), (121, 58, "aberta", .7, 1), [(0, 0), (9, 2), (19, -5), (26, -16), (33, -24)],
               -2, -2.4, boca="grito", oculos=(1, -2, .14), perna_na_frente=True),
        figura((80, 109), (81, 79), (80, 85, .18, .02, .18), (40, 0, .85, False), (120, 0, .85, True),
               (58, 111, "aberta", -2.6, 1), (103, 111, "aberta", 2.6, -1), [(0, -2), (12, 2), (25, 2), (37, -2), (46, 1)],
               0, 1.8, boca="dor", oculos=(-1, 3, -.18), perna_na_frente=True),
        figura((80, 109), (82, 77), (76, 81, .26, -.20, .12), (40, 0, .75, False), (120, 0, .75, True),
               (59, 111, "fechada", -2.8, 1), (104, 111, "fechada", 2.8, -1), [(0, -2), (12, 3), (25, 4), (37, 4), (47, 4)],
               1, -.4, orelhas=-1.6, boca="dor", oculos=(-2, 4.6, -.26), perna_na_frente=True)]


def costas():
    """De costas, na chegada: ginga e balança o rabo antes de se virar."""
    quadros = []
    for i in range(8):
        v = 2 * math.pi * i / 8
        s, c = math.sin(v), math.cos(v)
        y = .9 - .9 * math.cos(2 * v)
        quadros.append(figura(
            (72 + 1.2 * s, 84 + y), (72 + 1.8 * s, 49 + y * 1.2), (72 + 2.4 * s, 49 + y * 1.6, -.06 * s, .06 * s, 0),
            (55, 0, 0, False), (89, 0, 0, True),
            (54 + s, 80 + y, "cintura", 2.0, 1), (103 + s, 60 + y * 1.4, "joia", .08 + .06 * s, 1),
            [(0, 0), (-3, 10), (-13 - 2 * c, 17), (-27 - 2 * c, 15 + 2 * s), (-39, 8 + 6 * s)], cabelo=-.9 * c, costas=True))
    return quadros


ANIMACOES = {"costas": costas, "parado": parado, "andar": andar, "arremesso": arremesso, "salto": salto,
             "dano": dano, "risada": risada, "derrota": derrota}


def main():
    pasta = sys.argv[1] if len(sys.argv) > 1 else PASTA
    os.makedirs(pasta, exist_ok=True)
    for nome, desenhar in ANIMACOES.items():
        quadros = desenhar()
        tira = tela(QUADRO[0] * len(quadros), QUADRO[1])
        for i, quadro in enumerate(quadros):
            tira.blit(quadro, (i * QUADRO[0], 0))
        pygame.image.save(tira, os.path.join(pasta, "chefe_" + nome + ".png"))
    print("Chefão pronto em", os.path.abspath(pasta))


if __name__ == "__main__":
    main()
