"""Arena Pernambuco, em São Lourenço da Mata, e a chegada até ela.

Da esquerda para a direita: mata e casas no morro, terminal e estação Cosme e Damião, ramal de acesso, marco
de concreto da entrada, o estádio (rampas, frente com o portal, rampas da esquina e lateral comprida),
estacionamento, placas solares e o barranco de pedra.

O fundo e as luzes são desenhados juntos, na mesma Cena: o que passa na frente apaga a luz de trás.
"""
import math
import random

import pygame

from .comum import (ALTURA_FUNDO, CONTORNO, LARGURA_FUNDO, LARGURA_LONGE, clarear, contornar, escurecer,
                    letreiro, misturar, ponta_quebrada, ret, tela)

CHAO = 187                                  # onde a esplanada começa, no fundo
CONCRETO = (184, 184, 188)
VAO = (70, 72, 92)
LUZ_FRIA, LUZ_QUENTE = (222, 238, 240), (255, 214, 140)
FOLHAS = [(40, 82, 66), (54, 106, 72), (76, 134, 78), (108, 162, 86)]
FOLHAS_LONGE = [(70, 106, 98), (84, 126, 104), (104, 146, 108), (130, 166, 118)]
GRAMA = [(84, 128, 70), (108, 152, 76), (134, 172, 88)]


class Cena:
    """Desenha o dia e, junto, o que acende à noite. Dá a volta na emenda."""

    def __init__(self, largura, altura):
        self.dia, self.luz, self.largura = tela(largura, altura), tela(largura, altura), largura

    def _nos_dois(self, cor, luz, desenhar):
        for volta in (0, -self.largura, self.largura):
            if cor is not None:
                desenhar(self.dia, cor, volta)
            desenhar(self.luz, luz or (0, 0, 0, 0), volta)

    def ret(self, cor, x, y, l, a, luz=None):
        self._nos_dois(cor, luz, lambda q, c, v: pygame.draw.rect(q, c, (x + v, y, l, a)))

    def poligono(self, cor, pontos, luz=None):
        self._nos_dois(cor, luz, lambda q, c, v: pygame.draw.polygon(q, c, [(x + v, y) for x, y in pontos]))

    def linha(self, cor, a, b, luz=None):
        self._nos_dois(cor, luz, lambda q, c, v: pygame.draw.line(q, c, (a[0] + v, a[1]), (b[0] + v, b[1])))

    def ponto(self, cor, x, y, luz=None):
        x = int(x) % self.largura
        if 0 <= y < self.dia.get_height():
            self.dia.set_at((x, int(y)), cor)
            self.luz.set_at((x, int(y)), luz or (0, 0, 0, 0))

    def acender(self, luz, x, y, l=1, a=1):
        self._nos_dois(None, luz, lambda q, c, v: pygame.draw.rect(q, c, (x + v, y, l, a)))

    def escrever(self, texto, x, y, cor, luz=None, em_pe=False):
        for q, c in ((self.dia, cor), (self.luz, luz)):
            if c:
                papel = tela(len(texto) * 8, 12)
                letreiro(papel, texto, 0, 0, c)
                q.blit(pygame.transform.rotate(papel, 90) if em_pe else papel, (x, y))


# ---------------------------------------------------------------- plantas e gente
def copa(c, cx, cy, r, tons, s, achatar=.8):
    """Copa de árvore feita de cachos de folhas, mais claros no alto à esquerda."""
    cachos = [(0, 0, r * .72)]
    for i in range(int(6 + r)):
        a = s.random() * math.tau
        d = r * (.45 + .4 * s.random())
        cachos.append((math.cos(a) * d, math.sin(a) * d * achatar, r * (.24 + .16 * s.random())))
    cachos.sort(key=lambda k: -(k[1] + k[0] * .4))
    for i, (dx, dy, raio) in enumerate(cachos):
        nivel = min(2, max(0, int(1.5 - (dy + dx * .5) / r * 1.7)))
        for y in range(int(-raio) - 1, int(raio) + 2):
            for x in range(int(-raio) - 1, int(raio) + 2):
                if x * x + y * y * 1.3 > raio * raio:
                    continue
                claro = (x + y * 1.4) < -raio * .55 and (x + y) % 2 == 0
                escuro = (x + y * 1.4) > raio * .7
                tom = min(3, max(0, nivel + claro - escuro))
                c.ponto(tons[tom], cx + dx + x, cy + dy + y)


def arvore(c, x, base, r, s, tons=FOLHAS):
    c.ret((104, 84, 76), x - 2, base - r, 3, r)
    c.ret((78, 62, 64), x, base - r, 1, r)
    copa(c, x, base - r * 1.7, r, tons, s)


