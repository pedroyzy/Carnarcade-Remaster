"""Fafire (hoje UniFafire), Avenida Conde da Boa Vista, 921, Recife.

Da esquerda para a direita, na paisagem de perto:
  edifício modernista da avenida (térreo de lojas com marquise)
  Igreja Presbiteriana da Boa Vista, nº 521, branca e neogótica
  Fafire: volume prateado curvo, ala de trás sobre pilotis, bloco principal com o letreiro
  ala antiga, com telhado de barro e venezianas brancas
  Colégio de São José, no mesmo terreno: fachada art déco, estátua, palmeira e portão de ferro
  estação de BRT da Soledade
"""
import math
import random

import pygame

from .comum import (ALTURA_FUNDO, LARGURA_FUNDO, LARGURA_LONGE, clarear, contornar, degrade, escurecer,
                    letreiro, misturar, ponta_quebrada, ret, tela)

BASE = 198              # as 2 últimas linhas ficam escondidas atrás do chão

# cores tiradas das fotos, um pouco mais calmas para o jogador se destacar
LIMAO, LIMAO_CLARO, LIMAO_SOMBRA = (136, 192, 66), (164, 212, 92), (106, 162, 56)
PETROLEO, PETROLEO_CLARO, PETROLEO_SOMBRA = (38, 98, 88), (62, 128, 112), (26, 70, 68)
BRANCO, GELO, CINZA = (238, 242, 236), (208, 218, 218), (166, 180, 184)
VIDRO, VIDRO_CLARO, VIDRO_ESCURO = (84, 112, 128), (124, 156, 170), (62, 84, 102)
AZUL_LOGO, VERDE_LOGO = (32, 58, 112), (34, 138, 84)
LUZ, LUZ_FRIA = (255, 226, 140), (226, 244, 236)

luzes = []              # (cor, x, y, largura, altura) do que acende, anotado enquanto o fundo é desenhado
banhos = []             # (cor, x, y, largura, altura, força): parede iluminada por refletor ou luminária


# ---------------------------------------------------------------- peças que se repetem
def acender(cor, *area):
    luzes.append((cor, *area))


def ogiva(q, cor, cx, topo, largura, altura):
    """Janela ou porta de ponta, como nas igrejas neogóticas."""
    meia = largura / 2
    for i in range(altura):
        m = max(0.5, meia * min(1, (i + 1) / (largura * .9)) ** .6)
        ret(q, cor, round(cx - m), topo + i, max(1, round(m * 2)), 1)


