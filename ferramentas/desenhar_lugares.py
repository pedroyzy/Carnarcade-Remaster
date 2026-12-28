"""Desenha o que é próprio de cada ponto turístico: fundo, piso e enfeite.

Para cada lugar saem três arquivos em assets/sprites/:
  fundo_<lugar>.png    a paisagem, que se repete a cada 640 pontos
  piso_<lugar>.png     um bloco de chão inteiro e um quebrado, para a beira do buraco
  enfeite_<lugar>.png  um objeto marcante do lugar (letra M nos mapas)
Uso:  python ferramentas/desenhar_lugares.py
"""
import math
import os
import random
import sys

import pygame

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from desenhar_sprites import CONTORNO, CORES, contornar, pena, salvar, tela

ALTURA_FUNDO = 150


def escurecer(cor, quanto=0.72):
    return tuple(int(c * quanto) for c in cor)


def ret(q, cor, *area):
    pygame.draw.rect(q, CORES[cor] if isinstance(cor, str) else cor, area)


# ---------------------------------------------------------------- fundos
def coqueiro(q, x, base, altura, curva):
    pontos = [(x + curva * (i / 10) ** 2, base - altura * i / 10) for i in range(11)]
    pygame.draw.lines(q, (150, 104, 70), False, pontos, 4)
    pygame.draw.lines(q, (110, 72, 56), False, [(a + 2, b) for a, b in pontos], 1)
    cx, cy = pontos[-1]
    for i, angulo in enumerate((200, 165, 130, 95, 60, 25, -15)):
        a = math.radians(angulo)
        cor = (58, 160, 84) if i % 2 else (36, 124, 78)
        fio = [(cx + 26 * t * math.cos(a), cy - 26 * t * math.sin(a) + 16 * t * t)
               for t in (0, .25, .5, .75, 1)]
        pygame.draw.lines(q, cor, False, fio, 3)
        for px, py in fio[1:]:
            pygame.draw.line(q, cor, (px, py), (px - 2, py + 6))
    pygame.draw.circle(q, (120, 78, 50), (int(cx) - 2, int(cy) + 3), 3)
    pygame.draw.circle(q, (96, 60, 44), (int(cx) + 3, int(cy) + 3), 3)


def letreiro(q, texto, x, y, cor):
    """Escreve com a mesma fonte do jogo."""
    from fonte import criar_texto
    q.blit(criar_texto(texto, 1, cor, None), (x, y))


def logo_vermelho(q, cx, cy, r):
    """O hexágono vermelho com um cubo, do letreiro do shopping."""
    def ponta(i, raio):
        a = math.radians(60 * i - 90)
        return cx + raio * math.cos(a), cy + raio * math.sin(a)
    pygame.draw.polygon(q, CORES["R"], [ponta(i, r) for i in range(6)])
    pygame.draw.polygon(q, CORES["W"], [ponta(i, r * .72) for i in range(6)], 2)
    for i in (1, 3, 5):
        pygame.draw.line(q, CORES["W"], (cx, cy), ponta(i, r * .68), 2)