def mata(c, x0, x1, linha, raio, tons, s, base=CHAO):
    """Faixa de árvores; linha(x) é a altura do alto das copas."""
    x = x0
    while x < x1:
        r = raio + s.randint(-1, 2)
        topo = linha(x)
        c.ret(tons[0], x - 1, topo + r, r + 4, max(1, base - topo - r))
        copa(c, x + r // 2, topo + r, r, tons, s)
        for k in range(topo + 3 * r, base, r + 3):
            copa(c, x + s.randint(0, 6), k, r - 1, [tons[0], tons[0], tons[1], tons[2]], s)
        x += r + s.randint(0, 3)


def palmeira(c, x, base, altura, s, tons=FOLHAS):
    for i in range(altura):
        c.ponto((150, 138, 126), x + (i * i) // (altura * 12), base - i)
        c.ponto((108, 98, 100), x + 1 + (i * i) // (altura * 12), base - i)
    x, y = x + altura // 12, base - altura
    tam = max(7, altura // 3)
    for i, a in enumerate((-170, -10, -145, -35, -118, -62, -90)):
        a = math.radians(a)
        for p in range(tam):
            px = x + math.cos(a) * p
            py = y + math.sin(a) * p * .8 + (p * p) / (tam * 1.5)
            c.ponto(tons[2 if i % 2 else 3], px, py)
            if p > 2:
                for k in range(1, 4 if p < tam - 2 else 2):
                    c.ponto(tons[1 if k < 3 else 0], px + (k > 2), py + k)


def pessoa(c, x, base, s):
    """Gente miúda, de cores apagadas, para não confundir com o que está na rua."""
    pele = s.choice([(150, 112, 94), (118, 86, 78), (176, 134, 110)])
    roupa = s.choice([(152, 88, 96), (170, 154, 110), (92, 118, 156), (108, 140, 118), (170, 170, 182)])
    alto = s.randint(0, 1)
    c.ret((72, 70, 92), x, base - 3, 3, 3)
    c.ret(roupa, x, base - 7 - alto, 3, 4 + alto)
    c.ret(pele, x + 1, base - 9 - alto, 1, 2)
    c.ponto((66, 52, 60), x + 1, base - 10 - alto)


def carro(c, x, base, cor, lado=1):
    clara, escura = clarear(cor, .25), escurecer(cor, .7)
    c.ret(cor, x, base - 7, 24, 5)
    c.ret(clara, x, base - 7, 24, 1)
    c.ret(escura, x, base - 3, 24, 1)
    c.poligono(cor, [(x + 4, base - 7), (x + 7, base - 11), (x + 16, base - 11), (x + 20, base - 7)])
    c.ret((96, 116, 144), x + 7, base - 10, 4, 3)
    c.ret((82, 98, 128), x + 12, base - 10, 5, 3)
    for r in (x + 4, x + 17):
        c.ret((50, 48, 64), r, base - 4, 4, 4)
        c.ret((130, 134, 148), r + 1, base - 3, 2, 2)
    c.ret((236, 230, 200), x + (22 if lado > 0 else 0), base - 6, 2, 1)
    c.ret((170, 70, 76), x + (0 if lado > 0 else 22), base - 6, 2, 1)


def casa(c, x, y, l, a, parede, s):
    """Casinha de telha no meio do morro."""
    telha = s.choice([(182, 118, 100), (168, 106, 96), (192, 132, 108)])
    c.ret(parede, x, y, l, a)
    c.ret(escurecer(parede, .86), x + l - 2, y, 2, a)
    c.poligono(telha, [(x - 1, y), (x + 2, y - 3), (x + l - 2, y - 3), (x + l, y)])
    c.ret(escurecer(telha, .8), x - 1, y, l + 2, 1)
    for k in range(x + 2, x + l - 2, 5):
        c.ret((112, 112, 136), k, y + 3, 2, 2, LUZ_QUENTE if s.random() < .5 else None)


def refletor(c, x, base, altura):
    """Poste alto da esplanada, com quatro refletores no topo."""
    c.ret((150, 156, 172), x, base - altura, 1, altura)
    c.ret((110, 114, 136), x + 1, base - altura, 1, altura)
    c.ret((92, 96, 118), x - 5, base - altura + 1, 12, 1)
    for k in (-6, -2, 2, 6):
        c.ret((86, 90, 112), x + k - 1, base - altura - 3, 3, 3, (240, 246, 236))
        c.acender((196, 214, 226), x + k - 1, base - altura - 1, 3, 1)


# ---------------------------------------------------------------- terminal e estação Cosme e Damião
def estacao(c, s):
    """Telhado de metal pendurado por cabos amarelos em torres azuis, totem azul e a estação do metrô."""
    chao = CHAO - 3
    # estação: laje alta com a cobertura inclinada, subindo para a direita
    for y, x0, x1 in ((151, 206, 332), (133, 236, 332)):
        c.ret(VAO, x0, y + 6, x1 - x0, 14)
        c.ret((150, 154, 170), x0, y + 13, x1 - x0, 1)
        for x in range(x0 + 5, x1 - 3, 18):
            c.ret((160, 160, 168), x, y + 6, 4, chao - y - 6)
            c.ret((126, 128, 142), x + 3, y + 6, 1, chao - y - 6)
        for x in range(x0 + 11, x1 - 8, 18):
            c.acender(LUZ_FRIA, x, y + 7, 8, 1)
            c.acender((104, 120, 156), x - 1, y + 8, 10, 5)
        for x in range(x0, x1):
            c.ret(CONCRETO if x % 21 else (164, 164, 172), x, y, 1, 6)
        c.ret((214, 214, 214), x0, y, x1 - x0, 1)
        c.ret((132, 134, 148), x0, y + 5, x1 - x0, 1)
    for x in range(226, 340):
        y = 125 - (x - 226) * 15 // 114
        c.ret((206, 212, 222), x, y, 1, 2)
        c.ret((164, 172, 190) if x % 6 else (142, 150, 172), x, y + 2, 1, 3)
        c.ret((108, 112, 134), x, y + 5, 1, 1)
        if x > 236 and x % 24 == 0:
            c.ret((132, 138, 156), x, y + 6, 2, 133 - y - 6)
    # trem do metrô: prata, com faixa verde e janelas azuladas
    c.ret((116, 104, 108), 196, chao - 2, 146, 3)
    c.ret((158, 154, 160), 196, chao - 3, 146, 1)
    for i, x in enumerate((216, 256, 296)):
        c.ret((198, 204, 214), x, chao - 22, 38, 17)
        c.ret((226, 230, 234), x, chao - 22, 38, 2)
        c.ret((150, 158, 178), x, chao - 23, 38, 1)
        c.ret((66, 78, 122), x, chao - 18, 38, 7, (92, 112, 160))
        c.ret((112, 168, 96), x, chao - 10, 38, 2)
        c.ret((112, 118, 138), x + 2, chao - 5, 34, 2)
        for k in (4, 14, 28):
            c.ret((126, 154, 186), x + k, chao - 17, 6, 5, (236, 236, 206))
        for k in (11, 22):
            c.ret((176, 184, 198), x + k, chao - 19, 2, 14)
        if i:
            c.ret((78, 82, 104), x - 2, chao - 20, 2, 14)
    c.poligono((58, 72, 122), [(216, chao - 22), (216, chao - 5), (210, chao - 5), (208, chao - 11), (211, chao - 22)])
    c.ret((132, 160, 188), 210, chao - 19, 4, 7, (170, 190, 206))
    c.ret((112, 168, 96), 208, chao - 10, 8, 2)
    c.ret((244, 238, 206), 209, chao - 7, 2, 2, (255, 246, 206))
    # torres azuis, de anel branco no alto
    for x, topo, l in ((74, 106, 9), (132, 88, 14)):
        for k in range(l):
            t = k / (l - 1)
            c.ret(misturar((92, 104, 168), (44, 50, 104), abs(t - .3) * 1.4), x + k, topo, 1, 162 - topo)
        c.ret((204, 210, 222), x - 1, topo + 5, l + 2, 3, (170, 186, 216))
        c.ret((150, 158, 182), x - 1, topo + 8, l + 2, 1)
        c.ret((112, 122, 176), x, topo - 1, l, 1)
        meio = x + l // 2
        for k in (-52, -34, -18, 18, 34, 52):
            if 24 < meio + k < 206:
                c.linha((200, 166, 84), (meio, topo + 10), (meio + k, 153))
    # telhado curvo do terminal
    for x in range(22, 212):
        u = (x - 117) / 95
        y = 150 + round(7 * u * u)
        c.ret(VAO, x, y + 8, 1, chao - y - 8)
        c.ret((216, 220, 226), x, y, 1, 1)
        c.ret((178, 184, 196) if x % 5 else (152, 158, 176), x, y + 1, 1, 6)
        c.ret((122, 126, 146), x, y + 7, 1, 1)
        c.ret((112, 114, 134), x, chao - 6, 1, 1)
        if x % 24 in range(3, 15):
            c.acender(LUZ_FRIA, x, y + 9)
        c.acender((92, 106, 146), x, y + 10, 1, 7)
    for x in range(30, 210, 22):
        c.ret((176, 180, 190), x, 158, 3, chao - 158)
        c.ret((132, 136, 152), x + 2, 158, 1, chao - 158)
    # ônibus esperando
    for x, cor in ((52, (92, 128, 170)), (150, (176, 112, 104))):
        c.ret((206, 210, 216), x, chao - 19, 42, 16)
        c.ret(cor, x, chao - 8, 42, 5)
        c.ret((88, 104, 136), x + 1, chao - 17, 40, 7, (112, 126, 156))
        for k in range(3, 40, 8):
            c.ret((132, 152, 178), x + k, chao - 16, 6, 5, (220, 222, 200))
        for k in (6, 31):
            c.ret((50, 48, 64), x + k, chao - 5, 6, 5)
            c.ret((134, 138, 150), x + k + 2, chao - 3, 2, 2)
    for x in (34, 40, 104, 112, 126, 200):
        pessoa(c, x, chao, s)
    # cerca, canteiro e totem
    for x in range(20, 344, 3):
        c.ret((146, 152, 166), x, chao - 4, 1, 6)
    c.ret((166, 172, 184), 20, chao - 4, 324, 1)
    grama(c, 0, 352, CHAO - 1, s)
    x, topo = 6, 72
    c.ret((58, 118, 178), x, topo + 20, 13, CHAO + 4 - topo - 20, (54, 124, 196))
    c.ret((88, 148, 200), x, topo + 20, 2, CHAO + 4 - topo - 20)
    c.ret((40, 86, 142), x + 12, topo + 20, 2, CHAO + 4 - topo - 20)
    c.ret((226, 230, 234), x - 2, topo, 17, 19, (226, 236, 240))
    c.ret((186, 192, 206), x + 13, topo, 2, 19)
    c.ret((40, 86, 142), x - 1, topo + 19, 15, 1)
    for cor, dx, dy in (((226, 126, 60), -1, -1), ((72, 150, 196), 1, -1), ((112, 168, 80), -1, 1), ((206, 78, 96), 1, 1)):
        for k in range(1, 5):
            c.ret(cor, x + 6 + dx * k, topo + 9 + dy * k, 2 if k < 4 else 1, 1, cor)
    c.escrever("COSME E DAMIÃO", x + 2, topo - 4, (234, 240, 244), (244, 250, 252), em_pe=True)


def grama(c, x0, x1, y, s):
    for x in range(x0, x1):
        c.ret(GRAMA[1], x, y, 1, ALTURA_FUNDO - y)
        c.ret(GRAMA[2], x, y, 1, 1)
        if s.random() < .3:
            c.ponto(GRAMA[2], x, y + s.randint(2, 9))
        if s.random() < .3:
            c.ponto(GRAMA[0], x, y + s.randint(3, 11))


# ---------------------------------------------------------------- o estádio
CX, MEIA = 782, 352                         # centro e metade da largura da casca
COLUNAS, FILAS = 62, 9
GIRO = 1.32                                 # quanto a casca vira nas pontas


def topo_casca(u):
    return 54 + 20 * abs(u) ** 2.3


def base_casca(u):
    return 107 + 5 * u * u


def x_da_coluna(coluna, v):
    """v: 0 no alto e 1 embaixo. A casca se inclina para dentro."""
    s = coluna / COLUNAS * 2 - 1
    return CX + MEIA * math.sin(s * GIRO) / math.sin(GIRO) * (.94 + .06 * v)


def na_casca(x, y):
    """Diz em que coluna e em que altura da casca cai um ponto da tela."""
    v = 1
    for _ in range(4):
        u = (x - CX) / (MEIA * (.94 + .06 * v))
        if abs(u) >= 1:
            return None
        v = (y - topo_casca(u)) / (base_casca(u) - topo_casca(u))
    if not 0 <= v < 1:
        return None
    return (math.asin(u * math.sin(GIRO)) / GIRO + 1) / 2 * COLUNAS, v, u


def escamas():
    """Quais gomos de cada tira têm a almofada opaca, formando a trama de cesto da fachada."""
    s = random.Random(2013)
    trama = {}
    for coluna in range(COLUNAS):
        y = (coluna * 2 + s.randint(0, 1)) % 4 - 2
        while y < FILAS - 1:
            tamanho = s.choice((2, 3, 3, 4))
            for k in range(max(0, y), min(FILAS - 1, y + tamanho)):
                trama[coluna, k] = True
            y += tamanho + s.choice((1, 1, 2))
    return trama


def letras_projetadas():
    """PERNAMBUCO projetado na frente do estádio: pontos (dx, dy) da palavra, três vezes maior."""
    papel = tela(90, 14)
    letreiro(papel, "PERNAMBUCO", 0, 0, (255, 255, 255))
    area = papel.get_bounding_rect()
    return {(x - area.x, y - area.y) for x in range(area.x, area.right) for y in range(area.y, area.bottom)
            if papel.get_at((x, y))[3] > 100}, area.w * 3, area.h * 3


FLORES = [(722, 84, 17, (96, 200, 110)), (762, 72, 13, (244, 210, 90)), (800, 86, 17, (76, 146, 232)),
          (842, 74, 13, (238, 112, 160)), (878, 88, 16, (246, 168, 84)), (446, 98, 11, (244, 210, 90))]


def projecao(x, y):
    """Cor das flores de luz projetadas na casca, como as de 2025."""
    achada = None
    for cx, cy, raio, cor in FLORES:
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy)
        angulo = math.atan2(dy, dx)
        petala = abs(math.cos(angulo * 4))
        if d <= 2:
            return clarear(cor, .5), 1
        if 3 < d < raio * (.5 + .5 * petala) and petala > .35:
            return (clarear(cor, .3) if d < raio * .55 else cor), 1
        if d < raio * 1.35:                 # a cor que se espalha em volta
            achada = achada or (cor, .5 if d < raio * 1.1 else .28)
    return achada


def casca(c):
    """A pele de almofadas de ETFE: tiras em pé, gomos arredondados e frestas escuras."""
    trama = escamas()
    palavra, largura_palavra, altura_palavra = letras_projetadas()
    inicio = 492
    for x in range(CX - MEIA, CX + MEIA + 1):
        for y in range(44, 116):
            lugar = na_casca(x, y)
            if not lugar:
                continue
            coluna, v, u = lugar
            n, fr = int(coluna), coluna % 1
            gomo, dentro = int(v * FILAS), v * FILAS % 1
            curva = 4 * (fr - .5) ** 2                       # a almofada é curva dos lados
            largo = MEIA / COLUNAS * 2 * math.cos((coluna / COLUNAS * 2 - 1) * GIRO) > 3.2
            lado = .92 - .16 * max(0, u + .15) - .07 * abs(u)   # a luz vem do alto, à esquerda
            fresta = False
            if trama.get((n, gomo)):
                fresta = dentro > .6 + .28 * curva and largo
                tom = lado + .1 - .22 * dentro
            else:
                tom = lado - .20 - .10 * v
            if fr < .13 and largo:
                tom -= .13
            elif fr > .8:
                tom -= .06
            elif .2 < fr < .45:
                tom += .05
            cor = misturar((112, 126, 158), (246, 250, 253), round(max(0, min(1, tom)) * 12) / 12)
            if fresta:
                cor = misturar((92, 110, 150), (140, 156, 188), lado)
            # à noite a casca acende por dentro, com pontos mais fortes embaixo
            brilho = .40 + .16 * v
            for foco, forca in ((925, .24), (985, .20), (1046, .24), (1096, .14), (740, .14), (850, .16)):
                brilho += forca * math.exp(-((x - foco) / 27) ** 2 - ((v - .72) / .33) ** 2)
            brilho += .10 if trama.get((n, gomo)) else -.08
            brilho -= .26 if fresta else 0
            brilho -= .10 if fr < .13 and largo else 0
            brilho = round(max(.12, min(1, brilho)) * 11) / 11
            luz = misturar((46, 62, 118), (236, 250, 240), brilho)
            # frente: a palavra projetada, com o resto mais escuro para dar leitura
            escuro = min(1, max(0, (738 - x_da_coluna(n, .5)) / 48))   # clareia aos poucos, tira por tira
            if escuro:
                desce = round(6 * ((x - 690) / 250) ** 2)
                px, py = x - inicio, y - 71 - desce
                if 0 <= px < largura_palavra and 0 <= py < altura_palavra and (px // 3, py // 3) in palavra:
                    luz = (226, 255, 240) if not fresta else (204, 246, 236)
                else:
                    luz = misturar(luz, misturar((26, 48, 96), (80, 142, 172), round(brilho * 8) / 8), escuro)
            flor = projecao(x, y)
            if flor:
                cor_flor, forca = flor
                sombra = .5 if fresta else .02 if trama.get((n, gomo)) else .24
                luz = misturar(luz, misturar(cor_flor, (30, 40, 90), sombra), forca)
            c.ponto(cor, x, y, luz)
    # borda do alto, viga de baixo e juntas grandes da estrutura
    for x in range(CX - MEIA + 20, CX + MEIA - 19):
        u = (x - CX) / (MEIA * .94)
        if abs(u) < 1:
            y = round(topo_casca(u))
            c.ret((236, 240, 246), x, y - 1, 1, 1, (206, 226, 232))
    for x in range(CX - MEIA, CX + MEIA + 1):
        c.ret((92, 96, 118), x, round(base_casca((x - CX) / MEIA)), 1, 2, (120, 140, 170))
    for coluna in (9, 20, 31, 42, 53):
        for k in range(61):
            v = k / 60
            x = x_da_coluna(coluna, v)
            u = (x - CX) / (MEIA * (.94 + .06 * v))
            y = round(topo_casca(u) + v * (base_casca(u) - topo_casca(u)))
            antes = c.luz.get_at((round(x), y))
            c.ponto((142, 152, 176), round(x), y, antes if antes[1] > 224 and x < 700 else (44, 60, 108))


def mastros(c):
    """Lâminas brancas em volta da cobertura, cada uma com a sua escora."""
    for i in range(27):
        coluna = 1.2 + i * (COLUNAS - 2.4) / 26
        x = x_da_coluna(coluna, 0)
        u = (x - CX) / (MEIA * .94)
        y = topo_casca(u)
        alto = 13 + 4 * (1 - abs(u))
        ponta = x + u * 7
        lado = 1 if u < 0 else -1
        escora = 9 * (.25 + abs(u)) * (1 if abs(u) < .85 else .6)
        c.linha((134, 142, 164), (round(ponta + lado), round(y - alto * .75)), (round(x + lado * escora + lado * 2), round(y - 1)))
        for k in range(int(alto) + 1):
            t = k / alto
            px = round(x + (ponta - x) * t)
            largura = 5 if t < .35 else 4 if t < .7 else 3 if t < .92 else 2
            c.ret((230, 234, 242), px - 1, round(y - k), largura, 1, misturar((150, 172, 196), (72, 84, 130), round(t * 4) / 4))
            c.ret((168, 176, 198), px - 2 + largura, round(y - k), 1, 1, (70, 82, 126))


def saia(c, alto, baixo, topo, fundo, gomos, claridade, noite, vaos=()):
    """Toldo de almofadas compridas. alto e baixo são (x esquerdo, x direito) de cada borda."""
    for x in range(min(alto[0], baixo[0]), max(alto[1], baixo[1]) + 1):
        y0 = topo(x)
        for y in range(round(y0), fundo + 1):
            v = (y - y0) / max(1, fundo - y0)
            a = alto[0] + (baixo[0] - alto[0]) * v
            b = alto[1] + (baixo[1] - alto[1]) * v
            if not a <= x <= b:
                continue
            f = (x - a) / (b - a) * gomos
            fr = f % 1
            tom = claridade - .10 * v
            tom += -.24 if fr < .1 else .08 if fr < .45 else 0 if fr < .72 else -.10
            if v < .06:
                tom -= .15
            vao = any(p <= f < q and v > .5 for p, q in vaos)
            if vao:
                c.ponto(VAO if v > .6 else (128, 134, 154), x, y, LUZ_FRIA if .62 < v < .68 else (40, 44, 84) if v > .6 else None)
                continue
            cor = misturar((104, 114, 142), (246, 248, 251), round(max(0, min(1, tom)) * 12) / 12)
            brilho = round((noite[0] + (noite[1] - noite[0]) * v + (tom - claridade) * .5) * 12) / 12
            c.ponto(cor, x, y, misturar((52, 62, 112), (204, 222, 226), max(0, min(1, brilho))))


def parapeito(c, x0, x1, y, altura, s, curva=3):
    """Faixa de concreto das rampas, com as juntas da fôrma e manchas de chuva."""
    meio, metade = (x0 + x1) / 2, (x1 - x0) / 2
    for x in range(x0, x1):
        u = (x - meio) / metade
        dy = round(curva * u * u)
        cor = misturar((204, 202, 198), (152, 154, 166), round((u + 1) / 2 * 5) / 5)
        if (x - x0) % 23 == 0:
            cor = escurecer(cor, .9)
        c.ret(cor, x, y + dy, 1, altura)
        c.ret(clarear(cor, .35), x, y + dy, 1, 1)
        c.ret(escurecer(cor, .78), x, y + dy + altura - 1, 1, 1)
        if s.random() < .16:
            c.ret(escurecer(cor, .93), x, y + dy + 1, 1, s.randint(2, altura - 2))


def vao_iluminado(c, x0, x1, y, altura, parede, s):
    """O espaço escuro entre uma rampa e outra, com a parede de trás e lâmpadas."""
    c.ret(VAO, x0, y, x1 - x0, altura)
    x = x0 + 8
    while x < x1 - 20:
        l = s.randint(26, 46)
        l = min(l, x1 - x - 4)
        c.ret(parede, x, y + 3, l, altura - 3, (138, 150, 174))
        c.ret(escurecer(parede, .85), x + l - 3, y + 3, 3, altura - 3, (104, 116, 148))
        c.ret((120, 122, 138), x, y + 3, l, 1, (184, 198, 208))
        x += l + s.randint(8, 16)
    for x in range(x0 + 4, x1 - 12, 17):
        c.acender(LUZ_FRIA, x, y + 1, 11, 1)


def estadio(c, s):
    chao = CHAO
    # rampas da outra esquina, à esquerda, e as do fundo, à direita
    for x0, x1, y0 in ((416, 486, 120), (1118, 1172, 122)):
        vao_iluminado(c, x0 + 3, x1, y0, chao - y0, (150, 148, 150), s)
        for k, y in enumerate((y0, y0 + 20, y0 + 40)):
            parapeito(c, x0 - 2 * k, x1, y, 8, s, 2)
    c.ret((208, 208, 206), 428, 108, 52, 13)
    c.ret((166, 168, 178), 428, 119, 52, 2)
    # por baixo do toldo da frente: portões, colunas e um pedaço da arquibancada vermelha
    c.ret(VAO, 462, 146, 240, chao - 146, (74, 80, 116))
    for x in range(470, 696, 30):
        c.ret((122, 62, 78), x + 7, 156, 20, 9, (132, 70, 88))
        for k in range(158, 165, 3):
            c.ret((98, 52, 72), x + 7, k, 20, 1, (122, 64, 82))
        c.ret((156, 154, 158), x + 7, 165, 20, 3, (190, 188, 180))
        c.ret((92, 94, 114), x + 7, 168, 20, chao - 168, (116, 122, 146))
        c.ret((190, 158, 92), x + 7, 153, 20, 2, (206, 176, 116))
        c.acender(LUZ_FRIA, x + 10, 151, 14, 1)
        c.ret((174, 172, 172), x, 146, 6, chao - 146, (128, 136, 160))
        c.ret((138, 138, 148), x + 4, 146, 2, chao - 146, (94, 102, 134))
    casca(c)
    mastros(c)

    def sob_a_casca(x):
        return base_casca((x - CX) / MEIA) + 2
    # frente: um toldo só, de gomos em pé, com a testeira de metal
    saia(c, (478, 704), (458, 704), sob_a_casca, 145, 22, .90, (.34, .52))
    c.ret((196, 202, 214), 457, 146, 248, 4, (142, 158, 182))
    c.ret((226, 230, 236), 457, 146, 248, 1, (190, 206, 214))
    c.ret((146, 152, 172), 457, 149, 248, 1, (86, 98, 136))
    # lateral comprida: dois toldos, o de baixo com as entradas recortadas
    saia(c, (884, 1128), (884, 1146), sob_a_casca, 137, 23, .76, (.30, .46))
    c.ret((92, 96, 118), 880, 138, 270, 2, (150, 168, 186))
    saia(c, (878, 1150), (862, 1194), lambda x: 140, chao - 1, 23, .84, (.40, .30),
         ((4.2, 6.2), (11.2, 13.2), (18.2, 20.2)))
    c.ret((206, 208, 212), 860, chao - 1, 337, 2)
    # esquina: três voltas de rampa de concreto
    c.ret(VAO, 700, 108, 184, 36, (74, 82, 118))
    vao_iluminado(c, 700, 772, 112, 26, (160, 156, 152), s)
    c.poligono((208, 207, 204), [(772, 106), (866, 113), (866, 142), (772, 142)])
    c.poligono((172, 173, 180), [(840, 111), (866, 113), (866, 142), (840, 142)])
    c.linha((232, 232, 230), (772, 106), (866, 113))
    c.ret((184, 184, 186), 772, 124, 68, 1)
    parapeito(c, 696, 774, 107, 10, s, 3)
    vao_iluminado(c, 694, 880, 144, 16, (164, 158, 150), s)
    parapeito(c, 690, 884, 133, 11, s, 4)
    vao_iluminado(c, 690, 884, 167, chao - 167, (170, 164, 156), s)
    parapeito(c, 684, 890, 157, 11, s, 4)
    c.ret((202, 164, 76), 706, 172, 40, 2, (232, 198, 116))
    for x, letra in ((760, "F"), (842, "G")):
        c.ret((232, 234, 238), x, 154, 11, 12, (222, 234, 238))
        c.escrever(letra, x + 3, 154, (64, 94, 158), (64, 94, 158))
    # bilheteria ao pé da rampa
    c.ret((206, 208, 210), 790, 173, 26, chao - 173, (176, 188, 198))
    c.ret((78, 118, 168), 790, 171, 26, 4, (92, 146, 206))
    c.ret((88, 96, 122), 794, 178, 18, 4, (246, 232, 184))


# ---------------------------------------------------------------- chão de perto e chegada
def esplanada(c, x0, x1, s):
    """Placas de concreto em tons de cinza, riscadas de branco, e os canteiros de grama."""
    y = CHAO
    c.ret((176, 178, 184), x0, y, x1 - x0, ALTURA_FUNDO - y)
    for linha, altura in ((y, 2), (y + 2, 3), (y + 5, 4), (y + 9, 4)):
        x = x0
        while x < x1:
            l = min(s.randint(14, 48), x1 - x)
            c.ret(s.choice([(180, 182, 188), (170, 172, 180), (162, 164, 174), (142, 145, 158)]), x, linha, l, altura)
            x += l
    c.ret((196, 198, 202), x0, y, x1 - x0, 1)
    for x in range(x0 + 20, x1, 86):
        for k in range(13):
            c.ponto((204, 206, 208), x + k * 2, y + k)
            c.ponto((204, 206, 208), x + k * 2 + 1, y + k)
    for cx, meia in ((548, 58), (836, 70), (1068, 46)):
        for k, dx in ((3, 10), (4, 4), (5, 1), (6, 0), (7, 2), (8, 8)):
            if cx - meia + dx > x0 and cx + meia - dx < x1:
                c.ret(GRAMA[2 if k == 3 else 1], cx - meia + dx, y + k, 2 * (meia - dx), 1)
                for _ in range(meia // 5):
                    c.ponto(GRAMA[0], cx + s.randint(dx - meia, meia - dx), y + k)


def tendas(c, xs, base):
    """Tendas brancas pontudas da entrada, acesas por baixo."""
    for x in xs:
        c.ret((108, 112, 136), x + 1, base - 13, 20, 13, (190, 200, 196))
        for k in range(8):
            c.ret((226, 230, 236), x + 11 - k - k * k // 16, base - 21 + k, 2 * (k + k * k // 16) + 1, 1, (184, 200, 210))
            c.ret((188, 194, 210), x + 12 + k // 2, base - 21 + k, 1 + k // 2 + k * k // 16, 1, (136, 154, 180))
        c.ret((206, 212, 222), x, base - 13, 23, 3, (206, 218, 220))
        for k in (0, 22):
            c.ret((150, 156, 172), x + k, base - 10, 1, 10)


def grades(c, x0, x1, base):
    """Cavaletes de metal que organizam a fila."""
    for x in range(x0, x1):
        n = (x - x0) % 16
        if n in (0, 14):
            c.ret((170, 176, 190), x, base - 8, 1, 8)
        elif n < 14:
            c.ret((178, 184, 196), x, base - 8, 1, 1)
            c.ret((150, 156, 172), x, base - 2, 1, 1)
            if n % 2 == 0:
                c.ret((150, 156, 172), x, base - 7, 1, 5)


def acesso(c, s):
    """Do metrô ao estádio: a mangueira grande, o ramal com a ciclovia e o marco de concreto."""
    grama(c, 340, 432, CHAO - 1, s)
    for x in range(330, 462):               # ramal asfaltado e a ciclovia de borda vermelha
        c.ret((110, 112, 128), x, CHAO + 3, 1, 5)
        c.ret((206, 206, 206), x, CHAO + 2, 1, 1)
        if x % 12 < 6:
            c.ret((214, 186, 98), x, CHAO + 5, 1, 1)
        c.ret((172, 92, 92), x, CHAO + 8, 1, 1)
    arvore(c, 362, CHAO, 24, s)
    palmeira(c, 390, CHAO, 34, s)
    # marco vertical de concreto que marca a entrada
    c.ret((178, 180, 184), 404, 86, 11, CHAO - 86)
    c.ret((206, 206, 206), 404, 86, 2, CHAO - 86)
    c.ret((138, 142, 156), 412, 86, 4, CHAO - 86)
    c.ret((214, 214, 214), 404, 86, 11, 1)
    for y in range(100, CHAO, 14):
        c.ret((160, 162, 170), 406, y, 6, 1)
    c.acender((150, 162, 186), 406, CHAO - 30, 5, 30)
    c.acender((206, 216, 220), 406, CHAO - 12, 5, 12)
    c.ret((92, 96, 118), 401, CHAO - 2, 17, 3)


def estacionamento(c, s):
    """Vagas, placas solares, palmeiras novas e o barranco de pedra cortada."""
    pedras = [(1214, 8, 4), (1226, 15, 5), (1240, 9, 6), (1250, 20, 4), (1258, 10, 4), (1234, 25, 3), (1270, 7, 3)]
    for x in range(1196, 1290):             # barranco: sobe e desce antes da emenda
        t = (x - 1196) / 94
        alto = round(34 * math.sin(math.pi * min(1, t * 1.02)) ** .8) if t < .98 else 0
        for k in range(alto):
            y = CHAO - k
            pedra = min(((x - a) ** 2 / l + (k - b) ** 2, n) for n, (a, b, l) in enumerate(pedras))
            if pedra[0] < 24 and k < alto - 3:
                a, b, l = pedras[pedra[1]]
                face = (x - a) / 3 - (k - b)
                cor = (208, 180, 158) if face < -2 else (184, 152, 136) if face < 2.5 else (150, 120, 118)
            else:
                cor = GRAMA[2 if k > alto - 3 else 1 if (x + k * 3) % 7 else 0]
            c.ponto(cor, x, y)
    # placas solares da usina da Arena, inclinadas
    for i, x in enumerate((1150, 1172)):
        c.poligono((70, 94, 146), [(x + 4, 168), (x + 24, 168), (x + 19, 179), (x - 1, 179)])
        c.linha((150, 168, 200), (x + 4, 168), (x + 24, 168))
        for k in range(5, 20, 5):
            c.linha((112, 136, 180), (x + 4 + k, 168), (x - 1 + k, 179))
        c.linha((112, 136, 180), (x + 2, 173), (x + 22, 173))
        c.ret((132, 136, 152), x + 10, 180, 2, CHAO - 180)
    for x, cor in ((1140, (152, 156, 170)), (1168, (118, 128, 160)), (1204, (170, 120, 118))):
        carro(c, x, CHAO + 4, cor)
    for x, alto in ((1136, 30), (1200, 34), (1236, 26)):
        palmeira(c, x, CHAO - (24 if x == 1236 else 0), alto, s)


def cena():
    c = Cena(LARGURA_FUNDO, ALTURA_FUNDO)
    s = random.Random(2013)

    def morro(x):
        x %= 1280
        return round(138 + 9 * math.sin(x * math.tau / 1280 * 5) + 5 * math.sin(x * math.tau / 1280 * 13 + 1))
    mata(c, 1130, 1280 + 440, morro, 7, FOLHAS_LONGE, s)
    for x in (1212, 1240, 1262, 1288, 1312, 1470, 1610):
        y = morro(x) + s.randint(10, 16)
        casa(c, x, y, s.randint(12, 18), 8, s.choice([(220, 204, 184), (204, 194, 196), (196, 208, 204), (222, 188, 168)]), s)
        copa(c, x + 2, y + 10, 5, FOLHAS_LONGE, s)
        copa(c, x + 13, y + 11, 6, FOLHAS_LONGE, s)
    mata(c, 1130, 1280 + 440, lambda x: morro(x + 300) + 26, 6, FOLHAS, s)
    esplanada(c, 430, 1280, s)
    estadio(c, s)
    grama(c, 1262, 1284, CHAO - 1, s)
    estacionamento(c, s)
    estacao(c, s)
    acesso(c, s)
    tendas(c, (560, 583, 606, 629), CHAO + 1)
    grades(c, 470, 552, CHAO + 2)
    grades(c, 902, 966, CHAO + 2)
    for x in (478, 486, 503, 516, 540, 566, 574, 592, 612, 620, 640, 662, 670, 700, 726, 733, 778, 812, 905, 934,
              1000, 1007, 1056, 1100):
        pessoa(c, x, CHAO + s.randint(1, 4), s)
    for x, alto in ((676, 84), (946, 78), (1112, 70)):
        refletor(c, x, CHAO + 3, alto)
    for x, alto in ((520, 20), (852, 22), (884, 17), (1062, 21)):
        palmeira(c, x, CHAO + 6, alto, s)
    return c


_pronta = []


def _cena():
    if not _pronta:
        _pronta.append(cena())
    return _pronta[0]


def fundo():
    return _cena().dia


def luzes_fundo():
    return _cena().luz


# ---------------------------------------------------------------- lá longe
ALTURA_LONGE = 118


def paisagem_longe():
    """Morros de mata, o Capibaribe barrento, casario e os prédios do Recife no horizonte."""
    c = Cena(LARGURA_LONGE, ALTURA_LONGE)
    s = random.Random(47)
    volta = math.tau / LARGURA_LONGE

    def serra(x):
        return round(42 + 7 * math.sin(x * volta * 2) + 4 * math.sin(x * volta * 5 + 2) + 2 * math.sin(x * volta * 11))
    x = 0
    while x < LARGURA_LONGE:                # prédios do Recife
        perto = abs((x - 470 + 480) % 960 - 480)
        l = s.randint(4, 9)
        if perto < 330:
            a = round((21 - perto / 20) * (.45 + .55 * s.random())) + 3
            y = serra(x) - a
            cor = s.choice([(164, 182, 208), (156, 174, 202), (172, 188, 212)])
            c.ret(cor, x, y, l, a + 8)
            c.ret(escurecer(cor, .92), x + l - 2, y, 2, a + 8)
            for wy in range(y + 2, y + a, 3):
                for wx in range(x + 1, x + l - 2, 2):
                    c.ponto(escurecer(cor, .9), wx, wy, (214, 190, 150) if s.random() < .28 else None)
        x += l + s.choice((0, 1, 1, 3))
    for x in range(LARGURA_LONGE):
        c.ret((132, 162, 176), x, serra(x), 1, ALTURA_LONGE)
    for x in range(0, LARGURA_LONGE, 5):
        copa(c, x, serra(x) + 2, 4, [(128, 158, 174), (134, 164, 178), (142, 172, 182), (152, 180, 186)], s)
    for x in (120, 128, 812):               # antenas no alto do morro
        c.ret((156, 160, 188), x, serra(x) - 22, 1, 22)
        c.ret((156, 160, 188), x - 1, serra(x) - 12, 3, 1)
        c.acender((226, 96, 96), x, serra(x) - 22, 1, 1)

    def colina(x):
        return round(66 + 7 * math.sin(x * volta * 3 + 1) + 4 * math.sin(x * volta * 7))
    for x in range(LARGURA_LONGE):
        c.ret((112, 146, 150), x, colina(x), 1, ALTURA_LONGE)
    for x in range(0, LARGURA_LONGE, 7):
        copa(c, x, colina(x) + 3, 6, [(104, 138, 146), (112, 148, 150), (122, 158, 154), (134, 168, 158)], s)
    for _ in range(46):                     # casario de São Lourenço e Camaragibe
        x = s.randint(0, 959)
        y = colina(x) + s.randint(6, 20)
        c.ret(s.choice([(196, 190, 198), (186, 186, 200), (202, 192, 190)]), x, y, 6, 4)
        c.ret((174, 146, 150), x - 1, y - 2, 8, 2)
        c.ponto((140, 146, 168), x + 2, y + 1, (228, 186, 124))
    for x in range(LARGURA_LONGE):          # o rio, cor de barro, entre as matas
        y = 94 + round(3 * math.sin(x * volta * 4))
        largura = 5 + round(1.5 * math.sin(x * volta * 6))
        c.ret((184, 172, 166), x, y, 1, largura, (92, 88, 130) if x % 9 < 4 else None)
        c.ret((204, 194, 186), x, y, 1, 1)
        c.ret((100, 136, 138), x, y + largura, 1, ALTURA_LONGE)
    for x in range(0, LARGURA_LONGE, 7):
        copa(c, x, 106 + round(3 * math.sin(x * volta * 4)), 6, [(92, 128, 132), (98, 136, 134), (110, 148, 140), (122, 158, 146)], s)
    return c


def longe():
    return paisagem_longe().dia


def luzes_longe():
    return paisagem_longe().luz


# ---------------------------------------------------------------- piso
def piso():
    """Placas de concreto da esplanada, claras e escuras, sobre o barro vermelho do terreno."""
    s = random.Random(11)
    largo = tela(128, 46)
    placas = [(30, (186, 188, 194)), (22, (150, 153, 166)), (26, (178, 180, 188)), (18, (194, 196, 200)), (32, (166, 169, 180))]
    x = 0
    for l, cor in placas:
        ret(largo, cor, x, 0, l, 9)
        ret(largo, clarear(cor, .55), x, 0, l, 1)
        ret(largo, clarear(cor, .18), x, 1, l, 1)
        ret(largo, escurecer(cor, .84), x, 6, l, 3)
        for _ in range(l // 3):
            largo.set_at((x + s.randint(1, l - 2), s.randint(2, 5)), escurecer(cor, .93) if s.random() < .6 else clarear(cor, .15))
        ret(largo, (108, 112, 130), x + l - 1, 1, 1, 8)
        x += l
    ret(largo, CONTORNO, 0, 9, 128, 1)
    ret(largo, (128, 126, 138), 0, 10, 128, 4)              # brita
    for x in range(0, 128, 3):
        largo.set_at((x + s.randint(0, 2), 10 + s.randint(0, 3)), (164, 162, 170))
        largo.set_at(((x + 1) % 128, 10 + s.randint(0, 3)), (96, 92, 110))
    for y in range(14, 46):                                 # barro
        cor = misturar((158, 98, 82), (104, 62, 70), round((y - 14) / 31 * 5) / 5)
        ret(largo, cor, 0, y, 128, 1)
    for _ in range(34):
        x, y, l = s.randint(0, 122), s.randint(17, 43), s.randint(3, 6)
        cor = largo.get_at((x, y))[:3]
        ret(largo, escurecer(cor, .84), x, y, l, 2)
        ret(largo, clarear(cor, .14), x, y, l - 1, 1)
    for x, y in ((16, 24), (57, 31), (92, 21), (111, 37)):  # pedras do terreno
        ret(largo, (150, 128, 126), x, y, 8, 5)
        ret(largo, (186, 162, 152), x + 1, y, 6, 1)
        ret(largo, (108, 88, 98), x, y + 4, 8, 1)
    blocos = []
    for i in range(8):
        bloco = tela(16, 46)
        bloco.blit(largo, (-16 * i, 0))
        blocos.append(bloco)
    return blocos + [ponta_quebrada(blocos[1])]


# ---------------------------------------------------------------- enfeites e poste
def jogador_de_bronze():
    """A escultura do jogador chutando, facetada, no pedestal de granito preto em frente à Arena."""
    q = tela(64, 90)
    clara, meia, sombra, funda = (255, 206, 142), (214, 150, 96), (156, 100, 76), (108, 66, 62)

    def faces(*lista):
        for cor, pontos in lista:
            pygame.draw.polygon(q, cor, pontos)
    ret(q, (52, 50, 66), 21, 66, 34, 23)                    # pedestal
    ret(q, (84, 84, 106), 21, 66, 34, 2)
    ret(q, (38, 36, 52), 48, 68, 7, 21)
    ret(q, (70, 70, 90), 23, 70, 1, 16)
    ret(q, (200, 196, 190), 30, 74, 10, 7)
    ret(q, (138, 134, 140), 32, 76, 6, 1)
    ret(q, (138, 134, 140), 32, 78, 4, 1)
    faces((funda, [(44, 24), (50, 26), (57, 36), (60, 45), (57, 46), (52, 38), (44, 31)]),       # braço de trás
          (sombra, [(44, 24), (49, 26), (55, 36), (58, 45), (52, 37)]),
          (sombra, [(36, 45), (44, 45), (43, 56), (42, 65), (37, 66), (38, 57)]),               # perna de apoio
          (meia, [(36, 45), (40, 45), (40, 57), (39, 65), (37, 65), (38, 57)]),
          (funda, [(33, 64), (43, 62), (43, 66), (33, 66)]),
          (meia, [(32, 40), (38, 38), (38, 47), (24, 46), (12, 49), (10, 45), (23, 40)]),       # perna do chute
          (clara, [(34, 39), (24, 40), (11, 45), (12, 46), (24, 43), (36, 42)]),
          (sombra, [(24, 46), (12, 49), (11, 48), (24, 44), (37, 46), (37, 47)]),
          (meia, [(33, 22), (46, 22), (43, 34), (45, 46), (33, 46), (35, 34)]),                 # tronco e calção
          (clara, [(33, 22), (39, 22), (38, 34), (35, 34)]),
          (sombra, [(41, 34), (46, 23), (44, 34), (46, 46), (40, 46)]),
          (clara, [(34, 36), (39, 36), (37, 44), (33, 45)]),
          (clara, [(44, 21), (47, 24), (35, 30), (27, 30), (27, 27), (34, 26)]),                # braço da frente
          (sombra, [(46, 25), (35, 31), (28, 31), (28, 29), (35, 29)]),
          (meia, [(31, 12), (39, 11), (40, 18), (36, 22), (31, 20)]),                           # cabeça
          (clara, [(31, 13), (35, 13), (34, 20), (31, 19)]),
          (funda, [(30, 10), (36, 8), (42, 11), (41, 17), (38, 13), (31, 13)]))
    pygame.draw.circle(q, meia, (7, 44), 5)                 # bola
    pygame.draw.circle(q, clara, (5, 42), 2)
    faces((sombra, [(8, 47), (12, 43), (11, 48), (7, 49)]))
    ret(q, sombra, 6, 43, 1, 4)
    return contornar(q)


def entrada():
    """Tenda da entrada, com a placa do portão, as catracas e a grade."""
    q = tela(72, 70)
    ret(q, (92, 96, 120), 8, 34, 56, 35)
    ret(q, (112, 118, 142), 8, 34, 56, 3)
    for k in range(15):
        meia = 3 + k + k * k // 13
        ret(q, (232, 236, 242), 36 - meia, 12 + k, 2 * meia, 1)
        ret(q, (196, 204, 220), 36 + meia // 3, 12 + k, meia - meia // 3, 1)
        ret(q, (212, 218, 230), 36 - meia // 3, 12 + k, 1, 1)
    ret(q, (150, 156, 174), 35, 6, 2, 7)
    pygame.draw.polygon(q, (72, 122, 190), [(37, 5), (45, 7), (37, 10)])
    ret(q, (62, 104, 164), 4, 27, 64, 10)
    ret(q, (110, 152, 204), 4, 27, 64, 1)
    letreiro(q, "PORTÃO G", 13, 26, (244, 248, 250))
    for x in (5, 64):
        ret(q, (190, 196, 210), x, 37, 3, 32)
        ret(q, (138, 144, 164), x + 2, 37, 1, 32)
    for x in (16, 32, 48):                                  # catracas de três braços
        ret(q, (176, 184, 200), x, 50, 8, 19)
        ret(q, (214, 220, 230), x, 50, 8, 2)
        ret(q, (126, 132, 154), x + 6, 52, 2, 17)
        ret(q, (104, 190, 120), x + 2, 53, 2, 2)
        pygame.draw.line(q, (222, 226, 234), (x + 8, 56), (x + 12, 56))
        pygame.draw.line(q, (222, 226, 234), (x + 8, 56), (x + 11, 61))
    return contornar(q)


def bicicletario():
    """Bicicletário e a placa de lazer: aos domingos a esplanada vira lugar de pedalar e andar de patins."""
    from fonte import criar_texto
    q = tela(72, 62)
    for x in (42, 64):
        ret(q, (124, 130, 150), x, 38, 2, 23)
    ret(q, (228, 234, 240), 36, 2, 35, 37)
    ret(q, (88, 158, 198), 36, 2, 35, 5)
    ret(q, (192, 200, 214), 69, 7, 2, 32)
    ret(q, (192, 200, 214), 36, 38, 35, 1)
    for texto, y, cor in (("LAZER", 6, (62, 104, 164)), ("NA", 16, (190, 110, 72)), ("ARENA", 26, (62, 104, 164))):
        t = criar_texto(texto, 1, cor, None)
        q.blit(t, (54 - t.get_width() // 2, y))
    for x in (3, 15, 27):                                   # arcos de metal
        pygame.draw.arc(q, (150, 158, 178), (x, 42, 9, 14), 0, math.pi)
        ret(q, (150, 158, 178), x, 48, 1, 13)
        ret(q, (120, 126, 148), x + 8, 48, 1, 13)
    cor = (206, 92, 90)                                     # bicicleta
    for roda in (9, 29):
        pygame.draw.circle(q, (70, 68, 88), (roda, 53), 7, 2)
        q.set_at((roda, 53), (210, 214, 222))
    for p, r in (((9, 53), (15, 43)), ((15, 43), (19, 53)), ((19, 53), (26, 43)), ((15, 43), (26, 43)),
                 ((9, 53), (19, 53)), ((25, 39), (29, 53))):
        pygame.draw.line(q, cor, p, r)
    ret(q, (60, 56, 76), 12, 40, 6, 2)
    ret(q, (60, 56, 76), 22, 38, 5, 2)
    return contornar(q)

def enfeites():
    return [jogador_de_bronze(), entrada(), bicicletario()]


def poste():
    """Poste de aço galvanizado de dois braços, como os do ramal e da esplanada."""
    q = tela(28, 112)
    for y in range(8, 112):
        l = 3 if y > 60 else 2
        ret(q, (156, 162, 178), 13, y, l, 1)
        ret(q, (112, 116, 138), 12 + l, y, 1, 1)
        if l == 3:
            q.set_at((13, y), (190, 196, 208))
    for lado in (-1, 1):                                    # braços que sobem um pouco e as luminárias
        for k in range(12):
            ret(q, (140, 146, 164), 13 + lado * k, 10 - k // 4, 1, 2)
        x = 1 if lado < 0 else 19
        ret(q, (120, 126, 148), x, 6, 8, 2)
        ret(q, (178, 184, 198), x + 1, 5, 6, 1)
        ret(q, (255, 244, 206), x + 1, 8, 6, 2)
    ret(q, (124, 128, 146), 10, 107, 9, 5)
    ret(q, (164, 168, 180), 10, 107, 9, 1)
    ret(q, (150, 156, 172), 11, 13, 6, 2)
    return contornar(q)