def copa(q, cx, cy, rx, ry, semente, tons, flores=None):
    """Copa de árvore em cachos de folhas; tons vão do escuro ao claro."""
    s = random.Random(semente)
    cachos = []
    for _ in range(int(rx * ry / 5)):
        a, d = s.uniform(0, math.tau), math.sqrt(s.random())
        cachos.append((cx + rx * d * math.cos(a), cy + ry * d * math.sin(a), s.uniform(-.25, .25)))
    cachos.sort(key=lambda c: -c[1])
    pygame.draw.ellipse(q, tons[1], (cx - rx * .8, cy - ry * .75, rx * 1.6, ry * 1.5))
    for x, y, sorte in cachos:
        luz = -.45 * (x - cx) / rx - .65 * (y - cy) / ry + sorte
        i = max(0, min(len(tons) - 1, int((luz + .85) / 1.7 * len(tons))))
        x, y = int(x), int(y)
        ret(q, tons[max(0, i - 1)], x - 3, y - 1, 7, 4)
        ret(q, tons[i], x - 3, y - 2, 6, 3)
        ret(q, tons[i], x - 1, y - 3, 3, 1)
        if i + 1 < len(tons):
            ret(q, tons[i + 1], x - 2, y - 2, 2, 1)
    if flores:
        for x, y, _ in s.sample(cachos, len(cachos) // 7):
            ret(q, flores, int(x), int(y), 2, 1)


FOLHAS = [(34, 82, 62), (44, 102, 66), (58, 124, 70), (80, 148, 76), (112, 172, 86)]


def arvore(q, x, altura, rx, ry, semente, tons=FOLHAS, flores=None, base=BASE):
    """Árvore de sombra, com tronco grosso que se abre em galhos."""
    tronco, sombra, luz = (112, 88, 74), (84, 66, 62), (140, 114, 92)
    for i in range(altura):
        abre = 3 if i > altura - 4 else 2
        ret(q, tronco, x - abre, base - altura + i, abre * 2 + 1, 1)
        ret(q, luz, x - abre, base - altura + i, 1, 1)
        ret(q, sombra, x + abre - 1, base - altura + i, 2, 1)
    for dx in (-rx // 2, rx // 2):
        pygame.draw.line(q, sombra, (x, base - altura + 8), (x + dx, base - altura - 6), 3)
    copa(q, x, base - altura - ry // 2, rx, ry, semente, tons, flores)


def palmeira(q, x, altura, raio=30, base=BASE, grossura=3):
    """Palmeira-imperial: tronco cinza com anéis, palmito verde e folhas em pena."""
    topo = base - altura
    for i in range(altura):
        m = grossura + (1 if altura * .35 < i < altura * .8 or i > altura - 4 else 0)
        y = topo + i
        ret(q, (164, 156, 146), x - m // 2, y, m, 1)
        ret(q, (196, 188, 172), x - m // 2, y, 1, 1)
        ret(q, (126, 118, 118), x - m // 2 + m - 1, y, 1, 1)
        if i % 7 == 3:
            ret(q, (138, 130, 126), x - m // 2, y, m, 1)
    ret(q, (92, 150, 74), x - 2, topo - 2, grossura + 1, 13)
    ret(q, (128, 180, 90), x - 2, topo - 2, 1, 13)
    ret(q, (62, 116, 66), x - 2 + grossura, topo - 2, 1, 13)
    cx, cy = x, topo - 3
    folhas = ((172, 1.0, 1.05), (8, 1.0, 1.05), (150, 1.0, .85), (30, 1.0, .85), (205, .8, .9), (-25, .8, .9),
              (128, .95, .7), (52, .95, .7), (105, .9, .5), (75, .9, .5))
    for angulo, comprimento, queda in folhas:
        a = math.radians(angulo)
        clara = angulo > 88
        nervo = (134, 184, 90) if clara else (92, 150, 74)
        folha = (80, 148, 76) if clara else (50, 112, 68)
        pontos = []
        for k in range(17):
            t = k / 16
            pontos.append((cx + raio * comprimento * t * math.cos(a),
                           cy - raio * comprimento * t * math.sin(a) + raio * queda * .62 * t * t))
        for k, (px, py) in enumerate(pontos[2:]):
            fio = (3 + 5 * math.sin(math.pi * min(1, (k + 2) / 15))) * raio / 30
            lado = 1 if math.cos(a) > 0 else -1
            pygame.draw.line(q, folha, (px, py), (px + lado * 1.5, py + fio))
            if k % 2:
                pygame.draw.line(q, folha, (px, py), (px + lado * 3, py - fio * .45))
        pygame.draw.lines(q, nervo, False, pontos)


def cerca_viva(q, x, largura, altura, semente, flores=(214, 92, 66)):
    """Cerca viva baixa com as ixoras vermelhas do jardim da Fafire."""
    s = random.Random(semente)
    for i in range(largura):
        a = altura + int(1.5 * math.sin(i * .5) + s.choice((0, 0, 1)))
        ret(q, FOLHAS[1], x + i, BASE - a, 1, a + 2)
        ret(q, FOLHAS[3], x + i, BASE - a, 1, 2)
    for _ in range(largura * altura // 9):
        ret(q, s.choice(FOLHAS[:4]), x + s.randrange(max(1, largura - 2)), BASE - s.randrange(1, altura), 2, 1)
    for _ in range(largura // 7 if flores else 0):
        fx, fy = x + s.randrange(max(1, largura - 3)), BASE - s.randrange(altura // 2, altura + 1)
        ret(q, escurecer(flores, .85), fx, fy, 3, 1)
        ret(q, flores, fx, fy - 1, 2, 1)


def arvore_da_fafire(q, cx, cy, r):
    """O símbolo da faculdade: disco verde com uma árvore branca de copa em bolinhas."""
    pygame.draw.circle(q, VERDE_LOGO, (cx, cy), r)
    ret(q, BRANCO, cx - 1, cy, 3, r)
    for dx, dy in ((0, -.5), (-.5, -.15), (.5, -.15), (0, -.05)):
        pygame.draw.circle(q, BRANCO, (round(cx + dx * r), round(cy + dy * r)), max(1, round(r * .36)))


# ---------------------------------------------------------------- avenida
def edificio_da_avenida(q, x, largura, topo):
    """Torre modernista de concreto com brises cor de ocre, como as que cercam a avenida."""
    concreto, sombra, luz = (178, 172, 166), (136, 132, 138), (204, 198, 188)
    loja = 154
    ret(q, concreto, x, topo, largura, loja - topo)
    ret(q, luz, x, topo, largura, 2)
    ret(q, sombra, x, topo + 5, largura, 1)
    ret(q, (152, 146, 144), x + 22, topo - 8, 30, 8)            # casa de máquinas e caixa-d'água
    ret(q, (178, 172, 166), x + 22, topo - 8, 30, 1)
    s = random.Random(8)
    for andar, y in enumerate(range(topo + 9, loja - 12, 13)):
        for i, jx in enumerate(range(x + 3, x + largura - 14, 10)):
            ret(q, VIDRO_ESCURO, jx, y, 8, 6)
            ret(q, VIDRO, jx, y + 1, 4, 5)
            if s.random() < .4:                                 # cortinas
                ret(q, s.choice(((190, 178, 158), (176, 150, 140), (150, 170, 172))), jx + 4, y + 1, 4, 5)
            ret(q, (206, 172, 112), jx, y + 6, 8, 5)            # painel de brise
            ret(q, (178, 144, 96), jx, y + 8, 8, 1)
            ret(q, (178, 144, 96), jx, y + 10, 8, 1)
            if s.random() < .13:                                # ar-condicionado
                ret(q, GELO, jx + 2, y + 6, 4, 3)
                ret(q, sombra, jx + 2, y + 8, 4, 1)
            if s.random() < .34:
                acender(s.choice((LUZ, (255, 206, 122), LUZ_FRIA)), jx, y + 1, 8, 5)
        ret(q, luz, x, y + 11, largura, 1)
    for px in range(x, x + largura - 10, 10):                   # montantes verticais
        ret(q, luz, px + 1, topo + 7, 1, loja - topo - 7)
        ret(q, sombra, px + 2, topo + 7, 1, loja - topo - 7)
    ret(q, sombra, x + largura - 11, topo + 2, 11, loja - topo)   # lado na sombra
    # sobreloja, marquise e lojas do térreo
    ret(q, (148, 140, 140), x, loja - 8, largura, 8)
    for jx in range(x + 4, x + largura - 12, 14):
        ret(q, VIDRO, jx, loja - 7, 11, 5)
        ret(q, VIDRO_CLARO, jx, loja - 7, 4, 1)
    ret(q, luz, x, loja, largura + 5, 2)
    ret(q, concreto, x, loja + 2, largura + 5, 3)
    ret(q, sombra, x, loja + 5, largura + 5, 2)
    ret(q, (92, 88, 100), x, loja + 7, largura, BASE - loja)
    vitrines = ((198, 140, 78), (120, 158, 160), (178, 102, 88), (118, 148, 108))
    for i, vx in enumerate(range(x + 4, x + largura - 18, 25)):
        ret(q, vitrines[i % 4], vx, loja + 9, 21, 6)            # letreiro liso, sem marca
        ret(q, clarear(vitrines[i % 4], .3), vx, loja + 9, 21, 1)
        ret(q, (70, 82, 96), vx, loja + 16, 21, BASE - loja - 16)
        if i == 2:                                              # porta de enrolar fechada
            for y in range(loja + 16, BASE, 3):
                ret(q, (146, 150, 158), vx, y, 21, 2)
        else:
            ret(q, (108, 128, 136), vx + 1, loja + 17, 19, 18)
            ret(q, (138, 156, 160), vx + 2, loja + 18, 3, 14)
            ret(q, (84, 96, 108), vx + 10, loja + 17, 1, BASE - loja)
            acender((255, 220, 150), vx + 1, loja + 17, 9, 18)
            acender((255, 220, 150), vx + 11, loja + 17, 9, 18)
            acender(clarear(vitrines[i % 4], .35), vx, loja + 9, 21, 6)
        ret(q, concreto, vx + 21, loja + 7, 4, BASE - loja)
        ret(q, sombra, vx + 24, loja + 7, 1, BASE - loja)


def igreja(q, cx):
    """Igreja Presbiteriana da Boa Vista: branca, neogótica, com agulha alta."""
    claro, meio, sombra, fundo = (238, 238, 232), (212, 216, 218), (172, 182, 194), (126, 140, 158)
    vitral, chumbo = (74, 92, 124), (156, 170, 184)
    e, d = cx - 42, cx + 42
    pygame.draw.polygon(q, meio, [(e, BASE), (e, 136), (cx, 100), (d, 136), (d, BASE)])     # nave
    pygame.draw.polygon(q, sombra, [(cx, 100), (d, 136), (d, 140), (cx, 104)])
    pygame.draw.line(q, claro, (e, 135), (cx, 99), 2)
    pygame.draw.line(q, claro, (d, 135), (cx, 99), 1)
    ret(q, claro, e, 150, 84, 2)
    ret(q, sombra, e, 152, 84, 1)
    # torre central e agulha
    ret(q, meio, cx - 15, 84, 30, BASE - 84)
    ret(q, claro, cx - 15, 84, 3, BASE - 84)
    ret(q, sombra, cx + 11, 84, 4, BASE - 84)
    for i in range(52):
        m = 10 * (i + 1) / 52
        ret(q, claro if i % 9 else sombra, round(cx - m), 28 + i, max(1, round(m)), 1)
        ret(q, sombra if i % 9 else fundo, cx, 28 + i, max(1, round(m)), 1)
    ret(q, sombra, cx, 20, 1, 9)                                # cruz
    ret(q, sombra, cx - 2, 22, 5, 1)
    ret(q, claro, cx - 12, 78, 24, 8)
    ret(q, sombra, cx - 12, 84, 24, 1)
    ret(q, fundo, cx - 7, 79, 4, 5)
    ret(q, fundo, cx - 1, 79, 4, 5)
    ret(q, fundo, cx + 5, 79, 3, 5)
    for px, topo, base in ((cx - 15, 70, 86), (cx + 14, 70, 86), (e + 2, 116, 140), (d - 3, 116, 140)):
        for i in range(10):                                     # pináculos
            ret(q, claro, px - i // 5, topo + i, 1 + i // 5, 1)
            ret(q, sombra, px + 1, topo + i, 1 + i // 5, 1)
        ret(q, claro, px - 2, topo + 10, 2, base - topo - 10)
        ret(q, sombra, px, topo + 10, 3, base - topo - 10)
    for px in (e, d - 5):                                       # contrafortes
        ret(q, claro, px, 138, 2, BASE - 138)
        ret(q, meio, px + 2, 138, 2, BASE - 138)
        ret(q, sombra, px + 4, 138, 2, BASE - 138)
    # janela grande com vitral, janelas duplas e portal
    ogiva(q, claro, cx, 92, 22, 46)
    ogiva(q, fundo, cx, 94, 18, 43)
    ogiva(q, vitral, cx, 96, 16, 40)
    for dx in (-3, 2):
        ret(q, chumbo, cx + dx, 104, 1, 32)
    for y in (110, 118, 126):
        ret(q, chumbo, cx - 7, y, 14, 1)
    pygame.draw.circle(q, chumbo, (cx, 102), 3, 1)
    for i, (dx, cor) in enumerate(((-6, (220, 150, 90)), (-1, (118, 160, 200)), (4, (196, 104, 100)))):
        for y in (106, 112, 120, 128):
            acender(cor if (y // 2 + i) % 2 else LUZ, cx + dx - (dx == -6), y, 4, 5 if y > 106 else 3)
    for lado in (-1, 1):
        for dx in (24, 33):
            jx = cx + lado * dx
            ogiva(q, claro, jx, 158 - 34, 8, 26)
            ogiva(q, vitral, jx, 158 - 32, 5, 23)
            ret(q, chumbo, jx, 131, 1, 17)
            for y in (132, 138, 144):
                acender((244, 190, 110), jx - 2, y, 4, 4)
        ogiva(q, claro, cx + lado * 28, 160, 16, 38)
        ogiva(q, (122, 90, 76), cx + lado * 28, 163, 12, 35)
        ret(q, (88, 66, 64), cx + lado * 28, 168, 1, 30)
    pygame.draw.polygon(q, claro, [(cx - 15, 160), (cx, 142), (cx + 15, 160)])
    pygame.draw.polygon(q, meio, [(cx - 11, 160), (cx, 146), (cx + 11, 160)])
    ogiva(q, sombra, cx, 156, 20, 42)
    ogiva(q, (122, 90, 76), cx, 160, 15, 38)
    ret(q, (88, 66, 64), cx, 164, 1, 34)
    for px in (cx - 4, cx + 4):
        ret(q, (146, 112, 90), px, 170, 1, 28)
    banhos.append(((255, 226, 170), e, 100, 84, 98, 110))
    banhos.append(((255, 236, 196), cx - 13, 28, 26, 72, 90))


# ---------------------------------------------------------------- Fafire
def janela_corrida(q, x, y, largura, altura, sorteio, chance, folhas=5):
    """Uma baia de janelas: em cima, venezianas de alumínio; embaixo, vidro com caixilho branco."""
    meio = altura * 9 // 20
    ret(q, GELO, x, y, largura, meio)
    for j in range(1, meio, 2):
        ret(q, CINZA, x, y + j, largura, 1)
    ret(q, BRANCO, x, y + meio, largura, altura - meio)
    passo = (largura - 1) / folhas
    acesa = sorteio.random() < chance
    cor = sorteio.choice((LUZ, (255, 236, 178), LUZ_FRIA))
    for i in range(folhas):
        a, b = x + 1 + round(i * passo), x + round((i + 1) * passo)
        ret(q, VIDRO_ESCURO, a, y + meio + 1, b - a, altura - meio - 2)
        ret(q, VIDRO, a, y + meio + 1, b - a, 3)
        ret(q, VIDRO_CLARO, a, y + meio + 1, 1, altura - meio - 4)
        if acesa and sorteio.random() < .9:
            acender(cor, a, y + meio + 1, b - a, altura - meio - 2)
    if acesa:
        for j in range(0, meio, 2):                 # a luz também vaza pelas venezianas
            acender(misturar(cor, (150, 130, 90), .35), x, y + j, largura, 1)


def bloco_principal(q, x):
    """O bloco de frente: portaria com cobogó, letreiro e dois andares de janelas corridas."""
    baias, vao = 8, 37
    largura = baias * vao + 3
    topo, terreo = 78, 152
    s = random.Random(921)
    for i in range(6):                              # lanternins de telha que despontam na cobertura
        lx = x + 24 + i * 48
        pygame.draw.polygon(q, (142, 88, 74), [(lx, topo), (lx + 5, topo - 8), (lx + 10, topo)])
        pygame.draw.line(q, (112, 68, 66), (lx + 6, topo - 7), (lx + 10, topo))
        pygame.draw.line(q, (182, 120, 92), (lx + 1, topo - 1), (lx + 5, topo - 8))
    ret(q, LIMAO, x, topo, largura, terreo - topo)
    ret(q, LIMAO_CLARO, x, topo, largura, 2)
    ret(q, LIMAO_SOMBRA, x, topo + 8, largura, 1)
    for andar in (0, 1):
        y = topo + 9 + andar * 33
        ret(q, PETROLEO, x, y, largura, 2)
        ret(q, PETROLEO_CLARO, x, y, largura, 1)
        for i in range(baias):
            bx = x + 3 + i * vao
            janela_corrida(q, bx, y + 3, vao - 3, 20, s, .62)
            ret(q, LIMAO_SOMBRA, bx, y + 23, vao - 3, 1)
            ret(q, LIMAO_CLARO, bx, y + 24, vao - 3, 1)
    ret(q, PETROLEO, x, terreo - 1, largura, 3)
    ret(q, PETROLEO_CLARO, x, terreo - 1, largura, 1)
    for i in range(baias + 1):                      # pilares que saltam da fachada
        px = x + i * vao
        ret(q, PETROLEO, px, topo + 9, 3, terreo - topo - 7)
        ret(q, PETROLEO_CLARO, px, topo + 9, 1, terreo - topo - 7)
        ret(q, PETROLEO_SOMBRA, px + 2, topo + 9, 1, terreo - topo - 7)
    # térreo à esquerda: varanda com pilares redondos
    ret(q, (150, 178, 176), x, terreo + 2, largura, BASE - terreo)
    ret(q, (106, 134, 138), x, terreo + 2, 132, 5)
    for i in range(3):
        jx = x + 14 + i * 38
        ret(q, BRANCO, jx, terreo + 12, 22, 18)
        for k in range(5):
            ret(q, VIDRO, jx + 1 + k * 4 + k // 3, terreo + 13, 3, 16)
        ret(q, BRANCO, jx, terreo + 20, 22, 1)
        acender((255, 230, 158), jx + 1, terreo + 13, 20, 7)
    for i in range(5):
        cx = x + 1 + i * 31
        for k, cor in enumerate((PETROLEO_CLARO, (112, 162, 156), (92, 146, 142), (76, 128, 128), PETROLEO,
                                 PETROLEO_SOMBRA)):
            ret(q, cor, cx + k, terreo + 2, 1, BASE - terreo)
        ret(q, PETROLEO, cx - 1, terreo + 2, 8, 2)
    # portaria: laje avançada, letreiro azul e portões de cobogó branco
    p, pl = x + 134, 118
    ret(q, (188, 206, 200), p, terreo + 2, largura - 134, BASE - terreo)
    ret(q, LIMAO, p - 3, terreo - 7, pl + 6, 18)
    ret(q, LIMAO_CLARO, p - 3, terreo - 7, pl + 6, 1)
    ret(q, LIMAO_SOMBRA, p - 3, terreo + 9, pl + 6, 2)
    ret(q, (104, 126, 118), p - 3, terreo + 11, pl + 6, 2)
    for i in range(4):                              # luminárias no forro da laje
        ret(q, BRANCO, p + 10 + i * 28, terreo + 11, 9, 1)
        acender((255, 250, 220), p + 10 + i * 28, terreo + 11, 9, 1)
        banhos.append(((255, 244, 200), p + 6 + i * 28, terreo + 13, 17, 24, 70))
    ret(q, (118, 130, 146), p + 20, terreo - 14, 80, 21)
    ret(q, (150, 162, 174), p + 20, terreo - 14, 80, 1)
    ret(q, (92, 102, 120), p + 20, terreo + 6, 80, 1)
    arvore_da_fafire(q, p + 32, terreo - 4, 8)
    letreiro(q, "FAFIRE", p + 47, terreo - 12, AZUL_LOGO)
    letreiro(q, "FAFIRE", p + 46, terreo - 13, BRANCO)
    ret(q, AZUL_LOGO, p + 46, terreo + 3, 46, 1)
    banhos.append(((255, 255, 236), p + 20, terreo - 14, 80, 21, 235))
    for gx, gl in ((p + 6, 34), (p + 76, 34)):      # cobogó
        ret(q, (108, 128, 132), gx, terreo + 14, gl, BASE - terreo - 14)
        for cx in range(gx, gx + gl, 4):
            ret(q, BRANCO, cx, terreo + 14, 1, BASE - terreo)
        for cy in range(terreo + 14, BASE, 4):
            ret(q, BRANCO, gx, cy, gl, 1)
        for cx in range(gx, gx + gl, 4):
            for cy in range(terreo + 14, BASE, 4):
                q.set_at((cx + 2, cy + 2), GELO)
        ret(q, GELO, gx + gl // 2, terreo + 14, 2, BASE - terreo)
    ret(q, (76, 92, 104), p + 43, terreo + 14, 30, BASE - terreo)       # vão da entrada
    ret(q, (108, 128, 138), p + 45, terreo + 16, 12, 30)
    ret(q, (108, 128, 138), p + 59, terreo + 16, 12, 30)
    ret(q, (150, 168, 174), p + 46, terreo + 17, 2, 28)
    ret(q, (150, 168, 174), p + 60, terreo + 17, 2, 28)
    acender((255, 232, 164), p + 45, terreo + 16, 12, 30)
    acender((255, 232, 164), p + 59, terreo + 16, 12, 30)
    jx = p + pl + 5                                 # janela alta da secretaria
    ret(q, GELO, jx, terreo + 13, x + largura - jx - 4, 13)
    for k in range(jx + 1, x + largura - 8, 5):
        ret(q, VIDRO, k, terreo + 14, 4, 11)
        acender((255, 236, 178), k, terreo + 14, 4, 11)
    ret(q, BRANCO, jx, terreo + 19, x + largura - jx - 4, 1)
    # empena branca do lado direito
    fim = x + largura
    ret(q, BRANCO, fim, topo - 2, 6, BASE - topo + 2)
    ret(q, (204, 216, 214), fim + 3, topo - 2, 3, BASE - topo + 2)
    ret(q, PETROLEO, fim, topo - 3, 6, 2)
    banhos.append(((226, 255, 170), x, topo, largura, terreo - topo, 62))


def ala_de_tras(q, x, largura):
    """A ala mais recuada: três andares de janelas sobre pilotis e, na ponta, o volume prateado curvo."""
    topo, s = 96, random.Random(1940)
    ret(q, escurecer(LIMAO, .92), x, topo, largura, 74)
    ret(q, LIMAO_CLARO, x, topo, largura, 1)
    for a in range(3):
        y = topo + 6 + a * 23
        ret(q, PETROLEO, x, y + 14, largura, 3)
        ret(q, PETROLEO_CLARO, x, y + 14, largura, 1)
        for bx in range(x + 4, x + largura - 24, 30):
            ret(q, BRANCO, bx, y, 26, 12)
            acesa = s.random() < .55
            for k in range(6):
                ret(q, VIDRO_ESCURO, bx + 1 + k * 4 + k // 3, y + 1, 3, 10)
                ret(q, VIDRO, bx + 1 + k * 4 + k // 3, y + 1, 3, 4)
                if acesa:
                    acender((250, 226, 150), bx + 1 + k * 4 + k // 3, y + 1, 3, 10)
            ret(q, BRANCO, bx, y + 5, 26, 1)
    for px in range(x, x + largura, 30):
        ret(q, PETROLEO, px + 1, topo + 4, 2, 70)
        ret(q, PETROLEO_SOMBRA, px + 3, topo + 4, 1, 70)
    ret(q, PETROLEO, x, topo + 73, largura, 3)
    ret(q, (112, 140, 136), x, topo + 76, largura, BASE - topo - 76)
    ret(q, (178, 194, 180), x, topo + 84, largura, 20)          # muro claro lá atrás do vão
    for px in range(x + 6, x + largura, 30):
        ret(q, PETROLEO, px, topo + 76, 4, 30)
        ret(q, PETROLEO_CLARO, px, topo + 76, 1, 30)
    banhos.append(((255, 240, 190), x, topo + 76, largura, 26, 90))
    # volume curvo revestido de placas prateadas
    vx, vl = x - 40, 42
    tons = [(176, 188, 194), (198, 208, 212), (214, 222, 222), (204, 212, 214), (186, 196, 202), (164, 176, 186),
            (142, 154, 168)]
    for i in range(vl):
        ret(q, tons[min(6, i * 7 // vl)], vx + i, 86 + abs(i - vl // 2) // 9, 1, 86)
    for y in range(98, 172, 12):
        ret(q, (150, 162, 174), vx, y, vl, 1)
    for i in range(6, vl, 9):
        ret(q, (164, 176, 186), vx + i, 88, 1, 84)
    ret(q, PETROLEO_SOMBRA, vx + 4, 172, vl - 4, BASE - 172)
    ret(q, PETROLEO, vx + 8, 172, 5, BASE - 172)


def canteiro(q, x):
    """O canteiro da entrada, com o nome escrito em plantas brancas sobre folhagem vermelha."""
    ret(q, (146, 146, 142), x - 2, BASE - 17, 50, 19)
    ret(q, (186, 186, 176), x - 2, BASE - 17, 50, 1)
    ret(q, (136, 66, 62), x, BASE - 15, 46, 16)
    s = random.Random(5)
    for _ in range(90):
        q.set_at((x + s.randrange(46), BASE - 15 + s.randrange(15)), s.choice(((158, 82, 70), (112, 56, 60))))
    letreiro(q, "FAFIRE", x + 5, BASE - 15, (232, 232, 214))


# ---------------------------------------------------------------- Colégio de São José
VERDES = {"claro": (150, 200, 142), "meio": (128, 182, 124), "faixa": (54, 122, 80), "sombra": (92, 150, 102)}


def venezianas(q, x, y, largura, altura):
    """Janela branca de madeira, com duas folhas de veneziana."""
    ret(q, BRANCO, x, y, largura, altura)
    for j in range(2, altura - 1, 2):
        ret(q, CINZA, x + 1, y + j, largura - 2, 1)
    ret(q, (126, 142, 150), x + largura // 2, y, 1, altura)
    ret(q, BRANCO, x - 1, y + altura, largura + 2, 1)


def ala_antiga(q, x, largura):
    """A ala mais velha do terreno, com telhado de barro e venezianas brancas."""
    topo, s = 100, random.Random(1866)
    telha, telha_luz, telha_sombra = (196, 112, 78), (222, 144, 98), (152, 82, 68)
    for i in range(14):
        ret(q, telha, x - 3 + (13 - i) // 2, topo - 14 + i, largura + 3 - (13 - i) // 2, 1)
    for tx in range(x + 2, x + largura, 4):
        ret(q, telha_sombra, tx, topo - 12, 1, 12)
        ret(q, telha_luz, tx + 1, topo - 12, 1, 12)
    ret(q, telha_luz, x + 4, topo - 14, largura - 4, 1)
    ret(q, VERDES["faixa"], x - 3, topo, largura + 3, 3)
    ret(q, LIMAO, x, topo + 3, largura, BASE - topo - 3)
    ret(q, LIMAO_SOMBRA, x, topo + 3, largura, 2)
    ret(q, PETROLEO, x, BASE - 9, largura, 11)
    ret(q, LIMAO_CLARO, x, topo + 36, largura, 1)
    ret(q, LIMAO_SOMBRA, x, topo + 37, largura, 1)
    for i, px in enumerate(range(x, x + largura - 6, 24)):
        ret(q, LIMAO_CLARO, px, topo + 3, 2, BASE - topo - 12)
        ret(q, LIMAO_SOMBRA, px + 2, topo + 3, 1, BASE - topo - 12)
        for y, a in ((topo + 9, 22), (topo + 44, 26)):
            venezianas(q, px + 8, y, 11, a)
            if s.random() < .5:
                for j in range(1, a - 1, 2):
                    acender((250, 214, 130), px + 9, y + j, 9, 1)
    banhos.append(((226, 255, 170), x, topo + 3, largura, 86, 50))


def colegio(q, x):
    """Colégio de São José: art déco, com pilastras claras, faixas verde-escuras e platibanda escalonada."""
    c, m, f, sb = (VERDES[k] for k in ("claro", "meio", "faixa", "sombra"))
    brilho = clarear(c, .35)
    s = random.Random(19)
    for ax in (x, x + 176):
        topo = 64
        ret(q, c, ax, topo, 58, BASE - topo)
        ret(q, brilho, ax, topo, 58, 1)
        for i in range(3):
            jx = ax + 7 + i * 17
            ret(q, f, jx, topo + 4, 10, BASE - topo - 12)
            ret(q, escurecer(f, .85), jx, topo + 4, 1, BASE - topo - 12)
            ret(q, sb, jx + 10, topo + 4, 1, BASE - topo - 12)
            for a in range(3):
                y = topo + 14 + a * 40
                venezianas(q, jx, y, 10, 20)
                if s.random() < .5:
                    for j in range(1, 19, 2):
                        acender((250, 214, 130), jx + 1, y + j, 8, 1)
    # torreões que ladeiam o centro
    for tx in (x + 46, x + 168):
        ret(q, m, tx, 56, 20, BASE - 56)
        ret(q, brilho, tx, 56, 20, 1)
        ret(q, clarear(c, .25), tx, 56, 3, BASE - 56)
        ret(q, c, tx + 3, 56, 9, BASE - 56)
        ret(q, sb, tx + 17, 56, 3, BASE - 56)
        ret(q, m, tx + 4, 53, 12, 3)
        ret(q, brilho, tx + 4, 53, 12, 1)
    # centro recuado, letreiro, sacada e porta
    cx, cl = x + 66, 102
    ret(q, m, cx, 60, cl, BASE - 60)
    ret(q, brilho, cx, 60, cl, 1)
    for i in range(5):
        jx = cx + 8 + i * 19
        ret(q, f, jx, 63, 11, 20)
        venezianas(q, jx, 66, 11, 14)
        ret(q, f, jx, 100, 11, 16)
        venezianas(q, jx, 116, 11, 26)
        if i in (1, 2, 4):
            for j in range(1, 25, 2):
                acender((250, 214, 130), jx + 1, 116 + j, 9, 1)
    ret(q, sb, x + 58, 99, 118, 2)
    ret(q, BRANCO, x + 58, 83, 118, 15)
    ret(q, (150, 164, 178), x + 58, 98, 118, 1)
    letreiro(q, "COLÉGIO DE SÃO JOSÉ", x + 60, 83, (44, 72, 112))
    banhos.append(((255, 255, 240), x + 58, 83, 118, 15, 210))
    ret(q, clarear(c, .3), cx - 4, 151, cl + 8, 2)
    ret(q, c, cx - 4, 153, cl + 8, 4)
    ret(q, sb, cx - 4, 157, cl + 8, 2)
    ret(q, BRANCO, cx - 2, 144, cl + 4, 1)
    for gx in range(cx - 2, cx + cl + 3, 5):
        ret(q, BRANCO, gx, 144, 1, 7)
    ret(q, escurecer(m, .8), cx, 159, cl, BASE - 159)
    ret(q, (70, 88, 92), cx + 36, 162, 30, 36)
    for gx in range(cx + 36, cx + 67, 5):
        ret(q, (156, 170, 170), gx, 162, 1, 36)
    ret(q, (156, 170, 170), cx + 36, 171, 30, 1)
    acender((255, 226, 150), cx + 37, 163, 29, 8)
    for jx in (cx + 10, cx + 76):
        ret(q, (110, 76, 72), jx, 164, 16, 15)
        ret(q, (146, 108, 92), jx, 164, 16, 1)
        ret(q, (146, 108, 92), jx + 8, 164, 1, 15)
    ret(q, f, x, BASE - 7, 58, 9)
    ret(q, f, x + 176, BASE - 7, 58, 9)
    banhos.append(((236, 255, 214), x, 53, 234, 145, 56))


ESTATUA = (
    "......ll........",
    ".....lbbb.......",
    ".....lbbs..lb...",
    ".....lbbs..lbs..",
    ".....sbss..bbs..",
    "......ss..lbbs..",
    "...llbbbbllbbbs.",
    "..lbbbbbbbbbbbs.",
    "..lbbbbbbbbbbbs.",
    "..lbsbbbbllbbs..",
    "..lbslbbbbbbss..",
    "..lbsllbbbssbs..",
    "..lbbsllbsbbbs..",
    "...lbbsslbbbbs..",
    "...lbbblbbbsbs..",
    "...lbblbbbbsbs..",
    "...lbblbbbsbbs..",
    "...lbblbbbsbbs..",
    "...lbblbbsbbbs..",
    "...lbblbbsbbbs..",
    "...lbbblbsbbbs..",
    "...lbbblbsbbss..",
    "...lbbblbsbbss..",
    "...lbbblbsbbss..",
    "...lbbbbbsbbss..",
    "...lbbbbbbbbss..",
    "...ssssssssssss.",
)


def estatua(q, cx):
    """São José com o menino no colo, em bronze avermelhado, sobre pedestal de granito em degraus."""
    pedra, luz, sombra = (170, 164, 156), (198, 192, 180), (128, 122, 124)
    for dx, largura, topo in ((-14, 28, 178), (-10, 20, 156)):
        ret(q, pedra, cx + dx, topo, largura, BASE - topo)
        ret(q, luz, cx + dx, topo, largura, 1)
        ret(q, luz, cx + dx, topo, 2, BASE - topo)
        ret(q, sombra, cx + dx + largura - 4, topo, 4, BASE - topo)
    ret(q, luz, cx - 4, 158, 8, BASE - 158)
    ret(q, sombra, cx + 4, 158, 1, BASE - 158)
    tons = {"b": (156, 90, 66), "l": (190, 122, 86), "s": (114, 64, 56)}
    for j, linha in enumerate(ESTATUA):
        for i, letra in enumerate(linha):
            if letra != ".":
                q.set_at((cx - 8 + i, 156 - len(ESTATUA) + j), tons[letra])
    banhos.append(((255, 226, 170), cx - 14, 128, 28, 70, 120))


def globos(q, x):
    """Poste branco do pátio, com dois globos."""
    ret(q, GELO, x, 150, 2, BASE - 150)
    ret(q, CINZA, x + 1, 150, 1, BASE - 150)
    pygame.draw.arc(q, GELO, (x - 12, 143, 13, 14), .2, math.pi)
    pygame.draw.arc(q, GELO, (x + 1, 143, 13, 14), 0, math.pi - .2)
    for gx in (x - 12, x + 13):
        pygame.draw.circle(q, BRANCO, (gx, 153), 4)
        ret(q, CINZA, gx - 3, 155, 7, 1)
        ret(q, CINZA, gx - 2, 156, 5, 1)
        for dx, dy, l, a in ((-2, -4, 5, 9), (-4, -2, 9, 5), (-3, -3, 7, 7)):
            acender((255, 244, 200), gx + dx, 153 + dy, l, a)


def portao(q, x):
    """O portão antigo da rua: pilares de pedra com urnas, volutas e arco de ferro branco."""
    ferro, sombra = (226, 228, 214), (164, 172, 166)
    for px in (x, x + 66):
        pedra, luz, escura = (182, 170, 156), (208, 198, 178), (136, 126, 124)
        ret(q, pedra, px, 154, 16, BASE - 154)
        ret(q, luz, px, 154, 2, BASE - 154)
        ret(q, luz, px + 5, 157, 6, BASE - 157)
        ret(q, escura, px + 11, 157, 1, BASE - 157)
        ret(q, escura, px + 14, 154, 2, BASE - 154)
        ret(q, luz, px - 2, 150, 20, 2)
        ret(q, escura, px - 2, 152, 20, 2)
        ret(q, pedra, px + 6, 146, 4, 4)            # urna
        pygame.draw.ellipse(q, pedra, (px + 2, 137, 12, 9))
        ret(q, luz, px + 4, 139, 3, 3)
        ret(q, escura, px + 11, 140, 2, 4)
        ret(q, luz, px + 3, 136, 10, 1)
        ret(q, pedra, px + 6, 133, 4, 3)
    e, d, meio = x + 16, x + 66, x + 41
    for dy in (0, 5):                               # arco duplo com argolas
        pygame.draw.arc(q, ferro, (e - 3, 128 + dy, 56, 46 - dy), .28, math.pi - .28)
    for i in range(9):
        a = math.pi * (.12 + .76 * i / 8)
        q.set_at((round(meio + 26 * math.cos(a)), round(151 - 21 * math.sin(a))), ferro)
    for gx in range(e, d + 1, 5):
        alto = 158 - int(9 * math.sin(math.pi * (gx - e) / (d - e)))
        ret(q, ferro, gx, alto, 1, BASE - alto)
    for y in (162, 167, 193):
        ret(q, ferro, e, y, d - e, 1)
    for gx in range(e + 3, d - 3, 8):               # volutas
        pygame.draw.circle(q, sombra, (gx + 2, 156 - int(9 * math.sin(math.pi * (gx - e) / (d - e)))), 3, 1)
    ret(q, ferro, meio, 143, 1, BASE - 143)
    ret(q, sombra, meio + 1, 150, 1, BASE - 150)


# ---------------------------------------------------------------- estação de BRT
def estacao(q, x, largura):
    """Estação Soledade: caixa metálica com ripas amarelas, vidro e cobertura inclinada."""
    metal, luz, sombra = (150, 158, 168), (194, 202, 206), (106, 114, 128)
    ret(q, sombra, x, 184, largura, 16)             # plataforma
    ret(q, (178, 178, 172), x, 184, largura, 2)
    ret(q, (214, 180, 78), x, 186, largura, 1)
    ret(q, (86, 98, 112), x + 6, 146, largura - 12, 38)
    for i, px in enumerate(range(x + 6, x + largura - 20, 26)):
        larg = min(26, x + largura - 6 - px)
        if i % 2:
            ret(q, (106, 132, 144), px, 150, 26, 34)                    # vidro
            ret(q, (142, 166, 172), px + 3, 152, 2, 28)
            acender((176, 196, 186), px + 1, 151, 24, 32)
            acender((206, 220, 200), px + 1, 151, 24, 7)
            acender((150, 170, 168), px + 13, 151, 1, 32)
        else:
            ret(q, (196, 152, 62), px, 150, larg, 34)                   # ripas amarelas
            for y in range(150, 184, 3):
                ret(q, (226, 186, 88), px, y, larg, 1)
            for y in range(151, 184, 3):
                acender((255, 214, 120), px, y, larg, 1)
        ret(q, metal, px, 146, 2, 38)
    ret(q, metal, x + 4, 141, largura - 8, 8)
    ret(q, sombra, x + 4, 148, largura - 8, 1)
    for i in range(largura + 4):                    # cobertura, que sobe em direção à avenida
        y = 137 - i // 17
        ret(q, metal, x - 2 + i, y, 1, 141 - y)
        ret(q, luz, x - 2 + i, y, 1, 2)
    ret(q, sombra, x - 2, 141, largura + 4, 1)
    ret(q, (44, 74, 126), x + 30, 138, 60, 12)
    ret(q, (84, 116, 164), x + 30, 138, 60, 1)
    letreiro(q, "SOLEDADE", x + 36, 136, BRANCO)
    banhos.append(((220, 236, 255), x + 30, 138, 60, 12, 220))


def sobradinho(q, x, largura, topo):
    """Casa baixa do fim da avenida, atrás da estação, com loja no térreo."""
    parede, luz, sombra = (216, 156, 116), (236, 188, 146), (176, 118, 98)
    ret(q, parede, x, topo, largura, BASE - topo)
    ret(q, luz, x - 1, topo, largura + 2, 2)
    ret(q, sombra, x, topo + 7, largura, 1)
    ret(q, luz, x, topo + 2, 2, BASE - topo)
    ret(q, sombra, x + largura - 3, topo + 2, 3, BASE - topo)
    for jx in range(x + 8, x + largura - 12, 21):
        ret(q, BRANCO, jx - 1, topo + 12, 13, 21)
        ret(q, VIDRO, jx, topo + 13, 11, 19)
        ret(q, VIDRO_CLARO, jx, topo + 13, 2, 17)
        ret(q, BRANCO, jx + 5, topo + 13, 1, 19)
        ret(q, BRANCO, jx, topo + 20, 11, 1)
        ret(q, sombra, jx - 1, topo + 33, 13, 1)
    acender(LUZ, x + 8, topo + 13, 11, 19)


# ---------------------------------------------------------------- montagem
def pintar():
    """Pinta o fundo e anota o que acende."""
    luzes.clear()
    banhos.clear()
    q = tela(LARGURA_FUNDO, ALTURA_FUNDO)
    edificio_da_avenida(q, 0, 104, 14)
    igreja(q, 164)
    arvore(q, 222, 48, 27, 24, 4)
    ala_de_tras(q, 278, 134)
    bloco_principal(q, 408)
    ala_antiga(q, 713, 104)
    colegio(q, 808)
    sobradinho(q, 1156, 84, 100)
    arvore(q, 1104, 62, 38, 27, 11)
    # jardins e coisas na frente dos prédios
    arvore(q, 330, 50, 36, 28, 21)
    for x, altura in ((392, 158), (433, 166), (474, 156)):
        palmeira(q, x, altura, 27, grossura=4)
    arvore(q, 748, 44, 24, 19, 33, flores=(206, 96, 72))
    cerca_viva(q, 250, 126, 13, 2)
    cerca_viva(q, 384, 104, 11, 6)
    canteiro(q, 490)
    cerca_viva(q, 664, 92, 11, 9)
    palmeira(q, 832, 142, 28, grossura=5)
    estatua(q, 864)
    globos(q, 906)
    cerca_viva(q, 806, 42, 9, 14, None)
    cerca_viva(q, 882, 50, 9, 15, None)
    portao(q, 978)
    cerca_viva(q, 1062, 76, 14, 17)
    estacao(q, 1142, 132)
    return q


def fundo():
    return pintar()


def luzes_fundo():
    dia = pintar()
    q = tela(LARGURA_FUNDO, ALTURA_FUNDO)
    for cor, x, y, largura, altura, forca in banhos:        # parede banhada de luz: a própria cor, mais viva
        for j in range(y, min(ALTURA_FUNDO, y + altura)):
            for i in range(x, min(LARGURA_FUNDO, x + largura)):
                c = dia.get_at((i, j))
                if c[3] and q.get_at((i, j))[3] < forca:
                    t = misturar(c[:3], tuple(a * b // 255 for a, b in zip(c[:3], cor)), .6)
                    q.set_at((i, j), (*t, forca))
    # só acende o que continua à vista: árvores e estátua tapam as janelas que estão atrás
    vista = {}
    for cor, x, y, largura, altura in luzes:
        for j in range(y, y + altura):
            for i in range(x, x + largura):
                if 0 <= i < LARGURA_FUNDO and 0 <= j < ALTURA_FUNDO:
                    vista[i, j] = cor
    planta = {c for tom in FOLHAS for c in [tuple(tom)]} | {
        (112, 88, 74), (84, 66, 62), (140, 114, 92), (164, 156, 146), (196, 188, 172), (126, 118, 118),
        (138, 130, 126), (92, 150, 74), (128, 180, 90), (62, 116, 66), (134, 184, 90), (50, 112, 68),
        (156, 90, 66), (190, 122, 86), (114, 64, 56), (170, 164, 156), (198, 192, 180), (128, 122, 124),
        (206, 96, 72), (214, 92, 66)}
    for (i, j), cor in vista.items():
        if tuple(dia.get_at((i, j)))[:3] not in planta:
            q.set_at((i, j), cor)
    return q


# ---------------------------------------------------------------- lá atrás
def pintar_longe(so_luzes):
    """A linha de prédios altos da Boa Vista, azulada pela distância."""
    q, s = tela(LARGURA_LONGE, 176), random.Random(50060)
    ar = (176, 196, 220)
    predios = []
    for camada, quantos, alto, mistura in ((0, 24, (92, 168), .74), (1, 26, (56, 118), .58)):
        for i in range(quantos):
            predios.append((camada, int(i * LARGURA_LONGE / quantos) + s.randint(-8, 8), s.randint(26, 46),
                            s.randint(*alto), mistura, s.randrange(4),
                            s.choice(((206, 180, 160), (190, 190, 196), (214, 204, 186), (176, 150, 140),
                                      (160, 176, 176)))))
    for camada, x0, largura, altura, mistura, tipo, cor in predios:
        cor = misturar(cor, ar, mistura)
        luz, sombra, janela = clarear(cor, .22), escurecer(cor, .93), escurecer(cor, .84)
        topo = 176 - altura
        for x in (x0 - LARGURA_LONGE, x0, x0 + LARGURA_LONGE):          # emenda: sai de um lado, entra do outro
            if x + largura < 0 or x > LARGURA_LONGE:
                continue
            sorte = random.Random(x0 * 7 + camada)
            if not so_luzes:
                ret(q, cor, x, topo, largura, altura)
                ret(q, luz, x, topo, 2, altura)
                ret(q, sombra, x + largura - 5, topo, 5, altura)
                ret(q, sombra, x + largura // 3, topo - 6, largura // 3, 6)
                ret(q, luz, x, topo, largura, 1)
            else:
                ret(q, (0, 0, 0, 0), x, topo - 6, largura, altura + 6)
            for y in range(topo + 6, 172, 6):
                if tipo == 0 and not so_luzes:                          # faixas corridas
                    ret(q, janela, x + 3, y, largura - 9, 3)
                    continue
                for jx in range(x + 4, x + largura - 8, 5 if tipo != 3 else 7):
                    acesa = sorte.random() < .2
                    if so_luzes and acesa:
                        ret(q, sorte.choice(((228, 200, 134), (206, 194, 152), (188, 206, 206))), jx, y, 2, 3)
                    elif not so_luzes:
                        ret(q, janela, jx, y, 2 if tipo != 3 else 4, 3)
    return q


def longe():
    return pintar_longe(False)


def luzes_longe():
    return pintar_longe(True)


# ---------------------------------------------------------------- calçada da avenida
def piso():
    """Bloquetes de concreto com a faixa cor de vinho da reforma de 2020 e o meio-fio amarelo."""
    largura = 128
    q, s = tela(largura, 46), random.Random(2020)
    cinza, vinho = (182, 182, 184), (168, 104, 104)
    ret(q, (228, 226, 218), 0, 0, largura, 1)
    ret(q, (206, 204, 200), 0, 1, largura, 1)
    for fiada, y in enumerate((2, 5, 8)):
        for i in range(16):
            x = i * 8 + (4 if fiada % 2 else 0)
            cor = vinho if 80 <= x % largura < 112 else cinza
            cor = clarear(cor, s.choice((0, .06, .12))) if s.random() < .6 else escurecer(cor, .94)
            for k in range(8):
                px = (x + k) % largura
                ret(q, clarear(cor, .16) if k < 7 else escurecer(cor, .72), px, y, 1, 1)
                ret(q, cor if k < 7 else escurecer(cor, .72), px, y + 1, 1, 1)
                ret(q, escurecer(cor, .72), px, y + 2, 1, 1)
    ret(q, (232, 192, 84), 0, 11, largura, 1)           # meio-fio pintado
    ret(q, (212, 168, 66), 0, 12, largura, 3)
    ret(q, (160, 120, 58), 0, 15, largura, 1)
    for x in range(15, largura, 32):
        ret(q, (160, 120, 58), x, 11, 1, 5)
    for x, c in ((37, 7), (71, 5), (100, 8)):           # tinta gasta
        ret(q, (176, 170, 160), x, 13, c, 1)
        ret(q, (190, 184, 172), x + 1, 12, c - 3, 1)
    degrade(q, (0, 16, largura, 30), (132, 116, 110), (88, 74, 82), 4)
    ret(q, (84, 74, 82), 0, 16, largura, 2)
    for _ in range(46):                                 # brita e pedras
        x, y, c = s.randrange(largura - 5), s.randrange(20, 43), s.randint(2, 4)
        tom = s.choice(((152, 138, 128), (112, 98, 98), (170, 156, 142)))
        ret(q, tom, x, y, c, 2)
        ret(q, clarear(tom, .2), x, y, c - 1, 1)
        ret(q, (76, 64, 74), x, y + 2, c, 1)
    ret(q, (112, 126, 134), 0, 33, largura, 5)          # cano da rede de água
    ret(q, (152, 166, 170), 0, 34, largura, 1)
    ret(q, (78, 88, 100), 0, 37, largura, 1)
    for x in (26, 90):
        ret(q, (130, 144, 150), x, 32, 5, 7)
        ret(q, (84, 96, 106), x + 4, 32, 1, 7)
    blocos = []
    for i in range(largura // 16):
        b = tela(16, 46)
        b.blit(q, (0, 0), (i * 16, 0, 16, 46))
        blocos.append(b)
    return blocos + [ponta_quebrada(blocos[0])]


# ---------------------------------------------------------------- enfeites
def livros():
    """Pilha gigante de livros com o capelo de formatura em cima."""
    q = tela(48, 52)
    pilha = (((58, 96, 160), 4, 35), ((178, 74, 70), 8, 32), ((52, 132, 86), 3, 36), ((214, 164, 74), 9, 30))
    for i, (cor, x, largura) in enumerate(pilha):
        y = 43 - i * 8
        ret(q, cor, x, y, largura, 8)
        ret(q, clarear(cor, .3), x, y, largura, 1)
        ret(q, escurecer(cor, .7), x, y + 7, largura, 1)
        ret(q, (240, 232, 208), x + largura - 5, y + 2, 5, 4)
        ret(q, (202, 188, 164), x + largura - 5, y + 4, 5, 1)
        ret(q, (240, 210, 120) if i != 3 else (130, 78, 62), x + 5, y + 1, 2, 6)
        ret(q, clarear(cor, .55), x + 11, y + 3, 9, 1)
        ret(q, clarear(cor, .35), x + 11, y + 5, 6, 1)
    ret(q, (42, 52, 82), 16, 11, 17, 8)
    ret(q, (60, 74, 108), 16, 12, 4, 7)
    pygame.draw.polygon(q, (50, 62, 96), [(5, 8), (24, 2), (43, 8), (24, 15)])
    pygame.draw.lines(q, (92, 110, 150), False, [(5, 8), (24, 2), (43, 8)])
    pygame.draw.line(q, (232, 186, 82), (24, 8), (39, 9))
    ret(q, (232, 186, 82), 39, 9, 1, 6)
    ret(q, (250, 216, 126), 38, 15, 3, 4)
    return contornar(q)


def parada():
    """Parada de ônibus da reforma da avenida: aço escuro, vidro e banco de madeira."""
    q = tela(74, 60)
    aco, luz = (72, 78, 92), (120, 130, 144)
    pygame.draw.polygon(q, aco, [(2, 6), (71, 2), (71, 7), (2, 11)])
    pygame.draw.line(q, luz, (2, 6), (71, 2))
    ret(q, (44, 82, 142), 5, 11, 26, 7)
    ret(q, (240, 244, 240), 7, 12, 7, 5)                # desenho de ônibus na placa
    ret(q, (44, 82, 142), 8, 13, 5, 2)
    ret(q, (240, 244, 240), 17, 13, 11, 1)
    ret(q, (240, 244, 240), 17, 15, 8, 1)
    for x in (8, 35, 62):
        ret(q, aco, x, 10, 3, 49)
        ret(q, luz, x, 10, 1, 49)
    for x, largura in ((11, 24), (38, 24)):
        ret(q, luz, x, 20, largura, 1)
        ret(q, luz, x, 52, largura, 1)
    for y, cor in ((40, (178, 108, 74)), (43, (150, 86, 64))):
        ret(q, cor, 13, y, 47, 2)
        ret(q, clarear(cor, .25), 13, y, 47, 1)
    for x in (18, 53):
        ret(q, aco, x, 45, 2, 14)
    q = contornar(q)
    for x in (13, 40):                                  # reflexos no vidro, que deixa ver o fundo
        for k in range(6):
            ret(q, (186, 206, 214), x + 4 + k, 35 - k * 2, 1, 2)
            ret(q, (186, 206, 214), x + 8 + k, 36 - k * 2, 1, 2)
    return q


def floreira():
    """Floreira de ripas de madeira das esquinas da avenida, com crótons e trapoeraba-roxa."""
    q, s = tela(42, 42), random.Random(6)
    for i in range(60):
        x, y = s.randint(4, 36), s.randint(18, 24)
        ret(q, s.choice(((104, 62, 112), (128, 78, 132), (80, 50, 94), (76, 122, 78))), x, y, 2, 2)
    for x0, alto in ((12, 15), (21, 18), (30, 14)):
        for a in (150, 125, 100, 80, 55, 30):
            r = math.radians(a)
            ponta = (x0 + alto * .55 * math.cos(r), 20 - alto * math.sin(r))
            cor = s.choice(((196, 92, 62), (214, 138, 66), (88, 146, 76), (164, 70, 66)))
            pygame.draw.line(q, cor, (x0, 20), ponta, 2)
            q.set_at((int(ponta[0]), int(ponta[1])), clarear(cor, .4))
    ret(q, (62, 62, 76), 2, 24, 38, 17)
    for x in range(4, 38, 5):
        ret(q, (164, 104, 72), x, 25, 4, 14)
        ret(q, (194, 134, 94), x, 25, 1, 14)
        ret(q, (124, 76, 60), x + 3, 25, 1, 14)
    ret(q, (98, 100, 114), 2, 24, 38, 1)
    return contornar(q)


def totem():
    """A placa alta do jardim, com a árvore da faculdade."""
    q = tela(52, 84)
    for x in (23,):
        ret(q, (86, 96, 108), x, 44, 6, 39)
        ret(q, (130, 142, 150), x, 44, 2, 39)
    ret(q, (62, 72, 86), 18, 79, 16, 4)
    ret(q, (238, 242, 238), 3, 2, 46, 44)
    ret(q, (204, 214, 216), 46, 2, 3, 44)
    ret(q, (44, 82, 142), 3, 2, 46, 5)
    arvore_da_fafire(q, 26, 18, 10)
    letreiro(q, "FAFIRE", 8, 26, AZUL_LOGO)
    for x in range(46):                                 # ondas azul e verde do rodapé
        a = 42 + round(1.5 * math.sin(x * .28))
        ret(q, (44, 82, 142), 3 + x, a - 1, 1, 47 - a)
        ret(q, VERDE_LOGO, 3 + x, a + 1, 1, 45 - a)
    return contornar(q)


def enfeites():
    return [livros(), parada(), totem(), floreira()]


# ---------------------------------------------------------------- poste
def poste():
    """Poste de braço duplo e lâmpadas de LED do canteiro central da avenida."""
    q = tela(28, 112)
    claro, meio, sombra = (188, 198, 204), (146, 158, 168), (104, 114, 128)
    ret(q, meio, 12, 26, 4, 84)
    ret(q, claro, 12, 26, 1, 84)
    ret(q, sombra, 15, 26, 1, 84)
    for i in range(12):                                 # braços que se abrem em curva
        t = i / 11
        dx, y = round(7 * t * t), round(27 - 20 * t)
        ret(q, claro, 12 - dx, y, 2, 2)
        ret(q, sombra, 14 + dx, y, 2, 2)
    ret(q, claro, 3, 6, 5, 2)
    ret(q, sombra, 20, 6, 5, 2)
    for x in (1, 19):
        ret(q, meio, x, 7, 8, 2)
        ret(q, (255, 244, 204), x + 1, 9, 6, 1)
    ret(q, sombra, 11, 62, 6, 2)
    ret(q, meio, 10, 100, 8, 11)
    ret(q, claro, 10, 100, 1, 11)
    ret(q, claro, 10, 100, 8, 1)
    ret(q, sombra, 17, 100, 1, 11)
    return contornar(q)