def fundo_shopping():
    """Shopping Recife: paredão de ripas escuras, vidro, marquise branca e palmeiras."""
    q = tela(640, ALTURA_FUNDO)
    base = ALTURA_FUNDO
    vidro, brilho, branco = (88, 150, 176), (150, 206, 222), (240, 236, 226)
    # bloco de vidro no fundo
    ret(q, vidro, 0, base - 84, 640, 84)
    for x in range(0, 640, 16):
        ret(q, (60, 104, 132), x, base - 84, 1, 84)
        if x % 48 == 0:
            pygame.draw.polygon(q, brilho, [(x + 3, base - 84), (x + 9, base - 84),
                                            (x + 3, base - 60)])
    for y in (base - 84, base - 58, base - 32):
        ret(q, branco, 0, y, 640, 2)
    # paredões de ripas de madeira escura, com o logo
    for x, largura, altura in ((20, 200, 112), (400, 170, 122)):
        ret(q, (84, 58, 54), x, base - altura, largura, altura - 26)
        for y in range(base - altura + 2, base - 28, 4):
            ret(q, (112, 80, 68), x, y, largura, 1)
            ret(q, (58, 40, 44), x, y + 2, largura, 1)
        ret(q, brilho, x, base - altura - 6, largura, 1)        # guarda-corpo de vidro
        for i in range(x, x + largura, 12):
            ret(q, brilho, i, base - altura - 6, 1, 6)
        ret(q, branco, x, base - 27, largura, 3)
        for i in range(x + 6, x + largura - 16, 24):            # vitrines
            ret(q, (255, 226, 150), i, base - 23, 18, 23)
            ret(q, CORES["RBPG"[i // 24 % 4]], i + 6, base - 14, 6, 10)
            ret(q, "S", i + 7, base - 18, 4, 4)
    logo_vermelho(q, 176, base - 82, 20)
    logo_vermelho(q, 536, base - 92, 18)
    ret(q, (84, 58, 54), 414, base - 104, 96, 15)
    letreiro(q, "SHOPPING RECIFE", 417, base - 106, (255, 255, 255))
    # marquise curva da entrada
    for i in range(130):
        y = base - 34 - round(24 * math.sin(math.pi * i / 129))
        ret(q, branco, 246 + i, y, 1, 7)
        ret(q, (176, 170, 172), 246 + i, y + 7, 1, 2)
    for x in (252, 284, 334, 366):
        ret(q, branco, x, base - 44, 3, 44)
    ret(q, (255, 236, 170), 292, base - 30, 36, 30)
    ret(q, branco, 309, base - 30, 2, 30)
    for x, a, c in ((8, 78, 10), (236, 86, -8), (388, 80, 9), (600, 92, -10)):
        coqueiro(q, x, base, a, c)
    for x in range(0, 640, 22):                                 # jardim na frente
        if not 246 < x < 376:
            pygame.draw.circle(q, (44, 130, 84), (x, base), 7)
            pygame.draw.circle(q, (84, 176, 98), (x + 8, base - 1), 5)
            q.set_at((x, base - 5), CORES["Y"])
    return q


def cupula(q, cx, base, r):
    """Torreão com cúpula, dos prédios amarelos do Marco Zero."""
    pygame.draw.circle(q, (150, 130, 112), (cx, base), r)
    pygame.draw.circle(q, (196, 176, 146), (cx - r // 3, base - r // 3), max(2, r // 2))
    ret(q, (246, 206, 110), cx - r, base, 2 * r + 1, 8)
    ret(q, (252, 240, 214), cx - r - 1, base, 2 * r + 3, 2)
    ret(q, (150, 130, 112), cx, base - r - 8, 1, 9)
    pygame.draw.circle(q, CORES["Y"], (cx, base - r - 4), 2)


def palacete(q, x, base, largura, altura, sorteio):
    amarelo, branco = (240, 194, 96), (252, 240, 214)
    topo = base - altura
    ret(q, amarelo, x, topo, largura, altura)
    ret(q, escurecer(amarelo, .8), x + largura - 3, topo, 3, altura)
    ret(q, branco, x - 2, topo, largura + 4, 4)
    for i in range(x, x + largura - 2, 5):
        ret(q, branco, i, topo - 5, 2, 5)
    ret(q, branco, x, topo - 6, largura, 1)
    andar = altura // 3
    for a in range(3):
        chao = base - a * andar
        ret(q, branco, x, chao - 1, largura, 2)
        vaos = largura // 14
        for v in range(vaos):
            vx = round(x + (v + .5) * largura / vaos) - 3
            alto = andar - 12
            dentro = (255, 224, 130) if sorteio.random() < .35 else (86, 74, 96)
            pygame.draw.circle(q, branco, (vx + 3, chao - alto), 5)
            ret(q, branco, vx - 2, chao - alto, 11, alto - 4 * (a > 0))
            pygame.draw.circle(q, dentro, (vx + 3, chao - alto), 3)
            ret(q, dentro, vx, chao - alto, 7, alto - 4 * (a > 0))
    cupula(q, x + 10, topo - 8, 9)
    cupula(q, x + largura - 11, topo - 8, 9)
    cupula(q, x + largura // 2, topo - 12, 12)


def fundo_marco_zero():
    """A praça: palacetes amarelos de um lado e, no arrecife, a Torre de Cristal."""
    q = tela(640, ALTURA_FUNDO)
    sorteio = random.Random(8)
    base = ALTURA_FUNDO
    linha = base - 50                   # altura do arrecife, no meio da água
    for x in range(640):
        topo = linha - round(2 + 2 * abs(math.sin(x * 0.21)) + math.sin(x * 0.07))
        pygame.draw.line(q, (104, 92, 104), (x, topo), (x, linha + 4))
        q.set_at((x, topo), (160, 146, 150))
    cx = 470                            # torre de cerâmica com a flor no topo
    for y in range(linha - 88, linha - 3):
        k = (y - linha + 88) / 88
        meia = round(4 + 5 * k + 1.2 * math.sin(y * 0.8))
        cor = [(182, 110, 78), (206, 138, 92), (96, 146, 130)][y // 5 % 3]
        pygame.draw.line(q, cor, (cx - meia, y), (cx + meia, y))
        pygame.draw.line(q, escurecer(cor), (cx + meia // 2, y), (cx + meia, y))
    for a in range(20, 170, 25):
        rad = math.radians(a)
        pygame.draw.polygon(q, (90, 190, 180) if a % 2 else (222, 178, 92), [
            (cx - 4, linha - 87), (cx + 4, linha - 87),
            (cx + 11 * math.cos(rad), linha - 87 - 11 * math.sin(rad))])
    for dx in (-60, -44, -28, 28, 44, 60):                      # esculturas menores
        ret(q, (182, 110, 78), cx + dx - 2, linha - 18, 5, 16)
        pygame.draw.circle(q, (96, 146, 130), (cx + dx, linha - 20), 4)
    for x, cor in ((400, "R"), (560, "B")):                     # catamarãs
        pygame.draw.polygon(q, CORES[cor], [(x - 20, linha + 16), (x + 22, linha + 16),
                                            (x + 15, linha + 25), (x - 14, linha + 25)])
        ret(q, "W", x - 8, linha + 8, 18, 8)
        ret(q, "C", x - 5, linha + 10, 4, 3)
        ret(q, "C", x + 3, linha + 10, 4, 3)
    palacete(q, 0, base, 104, 96, sorteio)
    palacete(q, 122, base, 60, 104, sorteio)
    palacete(q, 200, base, 118, 88, sorteio)
    for x in (112, 191, 330, 632):
        coqueiro(q, x, base, 84, 4)
    return q


def arvore(q, x, base):
    """Árvore antiga, de copa larga, como as da rua."""
    for i in range(-4, 5):
        pygame.draw.line(q, (96, 66, 54) if i % 3 else (70, 48, 46), (x + i * 2, base),
                         (x + i, base - 62))
    for dx, dy, r in ((-24, -70, 16), (22, -72, 17), (0, -88, 20), (-14, -80, 16), (14, -64, 14)):
        pygame.draw.circle(q, (36, 104, 72), (x + dx, base + dy + 3), r)
    for dx, dy, r in ((-26, -74, 11), (20, -77, 12), (-2, -95, 14), (-12, -82, 9)):
        pygame.draw.circle(q, (62, 150, 84), (x + dx, base + dy), r)
    for dx, dy, r in ((-28, -78, 5), (16, -82, 5), (-6, -100, 6)):
        pygame.draw.circle(q, (120, 190, 96), (x + dx, base + dy), r)


def sobrado(q, x, base, largura, altura, cor, andares, sorteio):
    """Casarão colorido com janelas em arco e platibanda."""
    branco = (250, 242, 226)
    topo = base - altura
    ret(q, cor, x, topo, largura, altura)
    ret(q, escurecer(cor, .8), x + largura - 2, topo, 2, altura)
    ret(q, branco, x, topo, largura, 3)
    tipo = sorteio.randint(0, 2)
    meio = x + largura // 2
    if tipo == 0:
        pygame.draw.polygon(q, cor, [(x + 3, topo), (meio, topo - 13), (x + largura - 4, topo)])
        pygame.draw.lines(q, branco, False,
                          [(x + 2, topo), (meio, topo - 13), (x + largura - 3, topo)], 2)
    elif tipo == 1:
        pygame.draw.circle(q, cor, (meio, topo + 1), largura // 4)
        pygame.draw.circle(q, branco, (meio, topo + 1), largura // 4, 2)
        ret(q, cor, x, topo + 3, largura - 2, largura // 4)
    else:
        for i in range(x + 1, x + largura - 3, 5):
            ret(q, branco, i, topo - 5, 3, 5)
        ret(q, branco, x, topo - 6, largura, 1)
    passo = altura / andares
    cor_porta = sorteio.choice([(44, 84, 150), (40, 112, 88), (140, 50, 56)])
    vaos = max(2, largura // 15)
    for a in range(andares):
        chao = round(base - a * passo)
        if a:
            ret(q, branco, x, chao - 1, largura, 1)
        for v in range(vaos):
            vx = round(x + (v + .5) * largura / vaos) - 3
            alto = round(passo * .62)
            pygame.draw.circle(q, branco, (vx + 3, chao - alto), 5)
            ret(q, branco, vx - 2, chao - alto, 11, alto - (3 if a else 0))
            acesa = a and sorteio.random() < .4
            dentro = (255, 220, 120) if acesa else cor_porta
            pygame.draw.circle(q, dentro, (vx + 3, chao - alto), 3)
            ret(q, dentro, vx, chao - alto, 7, alto - (3 if a else 0))
            ret(q, branco, vx + 3, chao - alto - 3, 1, alto)
            if a:                       # varandinha de ferro
                for i in range(-3, 11, 2):
                    ret(q, CONTORNO, vx + i, chao - 7, 1, 5)
                ret(q, CONTORNO, vx - 3, chao - 8, 13, 1)


FACHADAS = [(232, 92, 84), (246, 190, 74), (92, 176, 206), (124, 190, 116), (236, 136, 168),
            (244, 150, 84), (164, 128, 206), (96, 196, 176)]


def fundo_bom_jesus():
    q = tela(640, ALTURA_FUNDO)
    sorteio = random.Random(4)
    x, i = 0, 0
    while x < 640:
        largura = min(sorteio.choice((40, 46, 52)), 640 - x)
        if 640 - x - largura < 40:
            largura = 640 - x
        sobrado(q, x, ALTURA_FUNDO, largura, sorteio.randint(98, 128), FACHADAS[i % 8], 3, sorteio)
        x += largura
        i += 3
    for x in (118, 430):
        arvore(q, x, ALTURA_FUNDO)
    for x in (282, 566):                # palmeiras-imperiais
        coqueiro(q, x, ALTURA_FUNDO, 104, 3)
    return q


def fundo_fafire():
    """Fafire: prédio verde de três andares, com faixas de janelas e moldura branca."""
    q = tela(640, ALTURA_FUNDO)
    base = ALTURA_FUNDO
    verde, escuro, branco = (112, 196, 62), (44, 132, 66), (240, 244, 234)
    ret(q, verde, 0, base - 112, 640, 112)
    ret(q, escuro, 0, base - 118, 640, 6)
    ret(q, branco, 0, base - 112, 640, 2)
    for a in range(3):
        y = base - 100 + a * 34
        ret(q, escuro, 0, y - 4, 640, 4)
        ret(q, branco, 0, y, 640, 20)
        for x in range(2, 640, 14):     # janelas de vidro com persianas
            acesa = (x * 7 + a * 5) % 9 < 3
            ret(q, (255, 228, 140) if acesa else (96, 122, 134), x, y + 2, 11, 16)
            for j in range(3):
                ret(q, branco, x, y + 5 + j * 4, 11, 1)
        for x in range(0, 640, 84):     # pilares que marcam a fachada
            ret(q, escuro, x, y - 4, 3, 26)
    # portaria com o letreiro
    for x in (196, 516):
        ret(q, escuro, x, base - 120, 88, 120)
        ret(q, verde, x + 3, base - 117, 82, 117)
        ret(q, (34, 70, 134), x + 10, base - 106, 68, 20)
        ret(q, branco, x + 10, base - 106, 68, 1)
        letreiro(q, "FAFIRE", x + 26, base - 103, (255, 255, 255))
        ret(q, branco, x + 8, base - 48, 72, 5)
        for i in (12, 72):
            ret(q, branco, x + i, base - 44, 4, 44)
        ret(q, (255, 236, 170), x + 26, base - 34, 36, 34)
        ret(q, escuro, x + 43, base - 34, 2, 34)
    for x in (60, 110, 330, 392, 470):  # troncos altos das palmeiras
        coqueiro(q, x, base, 128, 2)
    for x in range(0, 640, 5):          # grade da calçada
        if not (190 < x < 290 or 510 < x < 610):
            ret(q, (214, 224, 220), x, base - 16, 1, 16)
    for a, b in ((0, 190), (290, 510), (610, 640)):
        ret(q, (214, 224, 220), a, base - 14, b - a, 1)
        ret(q, (120, 128, 126), a, base - 4, b - a, 4)
    return q


def fundo_arena():
    """Arena Pernambuco à noite: pele de losangos azuis acesos e mastros no topo."""
    q = tela(640, ALTURA_FUNDO)
    base = ALTURA_FUNDO
    sorteio = random.Random(2014)
    cx, meia = 320, 262
    for x in range(cx - meia, cx + meia + 1):
        u = (x - cx) / meia
        topo = base - 34 - round(76 * (1 - abs(u) ** 3.2) ** .5)
        fundo = base - 22
        for y in range(topo, fundo):
            # losangos: cada um com o seu brilho
            a, b = (x + y) // 9, (x - y) // 9
            brilho = random.Random(a * 131 + b * 17).random()
            cor = (40, 110, 190) if brilho < .35 else (64, 170, 230) if brilho < .75 else (170, 236, 255)
            if (x + y) % 9 == 0 or (x - y) % 9 == 0:
                cor = (30, 74, 140)
            if y - topo < 3:
                cor = (226, 240, 250)
            q.set_at((x, y), cor)
    for i in range(-9, 10):             # mastros da cobertura
        u = i / 10
        topo = base - 34 - round(76 * (1 - abs(u) ** 3.2) ** .5)
        x = cx + round(u * meia)
        pygame.draw.line(q, (206, 214, 234), (x, topo), (x + i, topo - 11), 2)
        q.set_at((x + i, topo - 12), CORES["R"])
    for i, (l, y) in enumerate(((150, 58), (174, 44), (198, 30))):     # rampas de concreto
        ret(q, (72, 66, 92), cx - l, base - y, 2 * l, 9)
        ret(q, (196, 190, 200), cx - l, base - y - 3, 2 * l, 4)
        for x in range(cx - l + 6, cx + l - 4, 16):
            ret(q, (255, 226, 140), x, base - y + 3, 5, 3)
    ret(q, (30, 40, 92), cx - 66, base - 78, 132, 15)
    ret(q, "W", cx - 66, base - 78, 132, 1)
    letreiro(q, "ARENA PERNAMBUCO", cx - 48, base - 80, (255, 255, 255))
    ret(q, (110, 102, 126), 0, base - 22, 640, 22)              # esplanada
    ret(q, (150, 142, 160), 0, base - 22, 640, 2)
    for x in range(0, 640, 7):          # a torcida chegando
        if sorteio.random() < .8:
            alto = sorteio.randint(6, 9)
            y = base - sorteio.randint(4, 14)
            ret(q, sorteio.choice("RWBYG"), x, y - alto + 3, 4, alto - 3)
            ret(q, sorteio.choice("Ss"), x + 1, y - alto, 2, 3)
    for x in (16, 44, 600, 628):        # mata em volta
        pygame.draw.circle(q, (36, 104, 72), (x, base - 28), 16)
        pygame.draw.circle(q, (62, 150, 84), (x - 3, base - 33), 9)
    return q


def fundo_ponte():
    """Na ponte a paisagem é a silhueta do centro; aqui só vai o cais."""
    q = tela(640, ALTURA_FUNDO)
    base = ALTURA_FUNDO - 54
    ret(q, (150, 136, 150), 0, base, 640, 4)
    ret(q, (104, 92, 116), 0, base + 4, 640, 4)
    for x in range(0, 640, 16):
        ret(q, (104, 92, 116), x, base, 1, 4)
    return q


# ---------------------------------------------------------------- pisos
def piso(padrao, corpo):
    """padrao(x, y) dá a cor das 9 linhas de cima; corpo é a cor da terra."""
    q = tela(16, 46)
    q.fill(corpo)
    for x in range(16):
        for y in range(9):
            q.set_at((x, y), padrao(x, y))
    ret(q, CONTORNO, 0, 9, 16, 1)
    ret(q, escurecer(corpo, 1.15) if max(corpo) < 220 else corpo, 0, 10, 16, 2)
    for x, y in ((3, 17), (11, 21), (6, 28), (13, 33), (2, 38)):
        ret(q, escurecer(corpo, .8), x, y, 3, 2)
    ponta = q.copy()
    for y in range(46):
        falta = (0, 0, 0, 1, 2, 1, 1, 2, 3, 2)[y % 10] if y < 10 else 2 + y % 3
        pygame.draw.rect(ponta, (0, 0, 0, 0), (16 - falta, y, falta, 1))
        ponta.set_at((15 - falta, y), CONTORNO)
    return [q, ponta]


def porcelanato(x, y):
    if y == 0:
        return 255, 252, 246
    if x % 16 == 15 or y == 5:
        return 176, 164, 172
    return (246, 236, 224) if y < 3 else (222, 210, 206)


def concreto(x, y):
    if y == 0:
        return 220, 224, 232
    return (112, 118, 140) if x == 15 or y == 6 else (166, 170, 186)


def calcada_verde(x, y):
    if y == 0:
        return 250, 250, 236
    return (70, 156, 84) if (x // 4 + y // 4) % 2 else (228, 226, 206)


def paralelepipedo(claro, escuro):
    def cor(x, y):
        if y % 3 == 2 or (x + (y // 3) * 4) % 8 == 7:
            return escuro
        return claro if (x // 8 + y // 3) % 2 else tuple(min(255, c + 14) for c in claro)
    return cor


def mosaico(x, y):              # pontas de estrela, como na rosa dos ventos do Marco Zero
    if y == 0:
        return 255, 250, 240
    return (200, 62, 62) if abs(x - 8) + abs(y - 5) < 3 else (
        (62, 58, 84) if abs(x - 8) + abs(y - 5) < 6 else (236, 228, 214))


# ---------------------------------------------------------------- enfeites
def carrinho():
    """Carrinho de compras cheio de fantasias."""
    q = tela(40, 38)
    for i, cor in enumerate("PYGC"):
        pena(q, (12 + i * 6, 16), 105 - i * 12, 14, 3, cor if cor != "C" else "B")
    pygame.draw.polygon(q, CORES["w"], [(6, 13), (36, 13), (32, 27), (10, 27)])
    for x in range(10, 34, 4):
        pygame.draw.line(q, CORES["q"], (x, 14), (x + (20 - x) // 5, 26))
    for y in (17, 21):
        ret(q, "q", 8, y, 26, 1)
    pygame.draw.line(q, CORES["R"], (6, 13), (1, 9), 2)
    pygame.draw.line(q, CORES["q"], (11, 27), (9, 32), 2)
    ret(q, "q", 9, 31, 24, 2)
    pygame.draw.circle(q, CORES["D"], (13, 35), 2)
    pygame.draw.circle(q, CORES["D"], (30, 35), 2)
    return contornar(q)


def livros():
    """Pilha gigante de livros com um capelo em cima."""
    q = tela(44, 46)
    for i, (cor, x) in enumerate((("B", 4), ("R", 8), ("Y", 3), ("V", 7))):
        y = 37 - i * 7
        ret(q, cor, x, y, 32, 7)
        ret(q, "W", x + 29, y + 1, 4, 5)
        ret(q, "Y" if cor != "Y" else "R", x + 5, y, 2, 7)
        ret(q, CONTORNO, x, y, 32, 1)
    ret(q, "d", 15, 10, 16, 6)
    pygame.draw.polygon(q, CORES["D"], [(6, 8), (23, 2), (40, 8), (23, 14)])
    pygame.draw.line(q, CORES["Y"], (23, 8), (37, 10))
    ret(q, "Y", 36, 10, 2, 6)
    return contornar(q)


def bola():
    """Bola de futebol gigante em um pedestal."""
    q = tela(40, 46)
    pygame.draw.circle(q, CORES["W"], (20, 19), 17)
    pygame.draw.circle(q, CORES["w"], (23, 22), 14)
    pygame.draw.circle(q, CORES["W"], (18, 17), 14)
    for i in range(5):
        a = math.radians(i * 72 - 90)
        x, y = 20 + 13 * math.cos(a), 19 + 13 * math.sin(a)
        pygame.draw.line(q, CORES["K"], (20, 19), (x, y))
        pygame.draw.circle(q, CORES["K"], (round(x), round(y)), 3)
    pygame.draw.circle(q, CORES["K"], (20, 19), 5)
    ret(q, "B", 10, 36, 20, 9)
    ret(q, "Y", 10, 36, 20, 2)
    return contornar(q)


def rosa_dos_ventos():
    q = tela(46, 46)
    ret(q, (214, 204, 196), 12, 38, 22, 7)
    ret(q, (170, 158, 164), 18, 32, 10, 6)
    centro = (23, 18)
    pygame.draw.circle(q, CORES["b"], centro, 16)
    pygame.draw.circle(q, CORES["Y"], centro, 16, 2)
    for i in range(8):
        a = math.radians(i * 45)
        longo = 13 if i % 2 == 0 else 8
        lado = math.radians(i * 45 + 40)
        pygame.draw.polygon(q, CORES["R" if i % 2 == 0 else "W"], [
            centro, (centro[0] + 4 * math.cos(lado), centro[1] + 4 * math.sin(lado)),
            (centro[0] + longo * math.cos(a), centro[1] + longo * math.sin(a))])
    pygame.draw.circle(q, CORES["W"], centro, 2)
    return contornar(q)


def estandarte():
    q = tela(34, 70)
    ret(q, "y", 16, 2, 2, 68)
    ret(q, "Y", 3, 8, 28, 2)
    pygame.draw.polygon(q, CORES["v"], [(5, 10), (29, 10), (29, 42), (17, 50), (5, 42)])
    pygame.draw.polygon(q, CORES["Y"], [(5, 10), (29, 10), (29, 42), (17, 50), (5, 42)], 2)
    for i in range(7):
        pena(q, (17, 9), 30 + i * 20, 8, 2, "RYGBPGR"[i], "W")
    pygame.draw.circle(q, CORES["R"], (17, 26), 7)
    pygame.draw.circle(q, CORES["Y"], (17, 26), 4)
    for i in range(4):
        ret(q, "PCGY"[i], 8 + i * 5, 36, 3, 3)
    return contornar(q)


if __name__ == "__main__":
    pedra = (118, 106, 124)
    lugares = {
        "shopping": (fundo_shopping(), piso(porcelanato, (150, 132, 138)), carrinho()),
        "marco_zero": (fundo_marco_zero(), piso(mosaico, pedra), rosa_dos_ventos()),
        "bom_jesus": (fundo_bom_jesus(), piso(paralelepipedo((146, 138, 158), (86, 78, 104)),
                                              (106, 88, 100)), estandarte()),
        "fafire": (fundo_fafire(), piso(calcada_verde, (116, 104, 104)), livros()),
        "arena": (fundo_arena(), piso(concreto, (96, 96, 120)), bola()),
        "ponte": (fundo_ponte(), None, estandarte()),
    }
    for nome, (fundo, chao, enfeite) in lugares.items():
        salvar("fundo_" + nome, [fundo])
        if chao:                        # o piso da ponte sai de desenhar_sprites.py
            salvar("piso_" + nome, chao)
        salvar("enfeite_" + nome, [enfeite])
    print("Lugares prontos em assets/sprites/")
