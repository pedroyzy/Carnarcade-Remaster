"""Marco Zero (Praça Rio Branco, Recife Antigo).

De perto, da esquerda para a direita: Edifício Maurício de Nassau (vidro escuro), o prédio do torreão na
esquina da Marquês de Olinda, a avenida arborizada, a Associação Comercial, a Caixa Cultural, os sobrados da
Alfredo Lisboa, o Centro de Artesanato (antigo armazém do porto), a praça aberta com a rosa dos ventos de
Cícero Dias e o palco do carnaval. Lá atrás, no arrecife: o Parque das Esculturas de Francisco Brennand.
"""
import math
import random
from functools import lru_cache

import pygame

from .comum import (ALTURA_FUNDO, LARGURA_FUNDO, LARGURA_LONGE, clarear, contornar, escurecer, letreiro,
                    misturar, ponta_quebrada, ret, tela)

BASE = 186                  # linha do pé dos prédios; daí para baixo é rua e praça
CAIS = 177                  # beira da praça, onde ela dá para a água
ACESA = (255, 206, 98)     # janela com a luz ligada
NADA = (0, 0, 0, 0)

# cores da rosa dos ventos, tiradas das fotos do piso
ROSA_VERDE, ROSA_AZUL, ROSA_OURO = (132, 196, 172), (104, 172, 206), (214, 178, 96)
ROSA_VINHO, ROSA_SALMAO, ROSA_BRANCO = (180, 112, 118), (226, 178, 152), (238, 234, 224)
LAJE, LAJE_CLARA, LAJE_JUNTA = (204, 164, 154), (216, 178, 166), (182, 140, 134)


class Pintura:
    """Um desenho e, na folha ao lado, o que acende nele à noite."""

    def __init__(self, largura, altura=ALTURA_FUNDO):
        self.q, self.luz = tela(largura, altura), tela(largura, altura)

    def colar(self, outra, x=0, y=0):
        """Põe outra pintura na frente: ela também tampa as luzes de trás."""
        tampa = pygame.mask.from_surface(outra.q).to_surface(setcolor=(255,) * 4, unsetcolor=NADA)
        self.luz.blit(tampa, (x, y), special_flags=pygame.BLEND_RGBA_SUB)
        self.q.blit(outra.q, (x, y))
        self.luz.blit(outra.luz, (x, y))

    def refletor(self, cx, pe, meia, alto):
        """Luz dourada que sobe pela parede, como à noite na praça."""
        for y in range(pe - alto, pe):
            subida = (pe - y) / alto
            abertura = meia * (.45 + .55 * subida)
            for x in range(int(cx - abertura), int(cx + abertura) + 1):
                if not (0 <= x < self.q.get_width() and 0 <= y < self.q.get_height()):
                    continue
                cor = self.q.get_at((x, y))
                if cor[3] and not self.luz.get_at((x, y))[3]:
                    forca = (1 - subida) * 1.3 - .7 * abs(x - cx) / abertura
                    degrau = max(0, min(3, int(forca * 4)))
                    if degrau:
                        self.luz.set_at((x, y), misturar(cor[:3], (255, 206, 110), .3) + (degrau * 66,))


def variar(cor, sorteio, quanto=6):
    d = sorteio.randint(-quanto, quanto)
    return tuple(max(0, min(255, c + d)) for c in cor)


def recuo(largura, j):
    """Quanto a linha j do topo de um arco redondo entra de cada lado."""
    r = largura / 2
    if j >= r:
        return 0
    return round(r - math.sqrt(max(0, r * r - (r - j - .5) ** 2)))


def janela(p, x, y, l, a, vidro, moldura, arco=False, caixilho=None, acesa=False, sombra=True):
    """Janela com moldura de 1 ponto, vidro com brilho no alto à esquerda e caixilho."""
    for j in range(-1, a + 1):
        r = recuo(l + 2, j + 1) if arco else 0
        ret(p.q, moldura, x - 1 + r, y + j, l + 2 - 2 * r, 1)
    for j in range(a):
        r = recuo(l, j) if arco else 0
        cor = escurecer(vidro, .78) if j == 0 or (arco and j < 2) else vidro
        ret(p.q, cor, x + r, y + j, l - 2 * r, 1)
        if acesa:
            ret(p.luz, ACESA if j > a // 3 else clarear(ACESA, .25), x + r, y + j, l - 2 * r, 1)
    if l >= 4 and a >= 6:
        ret(p.q, clarear(vidro, .3), x, y + a // 3 + 1, 1, a // 3)
    if caixilho:
        meio = x + l // 2
        ret(p.q, caixilho, meio, y + (1 if arco else 0), 1, a - (1 if arco else 0))
        ret(p.q, caixilho, x, y + a // 3, l, 1)
        if acesa:
            ret(p.luz, (172, 100, 66), meio, y + 1, 1, a - 1)
            ret(p.luz, (172, 100, 66), x, y + a // 3, l, 1)
    if sombra:
        ret(p.q, escurecer(moldura, .84), x - 1, y + a, l + 2, 1)


def cornija(q, x, y, largura, claro, alto=3, dentes=False):
    """Faixa saliente: luz em cima, sombra embaixo e, se quiser, dentículos."""
    ret(q, clarear(claro, .5), x, y, largura, 1)
    ret(q, claro, x, y + 1, largura, alto - 1)
    ret(q, escurecer(claro, .74), x, y + alto, largura, 1)
    if dentes:
        for i in range(x, x + largura, 3):
            ret(q, escurecer(claro, .8), i, y + alto - 1, 1, 2)


def balaustrada(q, x, y, largura, claro, alto=5):
    ret(q, escurecer(claro, .66), x, y + 1, largura, alto - 1)
    for i in range(x, x + largura, 2):
        ret(q, claro, i, y + 1, 1, alto - 1)
    ret(q, clarear(claro, .5), x, y, largura, 1)
    ret(q, claro, x, y + alto - 1, largura, 1)


def arredondar(q, x, largura, y1, y2, claro=.32):
    """Dá volume de cilindro: luz perto da esquerda e sombra na direita, em 6 tons."""
    for i in range(largura):
        u = (i + .5) / largura
        f = 1.03 - 1.15 * max(0, u - claro) ** 1.8 - .5 * max(0, claro - u) ** 1.4
        f = round(f * 16) / 16
        for y in range(y1, y2):
            cor = q.get_at((x + i, y))
            if cor[3]:
                q.set_at((x + i, y), tuple(max(0, min(255, int(c * f))) for c in cor[:3]))


def perspectiva(p, esquerda, direita, pe=BASE):
    """Encolhe as colunas para a parede lateral parecer que vai para longe."""
    largura, altura = p.q.get_size()
    nova = Pintura(largura, altura)
    for velha, pronta in ((p.q, nova.q), (p.luz, nova.luz)):
        for x in range(largura):
            f = esquerda + (direita - esquerda) * x / max(1, largura - 1)
            for y in range(altura):
                de = pe - round((pe - y) / f)
                if 0 <= de < altura:
                    pronta.set_at((x, y), velha.get_at((x, de)))
    return nova


def cupula(q, cx, pe, meia, altura, cor, forma=.5, gomos=5, ponta=0):
    """Cúpula com gomos. forma menor que .5 fica mais pontuda."""
    for j in range(altura):
        t = (j + .5) / altura                       # 0 no topo, 1 na base
        largura = meia * (1 - (1 - t) ** (1 / forma)) ** forma
        for x in range(math.ceil(-largura), math.floor(largura) + 1):
            u = x / max(1, largura)
            tom = 1.12 - .5 * abs(u + .35) ** 1.5 - .06 * (u > .55)
            if gomos and largura > 3:
                g = (math.asin(max(-1, min(1, u))) / math.pi + .5) * gomos
                if abs(g - round(g)) < .5 * gomos / (math.pi * largura):
                    tom -= .11
            tom = round(tom * 12) / 12
            q.set_at((cx + x, pe - altura + j), tuple(max(0, min(255, int(c * tom))) for c in cor))
    if ponta:
        topo = pe - altura
        ret(q, escurecer(cor, .62), cx, topo - ponta, 1, ponta)
        ret(q, escurecer(cor, .7), cx - 1, topo - ponta // 2, 3, 2)
        ret(q, escurecer(cor, .55), cx - 1, topo - 1, 3, 1)


# ---------------------------------------------------------------- vegetação
FOLHA = [(38, 86, 62), (54, 112, 68), (78, 142, 74), (112, 172, 84), (156, 200, 102)]


def copa(q, cx, cy, rx, ry, semente, tons=FOLHA):
    """Copa feita de cachos de folhas, clara no alto à esquerda."""
    sorteio = random.Random(semente)
    cachos = []
    for _ in range(int(rx * ry / 5)):
        a, r = sorteio.random() * 2 * math.pi, math.sqrt(sorteio.random())
        cachos.append((math.cos(a) * r, math.sin(a) * r))
    for u, v in cachos:
        pygame.draw.circle(q, tons[0], (round(cx + u * rx), round(cy + v * ry + 2)), 5)
    for u, v in sorted(cachos, key=lambda c: c[1], reverse=True):
        luz = -.75 * v - .45 * u + sorteio.uniform(-.3, .3)
        tom = 0 if luz < -.5 else 1 if luz < .05 else 2 if luz < .55 else 3
        x, y = round(cx + u * rx), round(cy + v * ry)
        pygame.draw.circle(q, tons[max(0, tom - 1)], (x + 1, y + 1), 3)
        pygame.draw.circle(q, tons[tom], (x, y), 2)
        for dx, dy in ((-2, 0), (0, -2), (2, -1)):
            if sorteio.random() < .6:
                q.set_at((x + dx, y + dy), tons[min(4, tom + 1)])


def tronco(q, pontos, grossura):
    casca = (112, 86, 74)
    for i in range(len(pontos) - 1):
        (x1, y1), (x2, y2) = pontos[i], pontos[i + 1]
        passos = max(1, int(abs(y2 - y1) + abs(x2 - x1)))
        for s in range(passos + 1):
            t = s / passos
            x, y = round(x1 + (x2 - x1) * t), round(y1 + (y2 - y1) * t)
            g = max(1, round(grossura * (1 - .5 * (i + t) / (len(pontos) - 1))))
            ret(q, casca, x - g // 2, y, g, 1)
            ret(q, clarear(casca, .25), x - g // 2, y, 1, 1)
            ret(q, escurecer(casca, .72), x - g // 2 + g - 1, y, 1, 1)


def arvore(largura, altura, semente, inclinada=1):
    """As castanholas grandes da praça: copa larga e baixa, tronco torto."""
    p = Pintura(largura, altura)
    cx = largura // 2
    pe = cx + inclinada * largura // 10
    meio = altura - altura // 3
    tronco(p.q, [(pe, altura - 1), (pe - inclinada * 3, meio + 8), (cx - inclinada * 6, meio - 8)], 6)
    tronco(p.q, [(pe - inclinada * 2, meio + 14), (cx + inclinada * largura // 5, meio - 8)], 4)
    copa(p.q, cx, altura * 32 // 100, largura / 2 - 6, altura * .24, semente)
    copa(p.q, cx - largura // 5, altura * 46 // 100, largura / 4, altura * .1, semente + 1)
    return p


def palmeira(largura, altura, semente, curva=2, folhas=9):
    """Palmeira da praça, com o tronco claro em anéis e o palmito verde."""
    sorteio = random.Random(semente)
    q = tela(largura, altura)
    cx, pe, topo = largura // 2, altura - 1, 23
    for y in range(topo, pe + 1):
        t = (pe - y) / (pe - topo)
        x = round(cx + curva * t * t)
        g = 4 if t < .12 else 3
        cor = (168, 152, 140) if t < .86 else (138, 164, 92)
        if y % 4 == 0 and t < .86:
            cor = (140, 122, 116)
        ret(q, cor, x - 1, y, g, 1)
        ret(q, clarear(cor, .22), x - 1, y, 1, 1)
        ret(q, escurecer(cor, .75), x + g - 2, y, 1, 1)
    cx += curva
    raio = min(largura / 2 - 3, 27)
    angulos = [212 - i * 244 / (folhas - 1) for i in range(folhas)]
    ordem = sorted(range(folhas), key=lambda i: (i % 2, abs(angulos[i] - 90)))
    for n, i in enumerate(ordem):
        a = math.radians(angulos[i] + sorteio.uniform(-4, 4))
        cor = [(40, 98, 66), (60, 128, 70), (90, 156, 78)][min(2, n * 3 // folhas)]
        alcance = raio * (.72 + .28 * abs(math.cos(a)) - .1 * (i % 2))
        fio = [(cx + alcance * t * math.cos(a),
                topo - alcance * 1.12 * t * math.sin(a) + raio * (.42 + .2 * abs(math.cos(a))) * t ** 2.4) for t in [s / 14 for s in range(15)]]
        for s in range(3, 15):                              # as folhinhas saem dos dois lados e caem
            (x0, y0), (x, y) = fio[s - 1], fio[s]
            dx, dy = x - x0, y - y0
            tamanho = max(1e-3, math.hypot(dx, dy))
            dx, dy = dx / tamanho, dy / tamanho
            folhinha = .8 + 3 * math.sin(math.pi * min(1, s / 14))
            for lado, tom in ((-1, cor), (1, escurecer(cor, .82))):
                px, py = dx * .7 - dy * lado, dy * .7 + dx * lado
                pygame.draw.line(q, tom, (round(x), round(y)),
                                 (round(x + px * folhinha), round(y + py * folhinha + folhinha * .45)))
        pygame.draw.lines(q, clarear(cor, .3), False, [(round(x), round(y)) for x, y in fio])
    ret(q, (150, 104, 60), cx - 2, topo + 1, 2, 2)
    ret(q, (120, 80, 52), cx + 1, topo + 1, 2, 3)
    return q


# ---------------------------------------------------------------- prédios
def nassau():
    """Edifício Maurício de Nassau: torre redonda moderna, de vidro escuro."""
    l, topo = 72, 50
    p = Pintura(l)
    vidro, faixa = (72, 82, 106), (124, 130, 146)
    ret(p.q, (96, 96, 110), 16, topo - 9, 34, 9)            # casa de máquinas
    ret(p.q, (132, 132, 144), 16, topo - 9, 34, 1)
    ret(p.q, (62, 58, 72), 0, topo, l, BASE - topo)
    ret(p.q, (158, 156, 164), 0, topo, l, 6)
    ret(p.q, (194, 190, 194), 0, topo, l, 1)
    sorteio = random.Random(3)
    colunas = [round(l / 2 - l / 2 * math.cos(math.pi * i / 16)) for i in range(17)]
    for a in range(12):
        y = topo + 8 + a * 10
        for i in range(16):
            x1, x2 = colunas[i], colunas[i + 1]
            cor = clarear(vidro, (.1, .26, .34, .2, .06)[min(4, i // 3)] + sorteio.uniform(-.03, .05))
            ret(p.q, cor, x1, y, x2 - x1, 8)
            ret(p.q, escurecer(cor, .84), x1, y + 5, x2 - x1, 3)
            ret(p.q, (54, 58, 76), x1, y, 1, 8)
            if sorteio.random() < .2 and x2 - x1 > 2:
                ret(p.luz, (232, 214, 150), x1 + 1, y + 1, x2 - x1 - 1, 5)
        ret(p.q, faixa, 0, y + 8, l, 1)
        ret(p.q, escurecer(faixa, .66), 0, y + 9, l, 1)
    ret(p.q, (66, 62, 78), 0, BASE - 15, l, 15)             # térreo recuado, com pilares
    for x in range(3, l, 11):
        ret(p.q, (152, 146, 150), x, BASE - 15, 3, 15)
        ret(p.luz, (226, 190, 118), x + 4, BASE - 11, 5, 10)
    arredondar(p.q, 0, l, topo, BASE, .28)
    return p


def predio_azul():
    """O vizinho azul-claro e branco, que aparece por trás do torreão."""
    l, topo = 48, 70
    p = Pintura(l)
    azul, branco = (132, 178, 206), (228, 236, 238)
    ret(p.q, azul, 0, topo, l, BASE - topo)
    cornija(p.q, 0, topo, l, branco)
    balaustrada(p.q, 0, topo - 5, l, branco)
    for a in range(4):
        y = topo + 9 + a * 27
        for x in range(4, l - 5, 9):
            janela(p, x, y, 4, 14, (74, 92, 116), branco, a % 2 == 0, branco, acesa=(x + a) % 4 == 0)
        ret(p.q, branco, 0, y + 19, l, 2)
        ret(p.q, escurecer(azul, .8), 0, y + 21, l, 1)
    return p


def predio_torreao():
    """Esquina da Marquês de Olinda com a Rio Branco: proa redonda, com mirante de colunas e cúpula creme."""
    muro, branco = (222, 216, 206), (246, 242, 230)
    sombra, vidro, ferro = (186, 178, 174), (92, 104, 124), (88, 78, 84)
    asa = Pintura(66)                                       # lado da avenida, que vai para longe
    topo = 76
    ret(asa.q, muro, 0, topo, 66, BASE - topo)
    cornija(asa.q, 0, topo, 66, branco, 4, True)
    for x, l in ((8, 16), (42, 16)):                        # frontões
        for j in range(8):
            ret(asa.q, branco if j < 2 else muro, x + 8 - j - 1, topo - 8 + j, 2 * j + 2, 1)
            ret(asa.q, sombra, x + 8 + j, topo - 8 + j, 1, 1)
        ret(asa.q, branco, x, topo - 1, l + 1, 1)
    balaustrada(asa.q, 26, topo - 5, 14, branco)
    for i, x in enumerate(range(3, 62, 10)):
        ret(asa.q, branco, x - 2, topo + 5, 2, 68)          # pilastras
        ret(asa.q, sombra, x, topo + 5, 1, 68)
        janela(asa, x + 2, topo + 10, 5, 19, vidro, branco, i % 2 == 0, branco, acesa=i in (1, 4))
        janela(asa, x + 2, topo + 40, 5, 25, vidro, branco, False, branco, acesa=i in (0, 3, 4))
        for g in range(x, x + 9, 2):
            ret(asa.q, ferro, g, topo + 60, 1, 6)
        ret(asa.q, ferro, x, topo + 60, 9, 1)
        janela(asa, x + 2, topo + 79, 5, 25, (104, 82, 74), branco, i in (1, 3), None, acesa=i in (1, 2))
        ret(asa.q, branco, x - 2, topo + 74, 2, 30)
        ret(asa.q, sombra, x, topo + 74, 1, 30)
    cornija(asa.q, 0, topo + 33, 66, branco, 2)
    cornija(asa.q, 0, topo + 68, 66, branco, 4)
    ret(asa.q, (96, 94, 106), 0, BASE - 7, 66, 7)
    asa.q.fill((232, 228, 236), special_flags=pygame.BLEND_RGB_MULT)

    proa = Pintura(34)
    topo, l, x0 = 70, 30, 2
    ret(proa.q, muro, x0, topo, l, BASE - topo)
    for x in (x0, x0 + 9, x0 + 20, x0 + 28):                # meias-colunas
        ret(proa.q, branco, x, topo + 5, 2, 68)
        ret(proa.q, branco, x, topo + 78, 2, 32)
    for y, alto in ((topo + 10, 24), (topo + 42, 26)):
        janela(proa, x0 + 12, y, 7, alto, vidro, branco, False, branco, acesa=True)
        janela(proa, x0 + 4, y + 1, 3, alto - 2, vidro, branco, acesa=y < 100)
        janela(proa, x0 + 24, y + 1, 3, alto - 2, vidro, branco, acesa=y > 100)
    janela(proa, x0 + 12, topo + 82, 7, 27, (158, 96, 56), branco, False, (118, 68, 48), sombra=False)
    ret(proa.q, vidro, x0 + 13, topo + 83, 5, 8)
    ret(proa.luz, ACESA, x0 + 13, topo + 83, 5, 8)
    janela(proa, x0 + 4, topo + 84, 3, 24, (120, 84, 68), branco)
    janela(proa, x0 + 24, topo + 84, 3, 24, (120, 84, 68), branco)
    ret(proa.q, (100, 96, 108), x0, BASE - 6, l, 6)
    cornija(proa.q, x0 - 1, topo, l + 2, branco, 4, True)
    cornija(proa.q, x0 - 1, topo + 36, l + 2, branco, 3)
    cornija(proa.q, x0 - 2, topo + 74, l + 4, branco, 3)
    for x in range(x0 - 1, x0 + l + 1, 2):                  # varanda de ferro
        ret(proa.q, ferro, x, topo + 67, 1, 7)
    ret(proa.q, ferro, x0 - 2, topo + 67, l + 4, 1)
    # mirante: tambor, colunas abertas e cúpula
    ret(proa.q, muro, x0 + 4, topo - 10, 22, 10)
    cornija(proa.q, x0 + 3, topo - 11, 24, branco, 2)
    ret(proa.q, (150, 142, 146), x0 + 8, topo - 32, 14, 3)
    for x in (5, 9, 14, 19, 23):
        ret(proa.q, branco, x0 + x, topo - 31, 2, 20)
        ret(proa.q, sombra, x0 + x + 1, topo - 31, 1, 20)
    ret(proa.luz, (255, 214, 130, 130), x0 + 7, topo - 29, 16, 17)
    cornija(proa.q, x0 + 3, topo - 36, 24, branco, 4)
    arredondar(proa.q, 0, 34, topo - 40, BASE, .34)
    cupula(proa.q, x0 + 15, topo - 36, 10, 11, (232, 208, 146), .5, 6, 5)
    p = Pintura(96)
    p.colar(perspectiva(asa, 1, .86), 30)
    p.colar(proa)
    for x in (16, 44, 66, 86):
        p.refletor(x, BASE - 6, 11, 58)
    p.refletor(16, 108, 14, 34)
    return p


def fundo_da_avenida():
    """A avenida Rio Branco entre as árvores, com o sobrado verde e um prédio alto lá no fim."""
    p = Pintura(74)
    q = p.q
    ret(q, (206, 210, 220), 40, 76, 25, BASE - 76)
    ret(q, (228, 230, 234), 40, 76, 25, 3)
    ret(q, (180, 184, 200), 58, 79, 7, 107)
    for y in range(84, 150, 6):
        ret(q, (142, 160, 184), 42, y, 15, 3)
        if y % 4 == 0:
            ret(p.luz, (236, 214, 150), 45, y, 6, 3)
    verde, claro = (158, 188, 138), (216, 226, 192)
    ret(q, verde, 0, 104, 26, BASE - 104)
    cornija(q, 0, 104, 26, claro)
    for a in range(3):
        for x in (3, 11, 19):
            janela(p, x, 112 + a * 24, 4, 12, (88, 104, 108), claro, False, claro, acesa=(a + x) % 3 == 0)
        ret(q, claro, 0, 130 + a * 24, 26, 1)
    ret(q, (152, 146, 150), 0, 172, 74, 14)                 # a rua sumindo lá longe
    for x in range(22, 62, 9):
        copa(q, x, 158 - (x % 4), 8, 11, x, [misturar(c, (150, 170, 180), .22) for c in FOLHA])
    for x in (30, 40, 50):
        ret(q, (120, 98, 92), x, 166, 2, 12)
    return p


def bandeirola(p, x, y, alto, cor):
    """Faixa vertical de exposição, como as da Caixa Cultural."""
    ret(p.q, cor, x, y, 4, alto)
    ret(p.q, clarear(cor, .3), x, y, 1, alto)
    ret(p.q, escurecer(cor, .8), x + 3, y, 1, alto)
    for j in range(y + 4, y + alto - 3, 3):
        ret(p.q, clarear(cor, .65), x + 1, j, 2, 1)


def associacao():
    """Associação Comercial de Pernambuco (1915): três cúpulas cinzentas, portas vinho e o arco grande."""
    pele, branco, sombra = (238, 206, 166), (248, 238, 220), (206, 184, 170)
    vinho, caixilho, cinza = (138, 62, 70), (196, 132, 122), (178, 178, 186)
    pedra = (142, 134, 138)
    topo = 78

    def parede(p, l):
        ret(p.q, pele, 0, topo, l, BASE - topo)
        for y in range(151, BASE - 7, 4):                   # pedra em fiadas no térreo
            ret(p.q, branco, 0, y, l, 3)
            ret(p.q, sombra, 0, y + 3, l, 1)
        ret(p.q, pedra, 0, BASE - 7, l, 7)
        ret(p.q, clarear(pedra, .3), 0, BASE - 7, l, 1)
        ret(p.q, escurecer(pedra, .85), 0, BASE - 3, l, 1)

    def faixas(p, x, l):
        cornija(p.q, x, topo, l, branco, 4, True)
        cornija(p.q, x, 110, l, branco, 3)
        cornija(p.q, x, 145, l, branco, 4)

    asa = Pintura(38)                                       # lado da avenida Rio Branco
    parede(asa, 38)
    for i, x in enumerate((3, 9, 15, 21, 27, 33)):
        janela(asa, x, 90, 3, 15, vinho, branco, True, acesa=i in (1, 4))
        janela(asa, x, 122, 3, 18, vinho, branco, False, acesa=i in (0, 1, 3))
        janela(asa, x, 156, 3, 21, vinho, branco, True, acesa=i in (2, 4))
    faixas(asa, 0, 38)
    asa.q.fill((228, 222, 230), special_flags=pygame.BLEND_RGB_MULT)
    asa = perspectiva(asa, .87, 1)

    def torre(acesas):
        p = Pintura(32)
        t = Pintura(28)
        parede(t, 28)
        for x in (0, 12, 26):
            ret(t.q, branco, x, topo + 4, 3 if x == 12 else 2, 62)
        for i, x in enumerate((4, 18)):
            janela(t, x, 88, 5, 18, vinho, branco, True, caixilho, acesas[i])
            janela(t, x, 118, 5, 20, vinho, branco, False, caixilho, acesas[1 - i])
            janela(t, x, 152, 5, 26, vinho, branco, False, caixilho, acesas[i])
        p.colar(t, 2)
        faixas(p, 1, 30)
        balaustrada(p.q, 2, 139, 28, branco, 6)
        ret(p.q, pele, 4, topo - 9, 24, 9)                  # tambor
        ret(p.q, branco, 3, topo - 10, 26, 3)
        ret(p.q, sombra, 4, topo - 7, 24, 1)
        ret(p.q, branco, 3, topo - 2, 26, 2)
        arredondar(p.q, 0, 32, topo - 10, BASE)
        cupula(p.q, 16, topo - 10, 12, 26, cinza, .62, 6, 9)
        for x, y in ((9, 14), (17, 13), (24, 14)):          # olhos-de-boi e enfeites na cúpula
            ret(p.q, (110, 108, 122), x - 1, topo - y - 2, 3, 3)
            ret(p.q, (214, 212, 214), x - 1, topo - y - 3, 3, 1)
        ret(p.q, (110, 108, 122), 15, topo - 27, 3, 4)
        ret(p.q, (214, 212, 214), 15, topo - 28, 3, 1)
        return p

    centro = Pintura(48)
    parede(centro, 48)
    q = centro.q
    for x in (0, 44):
        ret(q, branco, x, topo + 4, 4, 102)
        ret(q, sombra, x + 3, topo + 4, 1, 102)
    for i, x in enumerate((8, 20, 32)):
        janela(centro, x, 87, 8, 20, vinho, branco, True, caixilho, True)
        ret(q, branco, x + 9, 90, 2, 17)
    faixas(centro, 0, 48)
    ret(q, pele, 4, 114, 40, 30)
    for j in range(-3, 28):                                 # a janela grande em meia-lua
        r = recuo(40, j + 3)
        ret(q, branco if (j + 3) // 2 % 2 else sombra, 4 + r, 116 + j, 40 - 2 * r, 1)
    for j in range(25):
        r = recuo(34, j)
        ret(q, vinho if j > 1 else escurecer(vinho, .8), 7 + r, 117 + j, 34 - 2 * r, 1)
        ret(centro.luz, ACESA, 7 + r, 117 + j, 34 - 2 * r, 1)
    for f, cor in ((q, branco), (centro.luz, (172, 100, 66))):
        for x in (17, 29):
            ret(f, cor, x, 119, 2, 23)
        for x in (12, 23, 35):
            ret(f, caixilho if f is q else cor, x, 124, 1, 18)
        ret(f, caixilho if f is q else cor, 8, 130, 32, 1)
    balaustrada(q, 5, 137, 38, branco, 7)
    cornija(q, 3, 145, 42, branco, 4)
    ret(q, escurecer(vinho, .8), 9, 151, 30, 28)            # a porta de ferro vermelha
    for x in (9, 16, 28, 35):
        ret(q, vinho, x, 152, 4, 27)
        ret(q, clarear(vinho, .2), x, 152, 1, 27)
    ret(q, (62, 46, 58), 20, 157, 8, 22)
    ret(centro.luz, (240, 180, 96), 20, 157, 8, 22)
    ret(q, caixilho, 9, 156, 30, 1)
    for i in range(3):                                      # escadaria
        ret(q, clarear(pedra, .45 - i * .12), 14 - i * 3, BASE - 7 + i * 2, 20 + i * 6, 2)
    # frontão em curvas, com a figura no alto
    for x in range(48):
        u = abs(x - 23.5) / 24
        alto = 17 if u < .16 else 15 - round(9 * (u - .16)) if u < .42 else 8 - round(9 * (u - .42)) if u < .95 else 5
        ret(q, pele, x, topo - alto, 1, alto)
        ret(q, branco, x, topo - alto, 1, 2)
        ret(q, sombra, x, topo - alto + 2, 1, 1)
    ret(q, branco, 21, topo - 10, 6, 6)
    ret(q, sombra, 22, topo - 9, 4, 4)
    ret(q, escurecer(cinza, .8), 21, topo - 18, 6, 1)
    ret(q, cinza, 22, topo - 21, 4, 3)
    ret(q, cinza, 23, topo - 23, 2, 2)
    ret(q, cinza, 26, topo - 22, 1, 2)

    p = Pintura(142)
    fundos = Pintura(34)                                    # a cúpula maior, lá atrás
    ret(fundos.q, branco, 3, topo - 5, 28, 9)
    cupula(fundos.q, 17, topo - 5, 14, 24, escurecer(cinza, .95), .56, 6, 8)
    ret(fundos.q, (110, 108, 122), 12, topo - 20, 3, 3)
    ret(fundos.q, (110, 108, 122), 23, topo - 20, 3, 3)
    p.colar(fundos, 0, 9)
    p.colar(asa)
    p.colar(centro, 64)
    p.colar(torre((True, False)), 36)
    p.colar(torre((False, True)), 108)
    for x in (16, 52, 88, 124):
        p.refletor(x, BASE - 6, 15, 52)
        p.refletor(x, 110, 14, 30)
    return p


def casario():
    """Sobrado antigo cinza, de telha vermelha, na ruazinha entre os dois palacetes."""
    p = Pintura(34)
    q = p.q
    ret(q, (158, 142, 142), 0, 104, 34, 30)                 # paredão velho lá atrás
    ret(q, (178, 162, 156), 0, 104, 34, 1)
    for x, y in ((5, 110), (15, 110), (25, 110), (10, 119), (21, 119)):
        ret(q, (112, 98, 108), x, y, 5, 3)
    for j in range(13):
        ret(q, (196, 112, 92) if j % 3 else (166, 88, 82), 0, 128 + j, 34, 1)
    muro, claro = (206, 204, 198), (236, 234, 224)
    ret(q, muro, 0, 141, 34, BASE - 141)
    cornija(q, 0, 140, 34, claro)
    for i, x in enumerate((4, 14, 24)):
        janela(p, x, 147, 5, 12, (92, 88, 102), claro, True, claro, i == 1)
        janela(p, x, 168, 5, 17, (92, 82, 92), claro, True, None, i == 2)
    ret(q, claro, 0, 162, 34, 2)
    return p


def caixa_cultural():
    """Caixa Cultural (1912), antigo banco inglês: amarela, com duas cúpulas de bronze e agulhas."""
    ouro, creme, sombra = (236, 200, 130), (248, 238, 212), (206, 178, 142)
    vidro, folha, pedra = (84, 90, 108), (204, 208, 194), (118, 118, 132)
    bronze = (176, 142, 120)
    topo = 84

    def parede(p, l):
        ret(p.q, ouro, 0, topo, l, BASE - topo)
        for y in range(topo + 8, 172, 4):
            ret(p.q, escurecer(ouro, .94), 0, y, l, 1)
        ret(p.q, pedra, 0, BASE - 13, l, 13)
        ret(p.q, clarear(pedra, .28), 0, BASE - 13, l, 1)
        ret(p.q, escurecer(pedra, .85), 0, BASE - 7, l, 1)

    def faixas(p, x, l):
        cornija(p.q, x, topo, l, creme, 5, True)
        ret(p.q, creme, x, 109, l, 1)
        cornija(p.q, x, 136, l, creme, 3)

    def vergas(p, x, l):                                    # o arquinho em cima da janela do meio
        for j in range(3):
            ret(p.q, creme, x - 1 - j // 2, 113 + j, l + 2 + j // 2 * 2, 1)
        ret(p.q, sombra, x - 2, 116, l + 4, 1)

    asa = Pintura(40)
    parede(asa, 40)
    for i, x in enumerate(range(3, 38, 6)):
        janela(asa, x, 93, 3, 13, folha, creme, acesa=i in (0, 3))
        ret(asa.q, creme, x - 1, 114, 5, 2)
        janela(asa, x, 118, 3, 14, folha, creme, acesa=i in (2, 3, 5))
        janela(asa, x, 146, 4, 25, vidro, creme, True, acesa=i % 2 == 0)
    faixas(asa, 0, 40)
    asa.q.fill((230, 224, 226), special_flags=pygame.BLEND_RGB_MULT)
    asa = perspectiva(asa, .88, 1)

    def torre(acesas):
        p, t = Pintura(32), Pintura(28)
        parede(t, 28)
        for i, x in enumerate((5, 18)):
            janela(t, x, 92, 5, 14, folha, creme, False, creme, acesas[i])
            janela(t, x, 117, 5, 15, folha, creme, False, creme, acesas[1 - i])
            janela(t, x, 143, 5, 5, vidro, creme, acesa=acesas[i])
            janela(t, x, 154, 5, 16, vidro, creme, False, folha, acesas[1 - i])
        ret(t.q, creme, 11, 110, 6, 5)
        ret(t.q, sombra, 12, 115, 4, 1)
        p.colar(t, 2)
        faixas(p, 1, 30)
        ret(p.q, creme, 1, 149, 30, 1)
        ret(p.q, creme, 2, topo - 8, 28, 8)                 # platibanda e grelha embaixo da cúpula
        ret(p.q, sombra, 2, topo - 5, 28, 1)
        ret(p.q, (102, 88, 92), 3, topo - 14, 25, 6)
        ret(p.luz, (255, 196, 96), 4, topo - 13, 23, 4)
        for x in range(3, 28, 3):
            ret(p.q, bronze, x, topo - 14, 1, 6)
            ret(p.luz, (190, 122, 70), x, topo - 13, 1, 4)
        ret(p.q, bronze, 3, topo - 11, 25, 1)
        arredondar(p.q, 0, 32, topo - 14, BASE)
        cupula(p.q, 15, topo - 14, 12, 14, bronze, .5, 8)
        ret(p.q, (122, 94, 88), 15, topo - 45, 1, 17)       # a agulha
        ret(p.q, (150, 118, 104), 14, topo - 33, 3, 5)
        return p

    meio = Pintura(26)
    parede(meio, 26)
    vergas(meio, 9, 8)
    janela(meio, 9, 92, 8, 15, folha, creme, False, creme, True)
    janela(meio, 9, 119, 8, 14, folha, creme, False, creme, True)
    faixas(meio, 0, 26)
    for j in range(5):                                      # cobertura curva da entrada
        r = (5, 3, 1, 0, 0)[j]
        ret(meio.q, clarear(creme, .4) if j < 1 else creme, r, 143 + j, 26 - 2 * r, 1)
    ret(meio.q, sombra, 0, 148, 26, 1)
    ret(meio.q, creme, 4, 149, 18, 37)
    janela(meio, 8, 151, 10, 6, vidro, sombra, acesa=True)
    ret(meio.q, (52, 104, 176), 7, 159, 12, 5)              # a plaquinha azul da entrada
    ret(meio.q, (236, 240, 244), 9, 161, 8, 1)
    ret(meio.luz, (92, 160, 236), 7, 159, 12, 5)
    ret(meio.luz, (255, 255, 255), 9, 161, 8, 1)
    ret(meio.q, (66, 60, 74), 8, 166, 10, 20)
    ret(meio.q, vidro, 9, 167, 3, 19)
    ret(meio.luz, (240, 196, 112), 9, 167, 8, 18)

    ala = Pintura(76)                                       # a ala comprida, da Alfredo Lisboa
    parede(ala, 76)
    for y in range(topo + 6, BASE - 13, 4):                 # cunhais de pedra
        ret(ala.q, creme, 0, y, 6 if y // 4 % 2 else 8, 3)
        ret(ala.q, creme, 70 if y // 4 % 2 else 68, y, 8, 3)
    for i, x in enumerate((13, 27, 41, 55)):
        janela(ala, x, 92, 8, 15, folha, creme, False, creme, i in (1, 2))
        vergas(ala, x, 8)
        janela(ala, x, 119, 8, 14, folha, creme, False, creme, i in (0, 3))
        for j in range(-2, 30):
            r = recuo(14, j + 2)
            ret(ala.q, creme if j > 1 or j % 2 else sombra, x - 3 + r, 143 + j, 14 - 2 * r, 1)
        janela(ala, x, 145, 8, 27, vidro, sombra, True, (120, 128, 142), True)
        ret(ala.q, creme, x + 3, 140, 2, 4)
    faixas(ala, 0, 76)
    for x in range(1, 76, 15):                              # platibanda
        ret(ala.q, creme, x, topo - 6, 4, 6)
        ret(ala.q, sombra, x + 3, topo - 6, 1, 6)
    ret(ala.q, creme, 0, topo - 4, 76, 4)
    ret(ala.q, sombra, 0, topo - 3, 76, 1)

    p = Pintura(196)
    p.colar(asa)
    p.colar(meio, 67)
    p.colar(torre((True, False)), 38)
    p.colar(torre((False, True)), 90)
    ret(p.q, creme, 68, topo - 5, 24, 5)
    ret(p.q, sombra, 68, topo - 3, 24, 1)
    p.colar(ala, 120)
    bandeirola(p, 35, 94, 36, (206, 120, 78))
    bandeirola(p, 121, 94, 36, (178, 66, 78))
    for x in (12, 30, 54, 80, 106):
        p.refletor(x, BASE - 12, 13, 38)
        p.refletor(x, 135, 13, 40)
    for x in (126, 142, 156, 170, 186):
        p.refletor(x, BASE - 12, 9, 34)
        p.refletor(x, 135, 9, 42)
    return p


def sobrado_azul():
    """O sobrado azul de balaústres brancos e esquadrias vermelhas, vizinho da Caixa."""
    l, topo = 48, 74
    p = Pintura(l)
    azul, branco, vinho = (142, 184, 212), (238, 242, 242), (156, 68, 70)
    ret(p.q, azul, 0, topo, l, BASE - topo)
    cornija(p.q, 0, topo, l, branco, 3, True)
    for x in range(0, l, 11):
        ret(p.q, branco, x, topo - 7, 4, 7)
    ret(p.q, branco, 0, topo - 5, l, 2)
    ret(p.q, escurecer(azul, .85), 0, topo - 3, l, 3)
    for a in range(4):
        y = topo + 9 + a * 27
        for i, x in enumerate((5, 17, 26, 37)):
            janela(p, x, y, 6, 17, vinho, branco, a % 2 == 0, (206, 146, 140), (a * 3 + i) % 4 == 0)
        ret(p.q, branco, 13, topo + 4, 2, BASE - topo - 4)
        ret(p.q, branco, 34, topo + 4, 1, BASE - topo - 4)
        if a < 3:
            balaustrada(p.q, 1, y + 13, l - 2, branco, 5)
            cornija(p.q, 0, y + 18, l, branco, 2)
    return p


def sobrado(l, topo, cor, telhado, semente):
    """Sobrados coloridos da avenida Alfredo Lisboa."""
    p = Pintura(l)
    branco = (240, 234, 226)
    ret(p.q, cor, 0, topo, l, BASE - topo)
    if telhado:
        for j in range(9):
            ret(p.q, (202, 116, 92) if j % 3 else (172, 92, 82), 2 + max(0, 5 - j), topo - 9 + j, l - 4 - 2 * max(0, 5 - j), 1)
    else:
        for j in range(8):
            r = recuo(l - 12, j)
            ret(p.q, cor if j > 1 else branco, 6 + r, topo - 8 + j, l - 12 - 2 * r, 1)
    cornija(p.q, 0, topo, l, branco)
    sorteio = random.Random(semente)
    for a in range(3):
        y = topo + 9 + a * 24
        for x in range(4, l - 7, 11):
            janela(p, x, y, 5, 14, (92, 100, 116), branco, a % 2 == semente % 2, branco, sorteio.random() < .4)
        ret(p.q, branco, 0, y + 18, l, 1)
        ret(p.q, escurecer(cor, .84), 0, y + 19, l, 1)
    ret(p.q, escurecer(cor, .8), l - 1, topo, 1, BASE - topo)
    return p


PER_NAM_BUCO = {
    "P": "1111 1001 1111 1000 1000", "E": "1111 1000 1110 1000 1111", "R": "1110 1001 1110 1010 1001",
    "N": "1001 1101 1011 1001 1001", "A": "0110 1001 1111 1001 1001", "M": "1001 1111 1111 1001 1001",
    "B": "1110 1001 1110 1001 1110", "U": "1001 1001 1001 1001 0110", "C": "0111 1000 1000 1000 0111",
    "O": "0110 1001 1001 1001 0110"}


def artesanato():
    """Centro de Artesanato de Pernambuco: o antigo armazém do porto, com a boca em pórtico de concreto."""
    l, meio, beiral, topo = 122, 61, 122, 96
    p = Pintura(l)
    q = p.q
    concreto, reboco, escuro = (196, 188, 176), (232, 224, 210), (78, 76, 90)

    def telhado(x):
        return round(topo + (beiral - topo) * abs(x - meio) / meio)

    for x in range(l):
        y = telhado(x)
        ret(q, concreto, x, y, 1, BASE - y)
        ret(q, clarear(concreto, .45), x, y, 1, 2)
        ret(q, escurecer(concreto, .8), x, y + 7, 1, 1)
        if 9 <= x < l - 9:                                  # a sombra embaixo do telhado
            ret(q, escuro, x, y + 8, 1, BASE - y - 8)
            ret(q, (112, 132, 150), x, y + 8, 1, 1)
            if (x - 9) % 13 == 0:                           # telha e tesouras de ferro
                ret(q, (98, 96, 110), x, y + 9, 1, 22)
    for a, b in ((10, 60), (111, 61)):
        pygame.draw.line(q, (128, 126, 138), (a, telhado(a) + 18), (b, telhado(b) + 13))
    ret(q, (128, 126, 138), 10, 134, l - 20, 1)
    ret(q, escurecer(concreto, .78), l - 5, beiral + 3, 5, BASE - beiral - 3)
    ret(q, clarear(concreto, .3), 0, beiral + 2, 2, BASE - beiral - 2)
    for x, largura, y in ((10, 32, 132), (82, 30, 136)):    # os dois painéis brancos
        ret(q, reboco, x, y, largura, BASE - y)
        ret(q, clarear(reboco, .5), x, y, largura, 1)
        ret(q, escurecer(reboco, .82), x + largura - 2, y, 2, BASE - y)
    ret(q, reboco, 42, 142, 40, 6)
    ret(q, escurecer(reboco, .8), 42, 147, 40, 1)
    for i in range(5):                                      # a parede de vidro
        for j in range(4):
            x, y = 42 + i * 8, 148 + j * 9
            ret(q, (118, 146, 164) if (i + j) % 3 else (142, 170, 182), x + 1, y + 1, 7, 8)
            ret(q, (90, 112, 134), x + 5, y + 5, 3, 4)
            ret(q, (222, 222, 216), x, y, 8, 1)
            ret(q, (222, 222, 216), x, y, 1, 9)
            ret(p.luz, (255, 222, 146) if (i + j) % 3 else (255, 236, 182), x + 1, y + 1, 7, 8)
    cores = [(82, 150, 178), (208, 140, 78), (188, 92, 110), (120, 160, 104), (142, 110, 164)]
    n = 0
    for linha, palavra in enumerate(("PER", "NAM", "BUCO")):    # o letreiro colorido da fachada
        x = 14
        for letra in palavra:
            for j, pontos in enumerate(PER_NAM_BUCO[letra].split()):
                for i, ponto in enumerate(pontos):
                    if ponto == "1":
                        cor = cores[n % 5]
                        for f in (q, p.luz):
                            ret(f, escurecer(cor, .86) if f is p.luz else cor, x + i, 141 + linha * 9 + j + j // 3, 1,
                                2 if j in (2, 4) else 1)
            x += 6
            n += 1
    ret(q, (138, 126, 126), 14, 137, 18, 1)
    ret(q, (138, 126, 126), 14, 169, 20, 1)
    p.refletor(26, BASE - 4, 15, 50)
    p.refletor(97, BASE - 4, 14, 48)
    for x in range(3, 41, 7):                               # vasos de planta na entrada
        copa(q, x + 2, BASE - 7, 3, 2, x)
        ret(q, (224, 218, 208), x, BASE - 4, 6, 4)
        ret(q, (186, 178, 174), x + 4, BASE - 4, 2, 4)
    return p


# ---------------------------------------------------------------- praça
def lajes(q, x1, x2, topo):
    """Lajes rosadas de granito, maiores na frente e miúdas ao fundo."""
    sorteio = random.Random(12)
    y, altura, fiada = topo, 1, 0
    while y < ALTURA_FUNDO:
        passo = 9 + altura * 5
        for x in range(x1 - (fiada % 2) * passo // 2, x2, passo):
            a, b = max(x1, x), min(x2, x + passo)
            if b > a:
                ret(q, variar(LAJE if sorteio.random() < .6 else LAJE_CLARA, sorteio, 5), a, y, b - a, altura)
                if altura > 1 and x >= x1:
                    ret(q, LAJE_JUNTA, x, y, 1, altura)
        ret(q, LAJE_JUNTA, x1, y + altura, x2 - x1, 1)
        y += altura + 1
        altura = min(4, altura + 1)
        fiada += 1


def cor_da_rosa(raio, angulo):
    """Cor da obra de Cícero Dias em um ponto (raio de 0 a 1, ângulo em voltas)."""
    if raio > .88:
        return (208, 204, 194)
    if raio > .8:
        return ROSA_AZUL
    if raio > .6:
        return (212, 162, 138) if angulo * 12 % 1 < .06 else ROSA_SALMAO
    if raio > .53:
        return ROSA_BRANCO
    if raio < .1:
        return (214, 208, 200)
    if raio < .19:
        return ROSA_VINHO
    fatia = angulo * 4 % 1                      # quatro pontas verdes e, entre elas, os cacos coloridos
    if fatia < .46:
        return ROSA_VERDE
    if fatia < .62:
        return ROSA_OURO
    if fatia < .8:
        return ROSA_AZUL if raio > .36 else ROSA_VINHO
    return ROSA_VINHO if raio > .36 else ROSA_OURO


def rosa_dos_ventos(q, cx, cy, rx, ry):
    for y in range(max(CAIS + 1, cy - ry), min(ALTURA_FUNDO, cy + ry + 1)):
        for x in range(cx - rx, cx + rx + 1):
            u, v = (x - cx) / rx, (y - cy) / ry
            raio = math.hypot(u, v)
            if raio <= 1:
                q.set_at((x, y), cor_da_rosa(raio, (math.atan2(v, u) / (2 * math.pi) + .15) % 1))


def beira_do_cais(q, x1, x2):
    """A mureta baixa e marrom da beira d'água, com os pezinhos."""
    ret(q, (120, 98, 98), x1, CAIS - 1, x2 - x1, 2)
    for x in range(x1, x2):
        if x % 15 < 3:
            ret(q, (104, 82, 86), x, CAIS - 4, 1, 4)
    ret(q, (146, 112, 106), x1, CAIS - 6, x2 - x1, 2)
    ret(q, (176, 140, 128), x1, CAIS - 6, x2 - x1, 1)


def gente(q, x, pe, semente):
    """Pessoa pequenina e discreta, de cores apagadas."""
    sorteio = random.Random(semente)
    roupa = sorteio.choice([(176, 104, 104), (108, 138, 168), (198, 176, 116), (126, 156, 120), (210, 200, 196)])
    pele = sorteio.choice([(176, 128, 100), (132, 92, 78), (206, 160, 128)])
    ret(q, pele, x, pe - 10, 2, 2)
    ret(q, (70, 56, 66), x, pe - 11, 2, 1)
    ret(q, roupa, x - 1, pe - 8, 4, 4)
    ret(q, (92, 88, 112), x - 1, pe - 4, 1, 4)
    ret(q, (92, 88, 112), x + 1, pe - 4, 1, 4)


def catamara(q, x, y):
    """O catamarã dos passeios: casco branco e azul, toldo e gente no convés."""
    ret(q, (240, 240, 236), x, y, 62, 2)
    ret(q, (196, 200, 208), x, y + 2, 62, 1)
    for i in range(3, 62, 11):
        ret(q, (214, 216, 220), x + i, y + 3, 1, 8)
    for i in range(6, 56, 5):
        ret(q, (166, 124, 104), x + i, y + 6, 2, 2)
        ret(q, [(176, 104, 104), (108, 138, 168), (198, 176, 116)][i % 3], x + i - 1, y + 8, 4, 3)
    ret(q, (234, 236, 236), x - 3, y + 10, 68, 3)
    ret(q, (86, 128, 172), x - 2, y + 13, 66, 2)
    ret(q, (62, 92, 134), x + 1, y + 15, 60, 2)
    ret(q, (222, 232, 240), x - 7, y + 16, 74, 1)


def barquinho(q, x, y, cor):
    """Os barquinhos vermelhos que atravessam o povo para o Parque das Esculturas."""
    ret(q, clarear(cor, .35), x, y, 26, 1)
    ret(q, cor, x + 1, y + 1, 24, 1)
    ret(q, escurecer(cor, .75), x + 3, y + 2, 20, 1)
    ret(q, (232, 224, 210), x + 8, y - 1, 2, 1)
    ret(q, (232, 224, 210), x + 16, y - 1, 2, 1)


def mastro(p, x, topo):
    """Os refletores altos da praça."""
    ret(p.q, (156, 160, 172), x, topo, 2, BASE + 4 - topo)
    ret(p.q, (112, 114, 132), x + 1, topo, 1, BASE + 4 - topo)
    for y in (topo, topo + 6):
        ret(p.q, (104, 104, 120), x - 5, y, 12, 1)
        for dx in (-5, 3):
            ret(p.q, (222, 226, 230), x + dx, y + 1, 4, 3)
            ret(p.luz, (255, 252, 224), x + dx, y + 1, 4, 3)


def trelica(q, x, y, l, a):
    """Treliça de alumínio dos palcos."""
    claro, sombra = (196, 200, 212), (134, 138, 158)
    ret(q, (88, 88, 110), x, y, l, a)
    if l > a:
        for i in range(l):
            q.set_at((x + i, y + 1 + abs(i % (2 * a - 4) - (a - 2)) * (a - 3) // max(1, a - 2)), sombra)
        ret(q, claro, x, y, l, 1)
        ret(q, sombra, x, y + a - 1, l, 1)
    else:
        for j in range(a):
            q.set_at((x + 1 + abs(j % (2 * l - 4) - (l - 2)) * (l - 3) // max(1, l - 2), y + j), sombra)
        ret(q, claro, x, y, 1, a)
        ret(q, sombra, x + l - 1, y, 1, a)


def palco():
    """O palco do carnaval, montado de costas para o mar."""
    l, teto, chao = 164, 84, 160
    p = Pintura(l)
    q = p.q
    ret(q, (70, 62, 94), 14, teto + 8, l - 28, chao - teto - 8)
    # telão com raios nas cores do frevo
    cores = [(184, 98, 102), (210, 174, 108), (106, 152, 120), (100, 134, 178), (160, 108, 154)]
    x1, x2, y1, y2 = 34, l - 34, 106, 152
    cx, cy = l // 2, y2 + 2
    for y in range(y1, y2):
        for x in range(x1, x2):
            a = math.degrees(math.atan2(cy - y, x - cx))
            d = math.hypot(x - cx, cy - y)
            cor = (240, 212, 140) if d < 12 else (212, 142, 86) if d < 15 else cores[int(a // 12) % 5]
            q.set_at((x, y), escurecer(cor, .92) if (x + y) % 4 == 0 else cor)
            p.luz.set_at((x, y), clarear(cor, .22) if (x + y) % 4 else cor)
    pygame.draw.rect(q, (52, 46, 70), (x1 - 2, y1 - 2, x2 - x1 + 4, y2 - y1 + 4), 2)
    # cobertura curva e testeira com o nome da festa
    for x in range(l):
        alto = round(13 * math.sin(math.pi * (x + .5) / l))
        ret(q, (222, 224, 230), x, teto - alto - 2, 1, alto + 3)
        ret(q, (246, 246, 244), x, teto - alto - 2, 1, 2)
        if x % 16 == 0:
            ret(q, (188, 192, 206), x, teto - alto, 1, alto)
    ret(q, (166, 62, 74), 6, teto, l - 12, 13)
    ret(q, (222, 180, 96), 6, teto, l - 12, 1)
    ret(q, (222, 180, 96), 6, teto + 12, l - 12, 1)
    letreiro(q, "CARNAVAL DO RECIFE", 28, teto - 1, (252, 240, 214))
    letreiro(p.luz, "CARNAVAL DO RECIFE", 28, teto - 1, (255, 246, 200))
    for x in range(9, l - 8, 8):                            # lâmpadas da testeira e refletores
        for y in (teto, teto + 12):
            ret(p.luz, (255, 226, 130), x, y, 2, 1)
        ret(q, (60, 56, 78), x, teto + 13, 3, 3)
        ret(p.luz, clarear(cores[x // 8 % 5], .35), x, teto + 15, 3, 2)
    for x in (8, l - 14):                                   # torres e caixas de som penduradas
        trelica(q, x, teto + 13, 6, BASE - teto - 13)
    for x in (18, l - 28):
        for j in range(6):
            ret(q, (72, 70, 90), x, 102 + j * 7, 10, 6)
            ret(q, (104, 102, 122), x, 102 + j * 7, 10, 1)
            ret(q, (54, 50, 70), x + 2, 104 + j * 7, 6, 2)
    # piso do palco, instrumentos e saia com losangos de estandarte
    ret(q, (150, 128, 124), 4, chao, l - 8, 2)
    ret(q, (190, 166, 154), 4, chao, l - 8, 1)
    ret(q, (80, 72, 104), 4, chao + 2, l - 8, BASE - chao - 2)
    for x in range(12, l - 14, 14):
        cor = misturar(cores[x // 14 % 5], (90, 80, 110), .25)
        for j in range(17):
            m = 6 - abs(j - 8) * 6 // 8
            ret(q, cor, x + 6 - m, chao + 5 + j, 2 * m + 1, 1)
        ret(q, clarear(cor, .35), x + 5, chao + 12, 3, 3)
    for x, r in ((74, 5), (86, 6), (97, 4)):                # bateria e tambores de alfaia
        ret(q, (206, 198, 190), x - r, chao - 2 * r, 2 * r, 1)
        ret(q, (176, 92, 84), x - r, chao - 2 * r + 1, 2 * r, 2 * r - 1)
        ret(q, (224, 206, 170), x - r, chao - r, 2 * r, 1)
    for x in (52, 113):
        ret(q, (178, 180, 194), x, chao - 13, 1, 13)
        ret(q, (60, 56, 76), x - 1, chao - 15, 3, 3)
        ret(q, (60, 56, 76), x + 5, chao - 5, 8, 5)
    return p


@lru_cache(maxsize=1)
def paisagem():
    p = Pintura(LARGURA_FUNDO)
    q = p.q
    barra = Pintura(LARGURA_FUNDO)
    # onde não há prédio: barcos na água, a beira do cais e a praça
    catamara(barra.q, 946, 146)
    for x, y, cor in ((824, 166, (188, 72, 74)), (862, 168, (196, 88, 80)), (1040, 168, (188, 72, 74)),
                      (1256, 167, (196, 88, 80))):
        barquinho(barra.q, x, y, cor) if x < 1250 else barquinho(barra.q, x - 6, y, cor)
    p.colar(barra)
    lajes(q, 0, LARGURA_FUNDO, CAIS)
    beira_do_cais(q, 0, LARGURA_FUNDO)
    # rua de asfalto na frente dos prédios, com meio-fio
    ret(q, (142, 136, 148), 20, BASE, 790, 5)
    ret(q, (206, 200, 200), 20, BASE, 790, 1)
    ret(q, (190, 182, 182), 20, BASE + 5, 790, 1)
    ret(q, (116, 110, 126), 20, BASE + 6, 790, 1)
    for x in range(30, 800, 26):
        ret(q, (178, 172, 176), x, BASE + 3, 10, 1)
    rosa_dos_ventos(q, 948, 190, 128, 11)

    p.colar(predio_azul(), 86)
    p.colar(nassau(), 20)
    p.colar(fundo_da_avenida(), 208)
    p.colar(predio_torreao(), 122)
    p.colar(casario(), 414)
    p.colar(sobrado(38, 86, (222, 156, 168), False, 5), 688)
    p.colar(sobrado(36, 96, (232, 206, 156), True, 4), 726)
    p.colar(sobrado(36, 90, (152, 194, 176), False, 7), 762)
    p.colar(sobrado_azul(), 640)
    p.colar(associacao(), 276)
    p.colar(caixa_cultural(), 446)
    p.colar(artesanato(), 684)
    for desenho, x, pe in ((arvore(56, 64, 21), 78, BASE + 2), (arvore(78, 86, 8, -1), 222, BASE + 2),
                           (arvore(52, 60, 33), 404, BASE + 2)):
        p.colar(desenho, x, pe - desenho.q.get_height())
    for x, altura, semente in ((640, 78, 1), (664, 62, 2), (796, 92, 3), (822, 74, 4), (1062, 84, 6),
                               (1236, 76, 7)):
        folha = Pintura(56, altura)
        folha.q.blit(palmeira(56, altura, semente, 3 - semente % 4), (0, 0))
        p.colar(folha, x - 28, BASE + 4 - altura)
    p.colar(palco(), 1078)
    for x, topo in ((436, 58), (842, 62)):
        frente = Pintura(LARGURA_FUNDO)
        mastro(frente, x, topo)
        p.colar(frente)
    for i, x in enumerate((112, 238, 246, 332, 372, 470, 540, 548, 612, 736, 752, 868, 876, 1012, 1092, 1101,
                           1118, 1134, 1142, 1160, 1183, 1192, 1214, 1228)):
        pessoa = Pintura(8, 12)
        gente(pessoa.q, 3, 11, i * 7)
        p.colar(pessoa, x, BASE - 8 + i % 3)
    return p


def fundo():
    return paisagem().q


def luzes_fundo():
    return paisagem().luz


# ---------------------------------------------------------------- o arrecife, do outro lado da água
def coluna_de_cristal(q, luz, cx, pe):
    """Coluna de Cristal, de Brennand: base quadrada de cerâmica, tubo de vidro esverdeado,
    cipós de bronze em volta, serpentes nos dois anéis e a flor fechada no alto."""
    topo = pe - 122
    ret(q, (142, 112, 112), cx - 14, pe - 19, 28, 19)
    ret(q, (166, 134, 128), cx - 14, pe - 19, 28, 1)
    ret(q, (118, 94, 102), cx + 8, pe - 18, 6, 18)
    for y in range(pe - 16, pe, 4):
        ret(q, (126, 100, 104), cx - 14, y, 28, 1)
    ret(q, (224, 226, 224), cx - 5, pe - 11, 7, 11)
    ret(q, (128, 154, 160), cx - 4, pe - 10, 5, 10)
    for y in range(topo + 22, pe - 19):                     # o tubo e os cipós que se enroscam
        for i in range(-5, 6):
            tom = (92, 126, 130) if i < -2 else (110, 146, 146) if i < 2 else (82, 112, 122)
            q.set_at((cx + i, y), tom)
        ret(luz, (126, 178, 170), cx - 4, y, 8, 1)
        for giro, fase in ((.2, 0), (.2, math.pi), (-.13, 1), (-.13, 1 + math.pi)):
            x = round(5 * math.sin(y * giro + fase))
            frente = math.cos(y * giro + fase) > 0
            if frente or abs(x) > 3:
                for f in (0, 1):
                    q.set_at((cx + min(5, x + f), y), (204, 214, 208) if frente else (150, 170, 170))
                    luz.set_at((cx + min(5, x + f), y), (222, 232, 216) if frente else (150, 184, 178))
    for y in (topo + 38, pe - 27):                          # anéis com serpentes
        ret(q, (214, 218, 212), cx - 6, y, 13, 4)
        ret(q, (166, 176, 176), cx - 6, y + 3, 13, 1)
        ret(luz, NADA, cx - 6, y, 13, 4)
        for lado in (-1, 1):
            for i, dy in enumerate((2, 1, 1, 2, 2, 1, 0, 0)):
                q.set_at((cx + lado * (7 + i), y + dy), (96, 104, 108))
                q.set_at((cx + lado * (7 + i), y + dy + 1), (116, 126, 126))
    ret(q, (98, 116, 122), cx - 5, pe - 23, 11, 4)
    for j in range(26):                                     # a flor: escamas em bico, como alcachofra
        t = j / 25
        meia = round(8 * math.sin(math.pi * (.04 + .74 * t)) ** .85)
        for i in range(-meia, meia + 1):
            fiada = j // 4
            dentro = abs((i + fiada % 2 * 3 + 30) % 6 - 3)  # distância do meio da escama
            altura_no_bico = j % 4
            if dentro + altura_no_bico > 4 or dentro == 3:
                cor = (98, 106, 118)
            elif dentro == 0 or altura_no_bico == 0:
                cor = (198, 202, 194) if i < 2 else (156, 162, 162)
            else:
                cor = (158, 164, 162) if i < 1 else (124, 132, 138)
            q.set_at((cx + i, topo + j), cor)
        if j % 4 == 1 and j > 2:                            # as pontinhas que saem para fora
            for lado in (-1, 1):
                q.set_at((cx + lado * (meia + 1), topo + j), (134, 142, 146))
                q.set_at((cx + lado * (meia + 2), topo + j - 1), (134, 142, 146))
    ret(q, (116, 124, 132), cx, topo - 3, 1, 3)


def totem(q, x, pe, alto, semente):
    """As esculturas de cerâmica: torres de anéis marrons com um bicho branco no topo."""
    for y in range(pe - alto, pe):
        k = (y + semente) % 6
        meia = 3 if k == 0 else 2
        cor = (186, 142, 118) if k < 2 else (158, 116, 106)
        ret(q, cor, x - meia, y, 2 * meia, 1)
        ret(q, escurecer(cor, .8), x + meia - 1, y, 1, 1)
    ret(q, (220, 214, 204), x - 1, pe - alto - 4, 3, 4)
    ret(q, (220, 214, 204), x + (1 if semente % 2 else -2), pe - alto - 5, 2, 2)


def figura(q, x, pe, alto, semente):
    """Esculturas pequenas do parque: ovos, aves e figuras."""
    cor = [(156, 122, 114), (174, 136, 116), (138, 118, 122)][semente % 3]
    if semente % 3 == 0:
        pygame.draw.ellipse(q, cor, (x - 3, pe - alto, 7, alto - 2))
        ret(q, clarear(cor, .3), x - 1, pe - alto + 2, 1, 3)
        ret(q, escurecer(cor, .8), x - 3, pe - 2, 7, 2)
    else:
        for y in range(pe - alto, pe):
            dx = round(math.sin(y * .5 + semente))
            ret(q, cor, x - 1 + dx, y, 4, 1)
            ret(q, escurecer(cor, .8), x + 2 + dx, y, 1, 1)


@lru_cache(maxsize=1)
def horizonte():
    altura = 180
    q, luz = tela(LARGURA_LONGE, altura), tela(LARGURA_LONGE, altura)
    sorteio = random.Random(1537)
    agua = 178                                              # esta linha cai no y=172 da tela
    # prédios altos do Pina e de Boa Viagem, lá para o sul
    for passada, (cor, menor, maior) in enumerate((((190, 202, 222), 26, 58), ((166, 182, 208), 14, 40))):
        x = 706 + passada * 7
        while x < 930:
            l = sorteio.randint(6, 12)
            forca = math.sin(math.pi * (x - 690) / 260)
            alto = round(menor + (maior - menor) * forca * sorteio.uniform(.4, 1))
            y = agua - 14 - alto
            ret(q, cor, x, y, l, alto)
            ret(q, clarear(cor, .35), x, y, 1, alto)
            ret(q, escurecer(cor, .92), x + l - 2, y, 2, alto)
            if l > 8:
                ret(q, cor, x + 3, y - 3, 3, 3)
            for j in range(y + 3, y + alto - 2, 4):
                ret(q, escurecer(cor, .88), x + 2, j, l - 4, 1)
                if sorteio.random() < .4:
                    ret(luz, (240, 206, 146), x + 2 + sorteio.randrange(max(1, l - 5)), j, 2, 1)
            x += l + sorteio.randint(-1, 5)
    # o mar aberto atrás das pedras
    for x in range(LARGURA_LONGE):
        for j in range(12):
            cor = [(120, 176, 200), (104, 164, 194), (96, 156, 190)][min(2, j // 3)]
            if (x + j * 13) % 29 < 6 and j % 3 == 1:
                cor = (150, 200, 212)
            q.set_at((x, agua - 18 + j), cor)
    # navio cargueiro e a entrada do porto, ao norte
    ret(q, (150, 128, 144), 92, agua - 27, 84, 9)
    ret(q, (176, 154, 164), 92, agua - 27, 84, 1)
    for i in range(9):
        cor = [(190, 142, 136), (150, 172, 192), (202, 186, 152), (158, 182, 164)][(i * 3) % 4]
        ret(q, cor, 98 + i * 6, agua - 33 - (i % 3) * 3, 5, 6 + (i % 3) * 3)
    ret(q, (222, 224, 230), 156, agua - 45, 14, 18)
    for y in (agua - 41, agua - 36):
        ret(q, (142, 158, 184), 158, y, 10, 2)
        ret(luz, ACESA, 158, y, 10, 2)
    ret(q, (166, 134, 140), 162, agua - 50, 4, 5)
    # pedras do quebra-mar, em toda a volta (a emenda casa porque a conta fecha em 960)
    for x in range(LARGURA_LONGE):
        a = 2 * math.pi * x / LARGURA_LONGE
        alto = round(3 + 1.6 * abs(math.sin(a * 31)) + 1.3 * abs(math.sin(a * 53 + 1)))
        y = agua - 8 - alto
        ret(q, (126, 122, 138), x, y, 1, alto)
        q.set_at((x, y), (170, 164, 170) if math.sin(a * 53 + 1) > -.3 else (146, 140, 152))
    ret(q, (190, 172, 160), 0, agua - 8, LARGURA_LONGE, 2)  # o caminho e a muralha
    ret(q, (138, 120, 124), 0, agua - 6, LARGURA_LONGE, 8)
    for y in (agua - 4, agua - 1):
        ret(q, (120, 104, 114), 0, y, LARGURA_LONGE, 1)
    for x in range(0, LARGURA_LONGE, 8):
        ret(q, (120, 104, 114), x, agua - 6, 1, 2)
        ret(q, (120, 104, 114), x + 4, agua - 3, 1, 2)
    chao = agua - 7
    # farol histórico: metade de baixo vermelha, metade de cima branca
    ret(q, (178, 170, 172), 336, chao - 8, 18, 8)
    for y in range(chao - 48, chao - 8):
        t = (y - chao + 48) / 40
        meia = round(4 + 2.4 * t)
        cor = (232, 232, 232) if t < .5 else (194, 116, 116)
        ret(q, cor, 345 - meia, y, 2 * meia, 1)
        ret(q, escurecer(cor, .84), 345 + meia - 3, y, 3, 1)
    for x in (339, 343, 347, 350):
        ret(q, (232, 232, 232), x, chao - 52, 2, 3)
    ret(q, (232, 232, 232), 339, chao - 50, 13, 2)
    ret(q, (128, 138, 156), 342, chao - 57, 6, 6)
    ret(luz, (255, 240, 180), 342, chao - 57, 6, 5)
    ret(q, (178, 104, 108), 341, chao - 59, 8, 2)
    # as três colunas soltas, de cimento e cobre
    for x in (404, 436, 468):
        ret(q, (150, 166, 164), x, chao - 37, 5, 37)
        ret(q, (186, 198, 192), x, chao - 37, 1, 37)
        ret(q, (120, 134, 142), x + 4, chao - 37, 1, 37)
        ret(q, (174, 186, 182), x, chao - 38, 5, 1)
    for i, x in enumerate((376, 388, 422, 455, 488, 503, 516, 568, 582, 595, 610, 722, 744, 769)):
        figura(q, x, chao, 9 + (i * 5) % 8, i)
    coluna_de_cristal(q, luz, 542, chao)
    # o templo comprido e branco, com as torres de cerâmica em cima
    ret(q, (184, 158, 142), 624, chao - 9, 84, 9)
    for x in range(630, 706, 17):
        ret(q, (150, 128, 126), x, chao - 7, 9, 7)
    ret(q, (232, 230, 224), 620, chao - 12, 92, 4)
    ret(q, (196, 194, 198), 620, chao - 9, 92, 1)
    for i, x in enumerate((630, 646, 662, 678, 694, 706)):
        totem(q, x, chao - 12, 17 if i < 5 else 11, i)
        ret(luz, (246, 196, 124), x - 2, chao - 15, 4, 3)
    ret(luz, (246, 210, 150), 540, chao - 10, 5, 9)
    for x in (560, 588, 604, 716, 730):                     # visitantes miudinhos
        ret(q, (120, 108, 128), x, chao - 5, 1, 5)
    return q, luz


def longe():
    return horizonte()[0]


def luzes_longe():
    return horizonte()[1]


# ---------------------------------------------------------------- chão
def piso():
    """A borda da rosa dos ventos: laje, anel branco, cacos coloridos e anel azul; embaixo, a pedra do cais."""
    blocos, l = 8, 128
    q = tela(l, 46)
    sorteio = random.Random(500)
    ret(q, (250, 236, 224), 0, 0, l, 1)
    for x in range(0, l, 16):
        ret(q, variar(LAJE_CLARA, sorteio, 5), x, 1, 16, 2)
        ret(q, LAJE_JUNTA, x + 15, 1, 1, 2)
    ret(q, ROSA_BRANCO, 0, 3, l, 1)
    cacos = [ROSA_VERDE, ROSA_OURO, ROSA_VINHO, ROSA_AZUL]
    for y in range(4, 11):                                  # pontas que sobem e descem, sem parar
        for x in range(l):
            passo = x % 32
            k = (y - 4) / 6
            if abs(passo - 8) <= 8 * k:
                cor = ROSA_VERDE
            elif abs(passo - 24) <= 8 * k:
                cor = ROSA_VINHO if passo < 24 else ROSA_OURO
            else:
                cor = cacos[1] if passo < 8 else ROSA_AZUL if passo < 24 else ROSA_SALMAO
            q.set_at((x, y), escurecer(cor, .96) if y == 10 else cor)
    ret(q, ROSA_BRANCO, 0, 11, l, 1)
    ret(q, ROSA_AZUL, 0, 12, l, 2)
    ret(q, (74, 60, 78), 0, 14, l, 1)
    # pedras grandes do cais, com limo perto da água
    ret(q, (92, 78, 90), 0, 15, l, 31)
    for fiada, y in enumerate((15, 23, 31, 39)):
        x = -(fiada % 2) * 10
        while x < l:
            largura = 20 if (l - x) != 28 else 28
            cor = variar(misturar((148, 124, 118), (104, 108, 102), fiada / 3.6), sorteio, 6)
            for i in range(x, x + largura - 1):
                ret(q, cor, i % l, y, 1, 7)
                ret(q, clarear(cor, .16), i % l, y, 1, 1)
                ret(q, escurecer(cor, .82), i % l, y + 6, 1, 1)
            for _ in range(3):
                ret(q, escurecer(cor, .88), (x + sorteio.randrange(2, 16)) % l, y + sorteio.randrange(2, 5), 2, 1)
            x += largura
    prontos = [q.subsurface((i * 16, 0, 16, 46)).copy() for i in range(blocos)]
    return prontos + [ponta_quebrada(prontos[0])]


# ---------------------------------------------------------------- enfeites
def estatua():
    """O Barão do Rio Branco, de bronze, no pedestal de pedra lavrada."""
    q = tela(46, 90)
    pedra, bronze = (222, 206, 182), (86, 112, 104)
    for y, l, a in ((82, 42, 7), (76, 34, 6), (71, 28, 5)):
        x = 23 - l // 2
        ret(q, pedra, x, y, l, a)
        ret(q, clarear(pedra, .5), x, y, l, 1)
        ret(q, escurecer(pedra, .8), x + l - 4, y + 1, 4, a - 1)
        ret(q, escurecer(pedra, .72), x, y + a - 1, l, 1)
    for y in range(42, 71):                                 # corpo do pedestal, mais fino no alto
        meia = 8 + round(4 * ((y - 42) / 29) ** 1.4)
        ret(q, pedra, 23 - meia, y, 2 * meia, 1)
        ret(q, clarear(pedra, .4), 23 - meia, y, 2, 1)
        ret(q, escurecer(pedra, .8), 23 + meia - 4, y, 4, 1)
    ret(q, clarear(pedra, .4), 13, 39, 20, 2)
    ret(q, escurecer(pedra, .78), 13, 41, 20, 1)
    ret(q, bronze, 20, 47, 6, 7)                            # brasão e ramo de bronze
    ret(q, clarear(bronze, .4), 21, 48, 2, 3)
    for y in range(57, 68, 2):
        ret(q, bronze, 21 + y % 4 // 2, y, 3, 1)
    # a figura em pé, de sobrecasaca
    escuro, claro = escurecer(bronze, .72), clarear(bronze, .32)
    ret(q, escuro, 16, 37, 14, 2)
    for x in (19, 24):
        ret(q, bronze, x, 29, 4, 8)
        ret(q, claro, x, 29, 1, 8)
    for y in range(12, 31):
        meia = 5 + (y > 14) + (y > 25)
        ret(q, bronze, 23 - meia, y, 2 * meia, 1)
        ret(q, claro, 23 - meia, y, 2, 1)
        ret(q, escuro, 23 + meia - 3, y, 3, 1)
    ret(q, escuro, 23, 18, 1, 13)                           # abertura do casaco e lapelas
    for j in range(6):
        ret(q, claro, 20 + j // 2, 12 + j, 2, 1)
        ret(q, escuro, 25 - j // 2, 12 + j, 1, 1)
    ret(q, clarear(bronze, .55), 22, 12, 2, 3)
    for x, cor in ((15, bronze), (28, escuro)):             # braços caídos, com as mãos
        ret(q, cor, x, 14, 3, 12)
        ret(q, claro if x < 20 else bronze, x, 26, 2, 2)
    ret(q, claro, 15, 14, 1, 12)
    ret(q, escuro, 18, 15, 1, 11)
    ret(q, bronze, 20, 3, 7, 8)                             # cabeça calva, sobrancelha e bigode
    ret(q, bronze, 21, 2, 5, 1)
    ret(q, claro, 21, 3, 3, 3)
    ret(q, clarear(bronze, .55), 21, 3, 2, 1)
    ret(q, escuro, 26, 4, 1, 6)
    ret(q, escuro, 21, 6, 2, 1)
    ret(q, escuro, 24, 6, 2, 1)
    ret(q, escuro, 21, 9, 5, 1)
    ret(q, bronze, 22, 11, 3, 1)
    return contornar(q)


LETRAS = {"R": ("######.", "#######", "##..###", "##...##", "##..###", "######.", "#####..", "##.###.", "##..###"),
          "E": ("#######", "#######", "##.....", "##.....", "######.", "##.....", "##.....", "#######", "#######"),
          "C": (".######", "#######", "###....", "##.....", "##.....", "##.....", "###....", "#######", ".######"),
          "I": ("####",) * 9,
          "F": ("#######", "#######", "##.....", "##.....", "######.", "##.....", "##.....", "##.....", "##.....")}


def letreiro_recife():
    """O letreiro turístico da praça: a bola de facetas coloridas e RECIFE, metade azul e metade branco."""
    q = tela(84, 32)
    ret(q, (62, 104, 172), 1, 26, 82, 5)
    ret(q, (108, 152, 212), 1, 26, 82, 1)
    ret(q, (44, 76, 134), 1, 29, 82, 2)
    cx, cy, r = 13, 14, 12
    facetas = [(226, 72, 66), (250, 176, 60), (92, 180, 96), (66, 148, 210), (240, 208, 74), (212, 92, 60),
               (70, 162, 150), (182, 56, 80), (246, 150, 56), (112, 186, 90)]
    pontas = [(cx + r * math.cos(math.radians(36 * i - 90)), cy + r * math.sin(math.radians(36 * i - 90)))
              for i in range(10)]
    meio = [(cx + r * .52 * math.cos(math.radians(72 * i - 72)), cy + r * .52 * math.sin(math.radians(72 * i - 72)))
            for i in range(5)]
    for i in range(10):
        pygame.draw.polygon(q, facetas[i], [pontas[i], pontas[(i + 1) % 10], meio[i // 2]])
    for i in range(5):
        pygame.draw.polygon(q, facetas[(i * 3 + 2) % 10], [meio[i], meio[(i + 1) % 5], pontas[(i * 2 + 2) % 10]])
        pygame.draw.polygon(q, clarear(facetas[(i * 3 + 1) % 10], .15), [(cx, cy), meio[i], meio[(i + 1) % 5]])
    x = 28
    for n, letra in enumerate("RECIFE"):
        cor = (58, 124, 214) if n < 3 else (244, 246, 248)
        for j in range(18):
            linha = LETRAS[letra][j // 2]
            for i, ponto in enumerate(linha):
                if ponto == "#":
                    q.set_at((x + i, 8 + j), clarear(cor, .35) if j < 2 else cor)
            ret(q, escurecer(cor, .68), x + len(linha.rstrip(".")), 7 + j, 1, 1)    # a grossura da letra
        x += len(LETRAS[letra][0]) + 3
    return contornar(q)


def palmeira_da_praca():
    q = tela(64, 90)
    q.blit(palmeira(64, 84, 11, 3, 9), (0, 0))
    ret(q, (188, 166, 156), 12, 83, 40, 6)                  # o banco comprido de concreto em volta
    ret(q, (222, 202, 190), 12, 83, 40, 2)
    ret(q, (140, 118, 120), 12, 88, 40, 1)
    for x in range(20, 52, 8):
        ret(q, (164, 142, 138), x, 85, 1, 4)
    copa(q, 25, 81, 7, 2, 5)
    copa(q, 41, 81, 6, 2, 6)
    return contornar(q)


def enfeites():
    return [estatua(), letreiro_recife(), palmeira_da_praca()]


def poste():
    """Poste de ferro com dois globos brancos, como os da calçada da Caixa Cultural."""
    q = tela(28, 112)
    ferro = (72, 84, 92)
    ret(q, ferro, 12, 12, 3, 100)
    ret(q, clarear(ferro, .3), 12, 12, 1, 100)
    ret(q, escurecer(ferro, .7), 14, 12, 1, 100)
    for y, l in ((40, 5), (84, 5), (98, 7), (104, 9), (109, 11)):
        ret(q, ferro, 13 - l // 2, y, l, 3)
        ret(q, clarear(ferro, .35), 13 - l // 2, y, l, 1)
    ret(q, ferro, 4, 16, 19, 2)                             # braço em lira
    ret(q, clarear(ferro, .3), 4, 16, 19, 1)
    for x, lado in ((4, 1), (22, -1)):
        ret(q, ferro, x - 1, 13, 3, 4)
        pygame.draw.line(q, ferro, (x + lado * 3, 18), (13 - lado, 25))
        pygame.draw.circle(q, (250, 244, 222), (x, 9), 4)
        pygame.draw.circle(q, (222, 212, 196), (x + 1, 11), 2)
        ret(q, (255, 255, 255), x - 2, 6, 2, 2)
        ret(q, ferro, x - 1, 4, 3, 1)
    ret(q, ferro, 12, 8, 3, 5)
    ret(q, clarear(ferro, .4), 13, 5, 1, 3)
    return contornar(q)
