"""Shopping Recife, em Boa Viagem, na Rua Padre Carapuceiro.

Da esquerda para a direita, no fundo:
  1. a entrada do estacionamento, com o grande painel em preto e branco do artista Derlon;
  2. a entrada da quinta etapa: volume branco, pele de vidro, marquise comprida e o paredão de ripas;
  3. o Parque Gourmet: marquise em onda, torres de vidro com grade bronze e brises cor de terra;
  4. o edifício-garagem e, na frente dele, o Parque das Esculturas.
Lá atrás ficam os prédios altos de Boa Viagem e os empresariais da rua.
"""
import math
import random
from functools import lru_cache

import pygame

from .comum import (ALTURA_FUNDO, CORES, LARGURA_FUNDO, LARGURA_LONGE, clarear, contornar, escurecer,
                    letreiro, misturar, ponta_quebrada, ret, tela)

CHAO = 190              # linha em que os prédios encostam no chão, dentro do fundo

BRANCO = (236, 233, 226)
SOMBRA = (206, 204, 206)
CINZA = (170, 170, 180)
CREME = (222, 204, 170)
AREIA = (196, 172, 134)
CAQUI = (152, 136, 116)
RIPA = (78, 57, 54)
RIPA_CLARA = (100, 76, 70)
RIPA_ESCURA = (56, 41, 44)
VIDRO = (84, 142, 160)
VIDRO_CLARO = (128, 182, 194)
VIDRO_ESCURO = (58, 106, 128)
FUME = (66, 78, 100)            # vidro escuro das torres do Parque Gourmet
FUME_CLARO = (96, 114, 140)
BRONZE = (200, 172, 124)
TERRA = (178, 104, 74)
TERRA_CLARA = (204, 132, 94)
TERRA_ESCURA = (124, 70, 58)
VERMELHO = (212, 52, 62)
ASFALTO = (128, 128, 142)
GRAMA = (112, 170, 88)
AMARELO_GUIA = (216, 178, 92)
LUZ_QUENTE = (255, 222, 140)
LUZ_BRANCA = (255, 246, 216)
FITAS = [(206, 66, 70), (232, 196, 82), (84, 160, 98), (84, 128, 204), (214, 114, 164)]


class Quadro:
    """O desenho de dia e, junto, a folha do que acende à noite."""

    def __init__(self, largura, altura):
        self.dia, self.luz = tela(largura, altura), tela(largura, altura)

    def ret(self, cor, *area):
        """Pinta de dia e apaga as luzes que ficaram atrás."""
        ret(self.dia, cor, *area)
        self.luz.fill((0, 0, 0, 0), area)

    def acender(self, cor, *area):
        self.luz.fill(cor, area)

    def poligono(self, cor, pontos):
        camada = tela(*self.dia.get_size())
        pygame.draw.polygon(camada, cor, pontos)
        self.colar(camada, 0, 0)

    def colar(self, camada, x, y):
        """Põe um desenho pronto na frente de tudo. Dá a volta na emenda."""
        mascara = pygame.mask.from_surface(camada)
        largura = self.dia.get_width()
        for volta in (-largura, 0, largura):
            if x + volta < largura and x + volta + camada.get_width() > 0:
                self.dia.blit(camada, (x + volta, y))
                mascara.to_surface(self.luz, setcolor=(0, 0, 0, 0), unsetcolor=None,
                                   dest=(x + volta, y))


# ---------------------------------------------------------------- plantas
def palmeira(altura, semente, tamanho=24):
    """Palmeira do jardim: tronco cinza anelado, palmito verde e folhas cheias. Pé no meio da base."""
    sorteio = random.Random(semente)
    q = tela(2 * tamanho + 12, altura + tamanho)
    meio, base = tamanho + 6, altura + tamanho
    curva = sorteio.choice((-3, -2, 2, 3))
    for y in range(altura):
        t = y / altura
        x = meio + round(curva * t * t)
        grosso = 4 if t < .12 else 3
        ret(q, (158, 146, 134), x - 1, base - y - 1, grosso, 1)
        ret(q, (190, 180, 164), x - 1, base - y - 1, 1, 1)
        ret(q, (120, 108, 106), x + grosso - 2, base - y - 1, 1, 1)
        if y % 5 == 2:
            ret(q, (128, 116, 110), x - 1, base - y - 1, grosso, 1)
        if t > .86:
            ret(q, (104, 158, 88), x - 1, base - y - 1, 2, 1)
            ret(q, (70, 118, 74), x + 1, base - y - 1, 1, 1)
    cx, cy = meio + curva, tamanho
    tons = ((48, 104, 72), (66, 134, 80), (98, 166, 90), (150, 198, 108))
    folhas = [(172, 1.0, 0), (8, 1.0, 0), (205, .78, 0), (-25, .78, 0), (150, 1.0, 1), (30, 1.0, 1),
              (122, .92, 1), (58, .92, 1), (92, .8, 2)]
    for angulo, comprimento, tom in folhas:
        a = math.radians(angulo + sorteio.randint(-6, 6))
        passos = int(tamanho * comprimento)
        for i in range(2, passos):
            t = i / passos
            x = cx + i * math.cos(a)
            y = cy - i * math.sin(a) * .9 + 13 * t * t
            franja = round(6 * math.sin(math.pi * min(1, t * .85 + .12)))
            lado = -1 if math.cos(a) < 0 else 1
            for k in range(franja):
                px, py = round(x + lado * k * .45), round(y + k)
                if 0 <= px < q.get_width() and 0 <= py < q.get_height() and (i + k) % 4 != 3:
                    q.set_at((px, py), tons[tom if k > 1 else tom + 1])
            if 0 <= round(x) < q.get_width() and round(y) >= 0:
                q.set_at((round(x), round(y)), tons[min(3, tom + 1 + (t < .7))])
    return q


def folhagem(q, cachos, semente, tons=None):
    """Copa feita de cachos de folhas: sombra embaixo, luz em cima e à esquerda."""
    sorteio = random.Random(semente)
    tons = tons or ((52, 98, 68), (72, 128, 74), (98, 156, 80), (142, 186, 96))
    for x, y, r in cachos:
        pygame.draw.ellipse(q, tons[0], (x - r, y - r * .72, 2 * r, r * 1.5))
    for x, y, r in cachos:
        pygame.draw.ellipse(q, tons[1], (x - r, y - r * .8, 2 * r - 3, r * 1.25))
        pygame.draw.ellipse(q, tons[2], (x - r * .8, y - r * .75, r * 1.2, r * .75))
        for _ in range(int(r * r * .42)):               # folhas soltas, que quebram a borda redonda
            a, d = sorteio.uniform(0, 2 * math.pi), sorteio.uniform(.25, 1.12) * r
            px, py = round(x + d * math.cos(a)), round(y + d * .76 * math.sin(a))
            claro = -math.cos(a) * .5 - math.sin(a) + sorteio.uniform(-.7, .7)
            tom = tons[3] if claro > .95 else tons[2] if claro > .3 else tons[1] if claro > -.5 else tons[0]
            ret(q, tom, px, py, 2, 1)


def arvore(largura, altura, semente):
    """Árvore antiga do estacionamento, de copa larga e galhos abertos."""
    sorteio = random.Random(semente)
    q = tela(largura, altura)
    meio, copa = largura // 2, int(altura * .42)
    casca, claro, escuro = (112, 90, 82), (142, 118, 102), (82, 66, 68)
    for lado in (-1, 1):
        pygame.draw.line(q, escuro, (meio, int(altura * .72)), (meio + lado * largura // 4, copa), 3)
        pygame.draw.line(q, casca, (meio - 1, int(altura * .72)), (meio + lado * largura // 4 - 1, copa), 2)
    for y in range(copa, altura):
        t = (y - copa) / (altura - copa)
        meia = 2 + round(1.5 * t) + (2 if y > altura - 4 else 0)
        x = meio + round(1.6 * math.sin(t * 5))
        ret(q, casca, x - meia, y, 2 * meia + 1, 1)
        ret(q, claro, x - meia, y, 1 + (y % 5 < 2), 1)
        ret(q, escuro, x + meia - 1, y, 2, 1)
    cachos = []
    for i in range(9):
        a = math.pi * (i + .5) / 9
        cachos.append((meio - (largura / 2 - 13) * math.cos(a), copa + 3 - (copa - 13) * math.sin(a) * .95,
                       sorteio.randint(9, 13)))
    cachos += [(meio - 12, copa - 6, 14), (meio + 12, copa - 5, 14), (meio, copa * .55, 15)]
    folhagem(q, cachos, semente)
    return q


def arvorezinha(altura, semente):
    """Muda alta e fina, recém-plantada na praça do Parque Gourmet."""
    sorteio = random.Random(semente)
    q = tela(30, altura)
    for y in range(12, altura):
        q.set_at((15 + (y // 14) % 2, y), (146, 122, 100))
    for lado, y in ((-1, 24), (1, 20), (-1, 16)):
        pygame.draw.line(q, (128, 106, 92), (15, y + 6), (15 + lado * 7, y - 4))
    cachos = [(15 + dx, y + sorteio.randint(-1, 1), r)
              for dx, y, r in ((-7, 21, 6), (7, 18, 6), (-5, 13, 6), (4, 25, 5), (5, 11, 6), (0, 17, 7), (0, 8, 6))]
    folhagem(q, cachos, semente, ((74, 122, 74), (100, 152, 80), (134, 180, 92), (176, 208, 116)))
    return q


def canteiro(quadro, x, largura, base, semente, flores=True, alto=9):
    """Forração de jardim com folhas em leque e, no meio, ixoras vermelhas."""
    sorteio = random.Random(semente)
    q = tela(largura, alto + 6)
    fundo = alto + 6
    for i in range(largura):
        ponta = min(i, largura - 1 - i, 6) / 6
        topo = fundo - round((alto - 2 + 1.6 * math.sin(i * .5) + 1.2 * math.sin(i * .23)) * ponta ** .5)
        ret(q, (62, 116, 72), i, topo, 1, fundo - topo)
        ret(q, (88, 148, 82), i, topo, 1, 2)
    for i in range(3, largura - 3, 5):                  # folhas compridas
        y = fundo - sorteio.randint(2, max(3, alto - 3))
        for lado in (-1, 1):
            cor = (142, 186, 104) if lado < 0 else (104, 160, 88)
            pygame.draw.line(q, cor, (i, y), (i + lado * 3, max(0, y - 4)))
    if flores:
        for i in range(5, largura - 5, 9):
            i += sorteio.randint(-2, 2)
            y = fundo - alto + sorteio.randint(1, 3)
            ret(q, (176, 72, 78), i, y, 4, 2)
            ret(q, (208, 104, 98), i, y - 1, 2, 2)
    quadro.colar(q, x, base - fundo)


# ---------------------------------------------------------------- a marca
def hexagono(cx, cy, r):
    return [(cx, cy - r), (cx + r * .87, cy - r * .5), (cx + r * .87, cy + r * .5), (cx, cy + r),
            (cx - r * .87, cy + r * .5), (cx - r * .87, cy - r * .5)]


def marca(q, cx, cy, r):
    """O hexágono vermelho com o cubo branco dentro, em caixa, com a lateral mais escura."""
    pygame.draw.polygon(q, (142, 34, 52), [(x + 2, y + 1) for x, y in hexagono(cx, cy, r)])
    pygame.draw.polygon(q, VERMELHO, hexagono(cx, cy, r))
    pygame.draw.lines(q, (236, 100, 104), False, [hexagono(cx, cy, r - 1)[i] for i in (4, 5, 0)])
    pygame.draw.polygon(q, (252, 248, 242), hexagono(cx, cy, r * .72))
    dentro = r * .5
    pygame.draw.polygon(q, VERMELHO, hexagono(cx, cy, dentro))
    grosso = 2 if r > 12 else 1
    for i in (1, 3, 5):                                 # o Y branco que separa as faces do cubo
        pygame.draw.line(q, (252, 248, 242), (cx, cy), hexagono(cx, cy, dentro + 1)[i], grosso)


def por_marca(quadro, cx, cy, r):
    camada = tela(*quadro.dia.get_size())
    marca(camada, cx, cy, r)
    quadro.colar(camada, 0, 0)
    luz = tela(*quadro.luz.get_size())
    marca(luz, cx, cy, r)
    luz.fill((46, 34, 30), special_flags=pygame.BLEND_RGB_ADD)
    quadro.luz.blit(luz, (0, 0))


# ---------------------------------------------------------------- peças de fachada
def ripado(quadro, x, y, largura, altura):
    """Paredão de ripas deitadas de madeira escura."""
    quadro.ret(RIPA, x, y, largura, altura)
    for j in range(0, altura, 3):
        ret(quadro.dia, RIPA_CLARA, x, y + j, largura, 1)
        ret(quadro.dia, RIPA_ESCURA, x, y + j + 2, largura, 1)
    sorteio = random.Random(x)
    for _ in range(largura * altura // 90):             # emendas e veios das tábuas
        px, py = x + sorteio.randrange(max(1, largura - 8)), y + sorteio.randrange(altura // 3) * 3
        ret(quadro.dia, (90, 67, 62), px, py, sorteio.randint(4, 8), 1)


def vitrine(quadro, x, y, largura, altura, semente, claro=True):
    """Vão de vidro do térreo, com gente e luz lá dentro."""
    sorteio = random.Random(semente)
    quadro.ret((92, 104, 120), x, y, largura, altura)
    ret(quadro.dia, (226, 206, 160) if claro else (120, 124, 132), x + 1, y + 1, largura - 2, altura // 2)
    ret(quadro.dia, (190, 172, 146) if claro else (98, 102, 114), x + 1, y + 1 + altura // 2, largura - 2,
        altura - altura // 2 - 1)
    quadro.acender(LUZ_QUENTE, x + 1, y + 1, largura - 2, altura - 1)
    quadro.acender((226, 176, 100), x + 1, y + 1 + altura // 2, largura - 2, altura - altura // 2 - 1)
    for px in range(x + 4, x + largura - 7, 11):
        if sorteio.random() < .6:
            alto = sorteio.randint(11, 14)
            roupa = sorteio.choice(((150, 112, 118), (112, 134, 154), (158, 142, 116), (120, 144, 122)))
            pele = sorteio.choice(((186, 142, 116), (150, 108, 90)))
            topo = y + altura - alto
            for folha, k in ((quadro.dia, 1), (quadro.luz, .8)):
                ret(folha, escurecer((84, 72, 80), k), px + 1, topo, 3, 2)
                ret(folha, escurecer(pele, k), px + 1, topo + 1, 3, 2)
                ret(folha, escurecer(roupa, k), px, topo + 3, 5, 5)
                ret(folha, escurecer(roupa, .68 * k), px + 1, topo + 8, 1, alto - 8)
                ret(folha, escurecer(roupa, .68 * k), px + 3, topo + 8, 1, alto - 8)


def pele_de_vidro(quadro, x, y, largura, altura, passo_x, passo_y, tons, caixilho, semente, brilho=.22,
                  acesas=.4):
    """Parede de vidro: cada placa com um tom, um reflexo e o seu caixilho."""
    sorteio = random.Random(semente)
    escuro, medio, claro = tons
    quadro.ret(caixilho, x, y, largura, altura)
    for j in range(0, altura, passo_y):
        for i in range(0, largura, passo_x):
            w, h = min(passo_x - 1, largura - i - 1), min(passo_y - 1, altura - j - 1)
            if w < 1 or h < 1:
                continue
            cor = misturar(medio, escuro, sorteio.random() * .7)
            if sorteio.random() < brilho:
                cor = misturar(medio, claro, .55)
            ret(quadro.dia, cor, x + 1 + i, y + 1 + j, w, h)
            if w > 4 and (i // passo_x + j // passo_y) % 3 == 0:       # risco de luz, sempre na diagonal
                for k in range(min(w - 2, h - 1, 7)):
                    ret(quadro.dia, misturar(cor, claro, .6), x + w - 1 + i - k, y + 1 + j + k, 2, 1)
            if sorteio.random() < acesas:
                quadro.acender(misturar(LUZ_QUENTE, cor, sorteio.uniform(.05, .45)), x + 1 + i, y + 1 + j, w, h)


def carro(quadro, x, base, cor):
    """Carro parado no estacionamento, de lado e apagadinho."""
    q = tela(40, 16)
    claro, escuro = clarear(cor, .25), escurecer(cor, .72)
    pygame.draw.polygon(q, cor, [(9, 6), (14, 1), (26, 1), (32, 6)])
    ret(q, cor, 1, 6, 37, 6)
    ret(q, claro, 2, 6, 34, 1)
    ret(q, claro, 15, 1, 11, 1)
    ret(q, escuro, 1, 10, 37, 2)
    pygame.draw.polygon(q, (92, 110, 130), [(12, 5), (15, 2), (19, 2), (19, 5)])
    pygame.draw.polygon(q, (92, 110, 130), [(21, 5), (21, 2), (25, 2), (29, 5)])
    ret(q, (232, 214, 160), 1, 7, 2, 2)
    ret(q, (178, 72, 72), 36, 7, 2, 2)
    for cx in (9, 30):
        pygame.draw.circle(q, (70, 68, 82), (cx, 12), 3)
        ret(q, (156, 156, 168), cx - 1, 11, 2, 2)
    quadro.colar(q, x, base - 16)


def fitas(quadro, pontos, alto=6):
    """Fitas de carnaval penduradas na beira da marquise, como as que o shopping usa nas varandas."""
    for i, (x, y) in enumerate(pontos):
        quadro.ret(misturar(FITAS[i // 2 % 5], SOMBRA, .15), x, y, 1, alto - (i * 5 % 7) // 3)


# ---------------------------------------------------------------- 1. painel do Derlon
def entrada_do_painel(quadro):
    q = quadro.dia
    # corpo baixo da esquerda, que encosta na garagem
    quadro.ret(CAQUI, 0, 134, 26, CHAO - 134)
    quadro.ret(BRANCO, 0, 126, 26, 9)
    ret(q, SOMBRA, 0, 134, 26, 1)
    # paredes
    quadro.ret(BRANCO, 24, 80, 232, CHAO - 80)
    ret(q, (250, 248, 242), 24, 80, 232, 1)
    ret(q, SOMBRA, 254, 80, 2, CHAO - 80)
    quadro.ret(CAQUI, 72, 124, 182, 44)
    ret(q, escurecer(CAQUI, .78), 72, 124, 182, 2)
    for x in range(92, 254, 23):
        ret(q, escurecer(CAQUI, .92), x, 126, 1, 42)
    ripado(quadro, 104, 142, 96, 22)
    ret(q, escurecer(CAQUI, .75), 104, 164, 98, 2)

    # o painel: traço grosso, só preto e branco
    preto = (52, 48, 60)
    pygame.draw.ellipse(q, preto, (58, 82, 44, 42))                    # cabelo do rosto deitado
    ret(q, preto, 58, 100, 14, 68)
    pygame.draw.polygon(q, BRANCO, [(58, 128), (64, 146), (62, 168), (56, 168), (56, 124)])
    pygame.draw.ellipse(q, BRANCO, (67, 88, 37, 30))
    for cy in (95, 110):                                               # olhos
        pygame.draw.ellipse(q, preto, (74, cy - 3, 6, 7), 1)
        ret(q, preto, 76, cy - 1, 2, 3)
    pygame.draw.lines(q, preto, False, [(76, 102), (90, 101), (90, 105), (86, 106)])
    ret(q, preto, 95, 99, 2, 9)
    pygame.draw.arc(q, preto, (104, 84, 16, 38), -1.4, 1.4, 1)         # gola
    pygame.draw.arc(q, preto, (108, 82, 18, 42), -1.4, 1.4, 1)
    for a in range(0, 360, 30):                                        # sol com o passarinho
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        pygame.draw.line(q, preto, (139 + 7 * c, 102 + 7 * s), (139 + 11 * c, 102 + 11 * s))
    pygame.draw.circle(q, preto, (139, 102), 5, 1)
    pygame.draw.polygon(q, preto, [(136, 101), (141, 99), (150, 103), (141, 105)])
    pygame.draw.lines(q, preto, False, [(156, 84), (153, 96), (157, 108), (153, 121)])
    pygame.draw.lines(q, preto, False, [(161, 84), (159, 96), (163, 108), (159, 121)])
    pygame.draw.polygon(q, preto, [(168, 82), (252, 82), (252, 122), (170, 122), (175, 112), (169, 98)])
    pygame.draw.ellipse(q, BRANCO, (172, 114, 44, 16))                 # noite: morros, casa, árvore e lua
    pygame.draw.ellipse(q, BRANCO, (212, 112, 48, 18))
    ret(q, CAQUI, 170, 124, 84, 6)
    ret(q, escurecer(CAQUI, .78), 170, 124, 84, 2)
    ret(q, BRANCO, 206, 106, 18, 12)
    pygame.draw.polygon(q, BRANCO, [(203, 107), (210, 98), (227, 107)])
    ret(q, preto, 212, 110, 5, 9)
    ret(q, preto, 219, 109, 3, 3)
    for a, b in (((190, 116), (190, 100)), ((190, 108), (183, 98)), ((190, 104), (197, 94)),
                 ((186, 102), (185, 94)), ((190, 101), (190, 92))):
        pygame.draw.line(q, BRANCO, a, b)
    pygame.draw.circle(q, BRANCO, (240, 94), 6)
    pygame.draw.circle(q, preto, (237, 92), 6)
    for x, y in ((178, 90), (204, 88), (224, 91), (230, 100), (246, 105)):
        q.set_at((x, y), BRANCO)
    pygame.draw.ellipse(q, preto, (38, 142, 14, 6))                    # passarinho com a flor no bico
    pygame.draw.ellipse(q, BRANCO, (39, 143, 12, 4))
    pygame.draw.lines(q, preto, False, [(34, 146), (40, 142), (46, 144), (54, 146), (46, 147), (40, 147), (34, 146)])
    pygame.draw.line(q, preto, (42, 142), (47, 137))
    pygame.draw.line(q, preto, (34, 145), (30, 137))
    pygame.draw.circle(q, preto, (30, 135), 2, 1)
    for x in range(30, 250, 30):                                       # refletores do painel
        quadro.acender((255, 240, 196), x, 81, 12, 2)
    por_marca(quadro, 38, 102, 14)

    # térreo: marquise reta e vitrines
    for i, x in enumerate(range(28, 252, 32)):
        vitrine(quadro, x, 172, 28, CHAO - 172, 40 + i, claro=i % 3 != 1)
        quadro.ret(CREME, x + 28, 172, 4, CHAO - 172)
        ret(q, escurecer(CREME, .82), x + 31, 172, 1, CHAO - 172)
    quadro.ret(BRANCO, 20, 166, 240, 5)
    ret(q, (250, 248, 242), 20, 166, 240, 1)
    ret(q, CINZA, 20, 171, 240, 1)
    quadro.acender(LUZ_BRANCA, 22, 171, 236, 1)


# ---------------------------------------------------------------- 2. quinta etapa e paredão de ripas
def quinta_etapa(quadro):
    q = quadro.dia
    # corpo com a laje inclinada marrom e janelas escuras
    quadro.poligono(CREME, [(256, 92), (324, 110), (324, CHAO), (256, CHAO)])
    pele_de_vidro(quadro, 258, 112, 64, 30, 11, 15, ((54, 58, 74), (70, 78, 96), (110, 124, 142)), (124, 106, 94), 3,
                  brilho=.1)
    quadro.poligono((104, 80, 70), [(252, 88), (326, 107), (326, 112), (252, 93)])
    pygame.draw.line(q, (140, 110, 92), (252, 88), (326, 107))
    quadro.poligono(CREME, [(256, 94), (322, 112), (256, 112)])
    vitrine(quadro, 260, 156, 30, CHAO - 156, 7)
    vitrine(quadro, 294, 156, 28, CHAO - 156, 8)
    quadro.ret((120, 96, 84), 252, 146, 76, 8)
    ret(q, (152, 124, 106), 252, 146, 76, 1)
    ret(q, (84, 66, 64), 252, 153, 76, 2)

    # pele de vidro com os prédios da rua refletidos
    pele_de_vidro(quadro, 326, 100, 122, CHAO - 100, 14, 15, (VIDRO_ESCURO, VIDRO, VIDRO_CLARO),
                  (52, 88, 106), 5, brilho=.12, acesas=.5)
    sorteio = random.Random(12)
    for x in range(330, 446, 9):
        if sorteio.random() < .62:
            alto, largura = sorteio.randint(16, 40), sorteio.randint(4, 7)
            for y in range(150 - alto, 150):
                for px in range(x, min(446, x + largura)):
                    if (px - 326) % 14 and (y - 100) % 15:
                        cor = (150, 186, 192) if y % 3 else (108, 154, 168)
                        q.set_at((px, y), cor)
    ret(q, (70, 122, 118), 327, 160, 120, 14)                          # jardim refletido
    for x in range(326, 448, 14):
        ret(q, (52, 88, 106), x, 160, 1, 14)
    # portas
    for x in (372, 387):
        quadro.ret((198, 210, 212), x, 158, 14, CHAO - 158)
        ret(q, (108, 152, 164), x + 1, 160, 12, CHAO - 160)
        ret(q, (150, 190, 198), x + 2, 161, 3, CHAO - 164)
        ret(q, (226, 232, 230), x + (11 if x == 372 else 2), 172, 1, 8)
        quadro.acender(LUZ_QUENTE, x + 1, 160, 12, CHAO - 160)
    # volume branco de cima, com a barriga curva
    camada = tela(LARGURA_FUNDO, ALTURA_FUNDO)
    for x in range(322, 452):
        t = (x - 322) / 130
        topo = 70 + round(5 * t * t)
        fim = 108 - round(6 * math.sin(math.pi * t * .9))
        ret(camada, BRANCO, x, topo, 1, fim - topo)
        ret(camada, (250, 248, 242), x, topo, 1, 1)
        ret(camada, SOMBRA, x, fim - 7, 1, 4)
        ret(camada, CINZA, x, fim - 3, 1, 3)
    ret(camada, SOMBRA, 449, 76, 3, 28)
    for x in (354, 387, 420):
        ret(camada, (224, 221, 216), x, 74, 1, 24)
    quadro.colar(camada, 0, 0)

    # paredão de ripas, com o guarda-corpo do estacionamento de cima
    for x in range(452, 646, 13):
        ret(q, (120, 164, 172), x, 73, 1, 12)
    for y in (73, 77, 81):
        ret(q, (164, 200, 206), 452, y, 192, 1)
    ripado(quadro, 452, 84, 192, 80)
    ret(q, RIPA_ESCURA, 640, 84, 4, 80)
    for x, y in ((464, 100), (476, 100), (464, 112), (612, 96), (478, 124), (606, 144), (466, 146)):
        ret(q, (122, 98, 88), x, y, 8, 1)                              # frestas do respiro
        quadro.acender((190, 140, 90), x, y, 8, 1)
    por_marca(quadro, 546, 110, 20)
    letreiro(q, "SHOPPING RECIFE", 501, 135, (240, 234, 226))
    letreiro(quadro.luz, "SHOPPING RECIFE", 501, 135, (255, 252, 240))

    # base de pedra clara: nichos, porta azul, painel de bambu e a entrada da garagem
    quadro.ret(CREME, 452, 164, 192, CHAO - 164)
    ret(q, escurecer(CREME, .72), 452, 164, 192, 3)
    ret(q, escurecer(CREME, .88), 452, 167, 192, 1)
    quadro.acender((255, 226, 160), 452, 165, 150, 2)
    for x in range(456, 512, 14):
        quadro.ret((126, 98, 84), x, 171, 11, CHAO - 171)
        ret(q, (92, 72, 68), x + 2, 173, 8, CHAO - 173)
        ret(q, (158, 128, 106), x, 171, 11, 1)
    quadro.ret((62, 104, 134), 516, 170, 14, CHAO - 170)
    ret(q, (108, 156, 178), 518, 172, 4, CHAO - 175)
    quadro.acender(LUZ_QUENTE, 517, 171, 12, CHAO - 171)
    quadro.ret((206, 176, 112), 560, 171, 30, CHAO - 171)
    for x in range(560, 590, 3):
        ret(q, (180, 148, 92), x, 171, 1, CHAO - 171)
    for x in (535, 543, 551):                                          # vasos altos
        ret(q, (84, 80, 92), x, 181, 6, CHAO - 181)
        ret(q, (116, 112, 124), x, 181, 6, 1)
        for i in range(6):
            ret(q, ((92, 150, 82), (132, 178, 96))[i % 2], x + i, 174 - i * 3 % 4, 1, 8)
    quadro.ret((72, 68, 80), 596, 167, 44, CHAO - 167)                 # garagem
    ret(q, (92, 88, 100), 596, 180, 44, CHAO - 180)
    quadro.acender((226, 196, 120), 600, 168, 36, 2)
    quadro.ret(CREME, 614, 167, 6, CHAO - 167)
    for i in range(4):
        ret(q, (214, 172, 74) if i % 2 else (70, 66, 80), 614, 176 + i * 3, 6, 3)

    # a marquise: asa branca comprida, que sobe e afina, com pilares inclinados
    for x, topo in ((330, 154), (350, 151), (352, 151), (398, 147), (426, 144)):
        fundo_x = {350: 344, 352: 362, 398: 388, 426: 414}.get(x, x)
        camada = tela(LARGURA_FUNDO, ALTURA_FUNDO)
        pygame.draw.line(camada, CINZA, (x + 2, topo), (fundo_x + 2, CHAO))
        pygame.draw.line(camada, BRANCO, (x, topo), (fundo_x, CHAO), 2)
        quadro.colar(camada, 0, 0)
    camada, beira = tela(LARGURA_FUNDO, ALTURA_FUNDO), []
    for x in range(306, 492):
        t = (x - 306) / 186
        topo = 152 - round(20 * t ** 1.25)
        grosso = 7 - round(4 * t)
        ret(camada, (250, 248, 242), x, topo, 1, 1)
        ret(camada, BRANCO, x, topo + 1, 1, grosso - 1)
        ret(camada, CINZA if x % 12 else (140, 142, 154), x, topo + grosso, 1, 2)
        if x % 2 == 0 and x < 470:
            beira.append((x, topo + grosso + 1))
    quadro.colar(camada, 0, 0)
    fitas(quadro, beira)
    for x, y in beira[::7]:
        quadro.acender(LUZ_BRANCA, x, y, 4, 2)


# ---------------------------------------------------------------- 3. Parque Gourmet
def torre_de_vidro(quadro, x, y, largura, semente):
    """Caixa de vidro fumê com grade cor de bronze; de noite a grade é que acende."""
    q = quadro.dia
    altura = CHAO - y
    frente = largura * 3 // 4
    pele_de_vidro(quadro, x, y, frente, altura, 13, 21, (FUME, (78, 94, 118), FUME_CLARO), BRONZE, semente,
                  acesas=.14)
    pele_de_vidro(quadro, x + frente, y, largura - frente, altura, 8, 21,
                  (escurecer(FUME, .85), escurecer(FUME), FUME), escurecer(BRONZE, .75), semente + 1, brilho=0,
                  acesas=.1)
    ret(q, clarear(BRONZE, .4), x, y, largura, 1)
    ret(q, escurecer(BRONZE, .8), x, y + 1, largura, 1)
    ret(q, BRONZE, x + frente, y, 2, altura)
    for px in list(range(x, x + frente, 13)) + [x + frente]:
        quadro.acender(LUZ_BRANCA, px, y + 1, 1, altura - 44)
    for py in range(y, CHAO - 44, 21):
        quadro.acender(LUZ_BRANCA, x, py, frente, 1)


def brises(quadro, x, y, largura, altura, passo=4):
    """Lâminas em pé, cor de terra, na frente do vidro."""
    for px in range(x, x + largura - 1, passo):
        quadro.ret(TERRA, px, y, 2, altura)
        ret(quadro.dia, TERRA_CLARA, px, y, 1, altura)
        ret(quadro.dia, TERRA_ESCURA, px + 1, y + altura - 2, 1, 2)


def parque_gourmet(quadro):
    q = quadro.dia
    direita = 1066
    torre_de_vidro(quadro, 676, 96, 46, 21)
    quadro.ret(CREME, 644, 122, 34, CHAO - 122)                        # ligação com o prédio antigo
    ret(q, clarear(CREME, .4), 644, 122, 34, 1)
    ret(q, escurecer(CREME, .85), 674, 122, 4, CHAO - 122)
    brises(quadro, 646, 126, 28, 20)

    # corpo comprido de três andares
    quadro.ret(CREME, 796, 88, direita - 796, CHAO - 88)
    pele_de_vidro(quadro, 796, 92, direita - 800, 18, 15, 18, ((50, 58, 78), (72, 86, 108), FUME_CLARO),
                  (140, 124, 104), 31, acesas=.7)
    sorteio = random.Random(6)
    for x in range(872, direita - 4):                                  # jardineira do terraço
        alto = 3 + round(1.6 * math.sin(x * .7) + sorteio.random())
        ret(q, (84, 140, 80) if x % 3 else (120, 172, 96), x, 110 - alto, 1, alto)
    pele_de_vidro(quadro, 870, 118, direita - 872, 34, 22, 34, (FUME, (78, 94, 118), FUME_CLARO),
                  (104, 90, 88), 32, acesas=.75)
    brises(quadro, 872, 110, direita - 876, 44)
    for x in range(870, direita, 48):
        quadro.ret(AREIA, x, 110, 4, CHAO - 110)
        ret(q, clarear(AREIA, .35), x, 110, 1, CHAO - 110)
        ret(q, escurecer(AREIA, .8), x + 3, 110, 1, CHAO - 110)
    ret(q, CREME, 870, 110, direita - 870, 4)
    ret(q, clarear(CREME, .4), 870, 110, direita - 870, 1)

    # térreo: varandas dos restaurantes
    quadro.ret(CREME, 796, 153, direita - 796, 5)
    ret(q, clarear(CREME, .4), 796, 153, direita - 796, 1)
    ret(q, escurecer(CREME, .68), 796, 158, direita - 796, 2)
    for i, x in enumerate(range(874, direita - 8, 48)):
        largura = min(44, direita - 4 - x)
        vitrine(quadro, x, 160, largura, CHAO - 160, 60 + i, claro=False)
        for px in range(x + 11, x + largura - 2, 11):
            quadro.ret((74, 80, 96), px, 160, 1, CHAO - 160)
        quadro.ret((78, 74, 86), x, 160, largura, 3)
        for px in range(x + 5, x + largura - 3, 11):                   # luminárias penduradas
            ret(q, (236, 210, 144), px, 163, 2, 2)
            quadro.acender((255, 250, 210), px, 163, 2, 2)
    # beiral largo do teto
    quadro.ret(BRANCO, 862, 82, direita + 6 - 862, 6)
    ret(q, (250, 248, 242), 862, 82, direita + 6 - 862, 1)
    ret(q, CINZA, 862, 88, direita + 6 - 862, 2)
    quadro.acender(LUZ_BRANCA, 866, 89, direita - 866, 1)

    # caixa de lâminas cor de terra, saltada para a frente
    quadro.ret((92, 62, 60), 804, 100, 72, 54)
    ret(q, FUME, 812, 112, 46, 32)
    quadro.acender((232, 170, 92), 812, 112, 46, 32)
    for x in range(804, 862, 3):
        quadro.ret(TERRA, x, 100, 2, 54)
        ret(q, TERRA_CLARA, x, 100, 1, 54)
    quadro.ret(TERRA_ESCURA, 862, 100, 14, 54)
    for x in range(863, 876, 3):
        ret(q, (148, 86, 66), x, 100, 1, 54)
    quadro.ret(CREME, 802, 98, 76, 3)
    ret(q, clarear(CREME, .4), 802, 98, 76, 1)
    quadro.ret(CREME, 802, 153, 76, 5)
    ret(q, escurecer(CREME, .7), 802, 158, 76, 2)
    quadro.ret(AREIA, 862, 158, 12, CHAO - 158)
    ret(q, escurecer(AREIA, .8), 871, 158, 3, CHAO - 158)
    vitrine(quadro, 804, 160, 57, CHAO - 160, 70, claro=False)
    for px in range(814, 860, 12):
        quadro.ret((74, 80, 96), px, 160, 1, CHAO - 160)

    torre_de_vidro(quadro, 726, 64, 76, 23)
    por_marca(quadro, 754, 62, 13)
    ret(q, (58, 62, 80), 733, 82, 42, 12)
    letreiro(q, "RECIFE", 736, 80, (250, 248, 242))
    quadro.luz.fill((0, 0, 0, 0), (733, 82, 42, 12))
    letreiro(quadro.luz, "RECIFE", 736, 80, (255, 252, 240))

    # saguão da entrada, debaixo da marquise
    for i, (x, largura) in enumerate(((704, 18), (727, 28), (757, 40))):
        vitrine(quadro, x, 156, largura, CHAO - 156, 90 + i)
        for px in range(x + 13, x + largura - 4, 13):
            quadro.ret((92, 104, 120), px, 156, 1, CHAO - 156)
    # a marquise em onda, que nasce no chão do jardim
    camada = tela(LARGURA_FUNDO, ALTURA_FUNDO)
    for x in (700, 744, 788):
        ret(camada, AREIA, x, 148, 4, CHAO - 148)
        ret(camada, clarear(AREIA, .4), x, 148, 1, CHAO - 148)
        ret(camada, escurecer(AREIA, .78), x + 3, 148, 1, CHAO - 148)
    quadro.colar(camada, 0, 0)
    camada, luzes = tela(LARGURA_FUNDO, ALTURA_FUNDO), []
    for x in range(640, 812):
        t = min(1, (x - 640) / 58)
        suave = t * t * (3 - 2 * t)
        topo = round(188 - 48 * suave + 5 * max(0, (x - 698) / 114) ** 2)
        grosso = 7 + round(9 * (1 - suave) * min(1, t * 5))
        if x > 806:
            topo, grosso = topo + x - 806, max(2, grosso - (x - 806))
        ret(camada, (252, 250, 244), x, topo, 1, 2)
        ret(camada, BRANCO, x, topo + 2, 1, grosso - 2)
        ret(camada, SOMBRA, x, topo + grosso - 2, 1, 2)
        if x > 676:
            ret(camada, (168, 132, 104) if x % 4 else (128, 98, 84), x, topo + grosso, 1, 3)
            if x % 16 < 9:
                luzes.append((x, topo + grosso + 1))
    quadro.colar(camada, 0, 0)
    for x, y in luzes:
        quadro.acender(LUZ_BRANCA, x, y, 1, 1)


# ---------------------------------------------------------------- 4. garagem e Parque das Esculturas
def garagem(quadro):
    """Edifício-garagem: lajes brancas compridas, vãos escuros e plantas penduradas."""
    q = quadro.dia
    x0, x1, sorteio = 1072, 1280, random.Random(15)
    quadro.ret((92, 92, 108), x0, 112, x1 - x0, CHAO - 112)
    for i, y in enumerate(range(108, 184, 19)):
        quadro.ret((112, 112, 126), x0, y + 8, x1 - x0, 11)
        ret(q, (82, 82, 98), x0, y + 8, x1 - x0, 4)
        quadro.acender((224, 206, 150), x0 + 4, y + 9, x1 - x0 - 8, 1)
        for x in range(x0 + 6 + i * 7, x1 - 24, 27):                   # tetos dos carros
            if sorteio.random() < .7:
                cor = sorteio.choice(((150, 152, 166), (138, 116, 124), (112, 128, 150)))
                ret(q, cor, x + 4, y + 14, 12, 3)
                ret(q, cor, x, y + 17, 20, 2)
        for x in range(x0, x1, 34):
            ret(q, (176, 176, 184), x, y + 8, 3, 11)
        quadro.ret(BRANCO, x0 - 2, y, x1 - x0 + 2, 8)
        ret(q, (250, 248, 242), x0 - 2, y, x1 - x0 + 2, 1)
        ret(q, SOMBRA, x0 - 2, y + 5, x1 - x0 + 2, 2)
        ret(q, CINZA, x0 - 2, y + 7, x1 - x0 + 2, 1)
        for x in range(x0, x1 - 2, 2):                                 # trepadeira
            alto = round(3 + 3 * math.sin(x * .09 + i * 2) + 2 * math.sin(x * .31) + sorteio.random() * 2)
            if alto > 1:
                ret(q, ((92, 144, 88), (114, 162, 94), (80, 128, 84))[(x // 2 + i) % 3], x, y, 2, alto)
    ret(q, (178, 194, 204), x0 - 4, 104, x1 - x0 + 4, 4)               # telhado metálico
    ret(q, (212, 222, 226), x0 - 4, 104, x1 - x0 + 4, 1)


def escultura_gancho():
    """Forma de pedra em gancho, uma das peças do Parque das Esculturas."""
    q = tela(30, 58)
    claro, medio, escuro = (206, 188, 150), (170, 152, 122), (122, 106, 94)
    fio = [(9, 9), (12, 5), (17, 4), (21, 8), (23, 16), (24, 26), (23, 36), (20, 44), (15, 48), (10, 46), (7, 40),
           (8, 34)]
    grossos = [4, 4, 4, 3, 3, 3, 4, 5, 5, 5, 4, 2]
    dobra = [(23, 20), (18, 22), (13, 22), (9, 25), (8, 29)]
    for cor, dx, dy, menos in ((escuro, 1, 1, 0), (medio, 0, 0, 0), (claro, -1, -1, 2)):
        for pontos, raios in ((fio, grossos), (dobra, [3, 3, 3, 4, 3])):
            for (a, r1), (b, r2) in zip(zip(pontos, raios), list(zip(pontos, raios))[1:]):
                for k in range(8):
                    t = k / 8
                    pygame.draw.circle(q, cor, (round(a[0] + (b[0] - a[0]) * t) + dx,
                                                round(a[1] + (b[1] - a[1]) * t) + dy),
                                       max(1, round(r1 + (r2 - r1) * t) - menos))
    ret(q, (150, 104, 92), 5, 53, 21, 5)
    ret(q, (186, 136, 116), 5, 53, 21, 1)
    ret(q, (112, 76, 74), 5, 57, 21, 1)
    return q


def escultura_vermelha():
    """Laços vermelhos pendurados em um pórtico claro."""
    q = tela(46, 44)
    for x in (1, 41):
        ret(q, (176, 190, 196), x, 2, 4, 42)
        ret(q, (212, 222, 224), x, 2, 1, 42)
        ret(q, (136, 150, 162), x + 3, 2, 1, 42)
    ret(q, (212, 222, 224), 0, 0, 46, 1)
    ret(q, (176, 190, 196), 0, 1, 46, 3)
    # laço grande, mais grosso embaixo, e a volta fina que passa por trás
    tras = [(26, 9), (32, 13), (37, 20), (36, 27), (31, 30)]
    frente = [(17, 6), (13, 13), (10, 20), (15, 24), (20, 25), (24, 30), (30, 26), (32, 18), (29, 11), (23, 8), (17, 8)]
    ponta = [(8, 4), (12, 9), (17, 14), (22, 14), (22, 20), (25, 24)]
    for pontos, raio in ((tras, 1), (ponta, 1), (frente, 2)):
        for cor, dx, dy, r in (((128, 60, 70), 1, 1, raio), ((186, 98, 94), 0, 0, raio), ((212, 134, 122), -1, -1, 0)):
            for a, b in zip(pontos, pontos[1:]):
                for k in range(9):
                    x = round(a[0] + (b[0] - a[0]) * k / 8) + dx
                    y = round(a[1] + (b[1] - a[1]) * k / 8) + dy
                    ret(q, cor, x - r, y - r, 2 * r + 1, 2 * r + 1)
    return q


def escultura_sentada():
    """A figura comprida de metal, reclinada, com os joelhos para cima."""
    q = tela(44, 30)
    claro, medio, escuro = (164, 174, 190), (118, 128, 148), (82, 88, 108)
    partes = [((3, 25), (13, 9), 4), ((13, 9), (21, 24), 4), ((21, 24), (32, 12), 5), ((30, 12), (14, 11), 2),
              ((33, 12), (37, 25), 3), ((31, 11), (31, 6), 2)]
    for a, b, grosso in partes:
        pygame.draw.line(q, escuro, (a[0] + 1, a[1]), (b[0] + 1, b[1]), grosso)
        pygame.draw.line(q, medio, a, b, grosso)
        pygame.draw.line(q, claro, (a[0] - 1, a[1]), (b[0] - 1, b[1]))
    pygame.draw.circle(q, medio, (31, 4), 3)
    pygame.draw.circle(q, claro, (30, 3), 1)
    ret(q, (196, 190, 184), 0, 26, 42, 4)
    ret(q, (224, 220, 212), 0, 26, 42, 1)
    ret(q, (152, 146, 150), 0, 29, 42, 1)
    return q


# ---------------------------------------------------------------- junta tudo
def chao_da_frente(quadro):
    """Faixa entre os prédios e a calçada do jogo: asfalto, guia amarela, grama e o piso em ondas."""
    q = quadro.dia
    base = CHAO
    quadro.ret(ASFALTO, 0, base, LARGURA_FUNDO, 10)
    ret(q, (168, 108, 98), 0, base - 1, 640, 2)                        # calçada de bloco avermelhado
    ret(q, (194, 134, 118), 0, base - 1, 640, 1)
    for x in range(30, 250, 44):                                       # vagas
        ret(q, (208, 208, 210), x, base + 1, 1, 6)
    for x in range(300, 470, 26):
        ret(q, (208, 208, 210), x, base + 4, 12, 1)
    for x in range(640, 1072):                                         # praça: ondas claras e escuras
        for y in range(base, 200):
            onda = math.sin((x + 3 * (y - base)) * .035) + .5 * math.sin(x * .013 + 1)
            q.set_at((x, y), (206, 200, 192) if onda > 0 else (158, 154, 158))
    ret(q, (222, 216, 206), 640, base, 432, 1)
    for x0, x1 in ((452, 640), (1072, 1280), (0, 20)):                 # gramados com guia amarela
        ret(q, GRAMA, x0, base + 2, x1 - x0, 8)
        ret(q, (140, 192, 104), x0, base + 2, x1 - x0, 1)
        for x in range(x0, x1, 5):
            ret(q, (92, 148, 80), x + (x * 7) % 4, base + 4 + x % 3, 2, 1)
    ret(q, GRAMA, 1072, 184, 208, 8)
    ret(q, (140, 192, 104), 1072, 184, 208, 1)
    for x in range(1072, 1278, 6):
        ret(q, (92, 148, 80), x + (x * 7) % 5, 187 + x % 4, 2, 1)
    ret(q, AMARELO_GUIA, 20, base + 7, 432, 3)
    ret(q, (240, 210, 120), 20, base + 7, 432, 1)


def seixo(quadro, x, base, largura, altura):
    """Banco branco em forma de seixo, da praça do Parque Gourmet."""
    q = tela(largura, altura + 1)
    pygame.draw.ellipse(q, (150, 146, 152), (1, 3, largura - 2, altura - 2))
    pygame.draw.ellipse(q, SOMBRA, (0, 0, largura, altura))
    pygame.draw.ellipse(q, (232, 230, 226), (0, 0, largura, altura - 2))
    pygame.draw.ellipse(q, (248, 247, 243), (3, 1, largura * 2 // 3, max(2, altura // 2 - 1)))
    quadro.colar(q, x, base - altura)


def mesa(quadro, x, base):
    """Mesinha de restaurante com duas cadeiras."""
    q = tela(18, 11)
    ret(q, (150, 122, 100), 5, 3, 8, 1)
    ret(q, (110, 92, 86), 8, 4, 1, 7)
    for cx, encosto in ((1, 1), (13, 16)):
        ret(q, (206, 194, 176), encosto, 1, 1, 6)
        ret(q, (206, 194, 176), cx, 6, 4, 1)
        ret(q, (134, 116, 104), cx, 7, 1, 4)
        ret(q, (134, 116, 104), cx + 3, 7, 1, 4)
    quadro.colar(q, x, base - 11)


@lru_cache(maxsize=None)
def paisagem():
    quadro = Quadro(LARGURA_FUNDO, ALTURA_FUNDO)
    garagem(quadro)
    entrada_do_painel(quadro)
    quinta_etapa(quadro)
    parque_gourmet(quadro)
    chao_da_frente(quadro)

    def plantar(camada, x, base):
        quadro.colar(camada, x - camada.get_width() // 2, base - camada.get_height())

    # estacionamento do painel
    for x, cor in ((36, (196, 198, 206)), (80, (120, 126, 148)), (212, (170, 98, 98))):
        carro(quadro, x, 196, cor)
    plantar(palmeira(40, 3, 22), 118, 197)
    plantar(palmeira(58, 4, 24), 178, 198)
    canteiro(quadro, 150, 58, 200, 1)
    canteiro(quadro, 98, 42, 200, 2, flores=False)
    # jardim da quinta etapa
    plantar(palmeira(74, 5, 26), 276, 198)
    canteiro(quadro, 254, 66, 200, 3)
    plantar(palmeira(44, 6, 20), 430, 192)
    plantar(palmeira(76, 9, 27), 478, 199)
    plantar(palmeira(56, 8, 24), 618, 199)
    canteiro(quadro, 446, 130, 200, 4)
    canteiro(quadro, 572, 74, 202, 5, flores=False, alto=8)
    # praça do Parque Gourmet
    letras = tela(90, 14)
    letreiro(letras, "PARQUE GOURMET", 1, 0, (244, 246, 242))
    sombra = tela(90, 14)
    letreiro(sombra, "PARQUE GOURMET", 2, 1, (74, 96, 92))
    sombra.blit(letras, (0, 0))
    canteiro(quadro, 804, 104, 201, 6, flores=False, alto=21)
    quadro.colar(sombra, 812, 180)
    letreiro(quadro.luz, "PARQUE GOURMET", 813, 180, (176, 232, 255))
    for x in (910, 936, 1012, 1040):
        mesa(quadro, x, 192)
    plantar(arvorezinha(66, 1), 896, 192)
    plantar(arvorezinha(58, 2), 986, 193)
    plantar(arvorezinha(70, 3), 1056, 194)
    seixo(quadro, 700, 195, 20, 6)
    seixo(quadro, 752, 198, 30, 8)
    seixo(quadro, 948, 199, 34, 9)
    # Parque das Esculturas
    plantar(arvore(96, 100, 5), 1100, 193)
    plantar(arvore(108, 108, 8), 1262, 195)
    quadro.colar(escultura_gancho(), 1132, 134)
    quadro.colar(escultura_vermelha(), 1166, 149)
    quadro.colar(escultura_sentada(), 1218, 164)
    canteiro(quadro, 1064, 62, 200, 7)
    canteiro(quadro, 1168, 46, 201, 8, alto=7)
    canteiro(quadro, 1238, 66, 201, 9, flores=False, alto=8)
    return quadro


def fundo():
    return paisagem().dia


def luzes_fundo():
    return paisagem().luz


# ---------------------------------------------------------------- ao longe: Boa Viagem
ALTURA_LONGE = 176


def torre(quadro, x, largura, altura, estilo, semente):
    """Prédio alto. Estilos: varandas, faixas, cerâmica, vidro e lâminas."""
    sorteio = random.Random(semente)
    topo = ALTURA_LONGE - altura
    corpo = {"varandas": (232, 228, 220), "faixas": (214, 218, 222), "ceramica": (190, 116, 98),
             "vidro": (108, 152, 188), "laminas": (222, 206, 178)}[estilo]
    q = tela(largura, altura)
    luz = tela(largura, altura)
    lado = max(3, largura // 4)                         # a face da sombra
    frente = largura - lado
    ret(q, corpo, 0, 0, largura, altura)
    vidro, vidro_claro = (104, 130, 156), (150, 176, 194)
    for y in range(4, altura, 4):
        if estilo == "varandas":
            for i in range(2, frente - 5, 9):
                ret(q, (126, 142, 160), i, y, 5, 2)     # vão da varanda
                ret(q, vidro_claro, i, y + 2, 5, 1)
                ret(q, vidro, i + 6, y, 1, 2)
        elif estilo == "faixas":
            ret(q, vidro, 0, y, frente, 2)
            ret(q, vidro_claro, (y * 5) % max(1, frente - 5), y, 5, 2)
        elif estilo == "ceramica":
            for i in range(2, frente - 3, 6):
                ret(q, (230, 218, 204), i - 1, y + 2, 5, 1)
                ret(q, vidro, i, y, 3, 2)
        elif estilo == "vidro":
            ret(q, (134, 178, 206), 0, y, frente, 1)
        else:
            for i in range(1, frente - 2, 4):
                ret(q, vidro, i, y, 2, 3)
    if estilo == "vidro":
        for i in range(0, frente, 5):
            ret(q, (88, 132, 170), i, 0, 1, altura)
        for y in range(altura):                         # reflexo do céu, na diagonal
            i = frente - 4 - y // 5
            if 0 <= i < frente:
                ret(q, (178, 210, 226), i, y, min(5, frente - i), 1)
    sombra = tela(lado, altura)
    sombra.fill((206, 206, 220))
    q.blit(sombra, (frente, 0), special_flags=pygame.BLEND_RGB_MULT)
    for y in range(5, altura, 4):
        ret(q, escurecer(corpo, .62), frente + lado // 2, y, max(1, lado // 3), 2)
        for i in range(2, frente - 3, 9 if estilo == "varandas" else 6):
            if sorteio.random() < .3:
                ret(luz, sorteio.choice((LUZ_QUENTE, LUZ_QUENTE, LUZ_BRANCA)), i, y - 1, 3, 2)
    ret(q, clarear(corpo, .5), 0, 0, frente, 1)
    # cobertura: casa de máquinas, caixa d'água e antena
    alto = sorteio.randint(4, 8)
    inicio = sorteio.randint(2, max(2, frente // 3))
    quadro.ret(corpo, x + inicio, topo - alto, frente // 2, alto)
    ret(quadro.dia, escurecer(corpo, .82), x + inicio + frente // 2 - 2, topo - alto, 2, alto)
    if sorteio.random() < .5:
        ret(quadro.dia, (150, 152, 168), x + inicio + 2, topo - alto - 6, 1, 6)
        quadro.acender((255, 90, 90), x + inicio + 2, topo - alto - 6, 1, 1)
    quadro.colar(q, x, topo)
    quadro.luz.blit(luz, (x, topo))


def enevoar(quadro, quanto, ar=(186, 208, 232)):
    """O ar entre a gente e o prédio: tudo fica mais claro e azulado."""
    k = int(255 * (1 - quanto))
    quadro.dia.fill((k, k, k), special_flags=pygame.BLEND_RGB_MULT)
    quadro.dia.fill(tuple(int(c * quanto) for c in ar), special_flags=pygame.BLEND_RGB_ADD)
    quadro.luz.fill((255, 255, 255, int(255 * (1 - quanto * .7))), special_flags=pygame.BLEND_RGBA_MULT)


def empresarial_pena_filho(quadro, x):
    """O empresarial da Rua Padre Carapuceiro: vidro verde-azulado entre abas brancas e topo cortado."""
    topo, base = ALTURA_LONGE - 156, ALTURA_LONGE
    corpo = tela(50, 160)
    pygame.draw.polygon(corpo, (102, 152, 168), [(5, 12), (34, 2), (34, 160), (5, 160)])
    pygame.draw.polygon(corpo, (76, 116, 138), [(38, 2), (47, 10), (47, 160), (38, 160)])
    for y in range(14, 160, 4):
        ret(corpo, (136, 180, 188), 7, y, 26, 1)
        ret(corpo, (100, 140, 158), 39, y, 8, 1)
    for y in range(20, 160, 3):
        ret(corpo, (170, 206, 210), 12 + (160 - y) // 9, y, 3, 2)
    pygame.draw.polygon(corpo, (226, 230, 232), [(33, 0), (38, 0), (38, 160), (33, 160)])
    pygame.draw.polygon(corpo, (226, 230, 232), [(3, 12), (6, 11), (6, 160), (3, 160)])
    pygame.draw.line(corpo, (238, 240, 240), (3, 11), (35, 0), 2)
    ret(corpo, (198, 204, 212), 3, 66, 45, 3)
    quadro.colar(corpo, x, topo)
    for y in range(topo + 16, base, 8):
        for i in range(8, 32, 6):
            if (i * 7 + y * 3) % 5 < 2:
                quadro.acender(LUZ_BRANCA, x + i, y, 4, 2)


def torre_azul(quadro, x):
    """A torre espelhada azul que aparece atrás do Parque Gourmet, com os cantos chanfrados."""
    topo, sorteio = ALTURA_LONGE - 146, random.Random(146)
    q = tela(58, 146)
    pygame.draw.polygon(q, (96, 158, 206), [(8, 5), (40, 0), (40, 146), (8, 146)])
    pygame.draw.polygon(q, (72, 128, 182), [(40, 0), (54, 6), (54, 146), (40, 146)])
    pygame.draw.polygon(q, (128, 186, 220), [(3, 9), (8, 5), (8, 146), (3, 146)])
    for i in range(12, 40, 5):
        ret(q, (118, 176, 216), i, 4, 1, 142)
    for y in range(10, 146, 6):
        ret(q, (80, 142, 194), 8, y, 32, 1)
        ret(q, (60, 112, 166), 40, y, 14, 1)
    for cx, cy, r in ((22, 50, 7), (30, 54, 6), (16, 56, 5), (30, 104, 6), (22, 107, 5)):     # nuvens no espelho
        pygame.draw.ellipse(q, (176, 214, 232), (cx - r, cy - 3, 2 * r, 6))
    ret(q, (214, 230, 240), 40, 1, 1, 145)
    pygame.draw.line(q, (214, 230, 240), (8, 5), (40, 0))
    quadro.colar(q, x, topo)
    for y in range(topo + 12, ALTURA_LONGE, 6):
        for i in range(10, 38, 6):
            if sorteio.random() < .3:
                quadro.acender((206, 236, 255), x + i, y, 4, 3)


@lru_cache(maxsize=None)
def boa_viagem():
    inteiro = Quadro(LARGURA_LONGE, ALTURA_LONGE)
    # fila de trás, perto da praia
    atras = Quadro(LARGURA_LONGE, ALTURA_LONGE)
    sorteio = random.Random(27)
    x = 0
    while x < LARGURA_LONGE - 10:
        largura = min(sorteio.randint(16, 26), LARGURA_LONGE - x)
        torre(atras, x, largura, sorteio.randint(84, 134),
              sorteio.choice(("varandas", "varandas", "faixas", "laminas", "ceramica")), x + 500)
        x += largura + sorteio.randint(0, 7)
    enevoar(atras, .66)
    # fila da frente: os prédios do entorno do shopping
    frente = Quadro(LARGURA_LONGE, ALTURA_LONGE)
    for x, largura, altura, estilo in (
            (14, 32, 118, "varandas"), (52, 26, 96, "ceramica"), (96, 28, 138, "varandas"),
            (128, 28, 142, "varandas"), (176, 40, 86, "faixas"), (290, 30, 126, "laminas"),
            (326, 36, 78, "varandas"), (372, 26, 112, "ceramica"), (420, 34, 132, "varandas"),
            (468, 44, 74, "laminas"), (610, 30, 120, "varandas"), (648, 24, 100, "laminas"),
            (690, 42, 84, "faixas"), (744, 28, 140, "varandas"), (782, 30, 108, "ceramica"),
            (836, 34, 90, "varandas"), (880, 26, 128, "faixas"), (916, 34, 80, "laminas")):
        torre(frente, x, largura, altura, estilo, x)
    empresarial_pena_filho(frente, 230)
    torre_azul(frente, 536)
    enevoar(frente, .46)
    # copas das árvores das ruas
    mata = Quadro(LARGURA_LONGE, ALTURA_LONGE)
    copa = tela(LARGURA_LONGE, 60)
    cachos = [(x, 34 + 6 * math.sin(x * .05) + sorteio.randint(-4, 4), sorteio.randint(10, 14))
              for x in range(14, LARGURA_LONGE - 8, 13)]
    ret(copa, (52, 98, 68), 0, 36, LARGURA_LONGE, 24)
    folhagem(copa, cachos, 4)
    mata.colar(copa, 0, ALTURA_LONGE - 60)
    enevoar(mata, .4)
    for camada in (atras, frente, mata):
        inteiro.colar(camada.dia, 0, 0)
        inteiro.luz.blit(camada.luz, (0, 0))
    return inteiro


def longe():
    return boa_viagem().dia


def luzes_longe():
    return boa_viagem().luz


# ---------------------------------------------------------------- piso
def piso():
    """Calçada de bloco intertravado avermelhado, com a faixa clara e a guia amarela das vias do shopping."""
    largura = 128
    q, sorteio = tela(largura, 46), random.Random(77)
    ret(q, (142, 116, 108), 0, 0, largura, 46)
    ret(q, (246, 214, 190), 0, 0, largura, 1)
    tijolos = ((186, 104, 92), (198, 116, 100), (174, 94, 86), (190, 110, 90), (164, 88, 84))
    for fila in range(3):
        y = 1 + fila * 3
        for x in range(-(fila % 2) * 4, largura, 8):
            cor = sorteio.choice(tijolos)
            for i in range(8):
                px = (x + i) % largura
                ret(q, (122, 66, 72) if i == 7 else cor, px, y, 1, 2)
                if i < 6:
                    ret(q, clarear(cor, .22), px, y, 1, 1)
            ret(q, (122, 66, 72), x, y + 2, 8, 1)
    for x in range(0, largura, 32):                     # guia de concreto pintada de amarelo
        ret(q, AMARELO_GUIA, x, 10, 32, 5)
        ret(q, (236, 206, 128), x, 10, 32, 1)
        ret(q, (186, 142, 66), x, 14, 32, 1)
        ret(q, (166, 124, 66), x + 31, 10, 1, 5)
        ret(q, (206, 166, 78), x + sorteio.randint(4, 20), 12, 5, 1)
    ret(q, (92, 72, 78), 0, 15, largura, 1)
    ret(q, (196, 178, 150), 0, 16, largura, 4)          # colchão de areia
    ret(q, (212, 196, 166), 0, 16, largura, 1)
    for x in range(0, largura, 3):
        ret(q, (176, 156, 132), x, 17 + (x * 5) % 3, 1, 1)
        ret(q, (196, 178, 150), x, 20, 1 + x % 2, 1)
    for _ in range(46):                                 # terra com pedras
        x, y, w = sorteio.randrange(largura), sorteio.randrange(22, 44), sorteio.randint(2, 5)
        cor = sorteio.choice(((122, 98, 94), (128, 102, 98), (164, 138, 124)))
        ret(q, cor, x, y, min(w, largura - x), 2)
        if cor[0] > 150:
            ret(q, (186, 162, 146), x, y, max(1, min(w - 1, largura - x)), 1)
    blocos = [q.subsurface((x, 0, 16, 46)).copy() for x in range(0, largura, 16)]
    return blocos + [ponta_quebrada(blocos[1])]


# ---------------------------------------------------------------- enfeites
def pluma(q, x, y, angulo, comprimento, cor):
    a = math.radians(angulo)
    for i in range(comprimento):
        t = i / comprimento
        px, py = x + i * math.cos(a), y - i * math.sin(a) + 4 * t * t
        r = 1 + round(2 * math.sin(math.pi * min(1, t + .15)))
        pygame.draw.circle(q, escurecer(cor, .78), (round(px) + 1, round(py)), r)
        pygame.draw.circle(q, cor, (round(px), round(py)), r)
    pygame.draw.line(q, clarear(cor, .55), (x, y), (x + comprimento * .8 * math.cos(a),
                                                    y - comprimento * .8 * math.sin(a) + 2))


def carrinho():
    """Carrinho de compras cheio de fantasias: plumas, tecidos, cartola e máscara."""
    q = tela(62, 62)
    for i, (x, angulo, cor) in enumerate(((16, 118, "P"), (23, 102, "Y"), (30, 88, "G"), (37, 74, "B"),
                                          (44, 58, "R"))):
        pluma(q, x, 28, angulo, 20 + i % 2 * 4, CORES[cor])
    ret(q, (60, 48, 78), 12, 12, 13, 9)                 # cartola
    ret(q, (92, 78, 116), 13, 12, 3, 9)
    ret(q, CORES["Y"], 12, 18, 13, 2)
    ret(q, (60, 48, 78), 8, 21, 21, 3)
    ret(q, (92, 78, 116), 8, 21, 21, 1)
    pygame.draw.ellipse(q, CORES["Y"], (33, 14, 19, 11))                # máscara
    pygame.draw.ellipse(q, (255, 240, 150), (34, 14, 15, 4))
    for x in (36, 44):
        pygame.draw.ellipse(q, (70, 50, 80), (x, 18, 5, 4))
    ret(q, CORES["R"], 41, 14, 3, 2)
    # panos caindo pela beira
    pygame.draw.polygon(q, CORES["V"], [(8, 25), (24, 24), (22, 38), (17, 35), (13, 40), (10, 34)])
    for i, cor in enumerate("RYGB"):
        ret(q, cor, 40 + i * 3, 25, 3, 11 + i % 2 * 3)
    # cesto de arame
    arame, claro, escuro = (178, 188, 208), (224, 230, 242), (120, 130, 158)
    for x in range(9, 56, 4):
        fim = x + (30 - x) // 5
        pygame.draw.line(q, escuro, (x + 1, 27), (fim + 1, 47))
        pygame.draw.line(q, arame, (x, 27), (fim, 47))
    for y, a, b in ((31, 8, 48), (36, 9, 46), (41, 10, 44), (46, 11, 42)):
        ret(q, arame, a, y, b, 1)
    ret(q, claro, 6, 25, 52, 2)
    ret(q, escuro, 6, 27, 52, 1)
    ret(q, claro, 6, 25, 2, 8)
    # placa com o cubo do shopping
    marca(q, 32, 38, 8)
    # alça, armação e rodinhas
    pygame.draw.line(q, escuro, (57, 26), (60, 17), 2)
    ret(q, CORES["R"], 55, 15, 7, 3)
    ret(q, (246, 130, 130), 55, 15, 7, 1)
    pygame.draw.line(q, arame, (12, 47), (10, 54), 2)
    pygame.draw.line(q, arame, (52, 40), (54, 54), 2)
    ret(q, claro, 9, 53, 47, 1)
    ret(q, escuro, 9, 54, 47, 1)
    for x in (13, 52):
        pygame.draw.circle(q, (70, 66, 86), (x, 58), 3)
        ret(q, (170, 176, 196), x - 1, 57, 2, 2)
    return contornar(q)


def estandarte():
    """O estandarte de veludo do carnaval do shopping, com sóis dourados e fitas embaixo."""
    q = tela(62, 76)
    ret(q, (176, 130, 76), 30, 2, 3, 72)                # mastro e pé
    ret(q, (212, 170, 100), 30, 2, 1, 72)
    ret(q, (110, 104, 122), 22, 72, 19, 3)
    ret(q, (160, 154, 172), 22, 72, 19, 1)
    for i in range(16):                                 # fitas
        x, alto = 8 + i * 3, int(17 - abs(i - 7.5) * .9 + (i % 3) * 2)
        cor = misturar(FITAS[i % 5], (255, 255, 255), .06)
        ret(q, cor, x, 46, 2, alto)
        ret(q, escurecer(cor, .8), x + 1, 46, 1, alto)
    forma = [(31, 3), (38, 9), (53, 9), (57, 15), (54, 27), (58, 41), (51, 49), (41, 48), (31, 54), (21, 48),
             (11, 49), (4, 41), (8, 27), (5, 15), (9, 9), (24, 9)]
    pygame.draw.polygon(q, (114, 28, 48), forma)
    pygame.draw.polygon(q, (156, 40, 56), [(x - 1 if x > 31 else x + 1, y - 1 if y > 29 else y + 1)
                                           for x, y in forma])
    pygame.draw.lines(q, (190, 72, 80), False, [(11, 11), (8, 16), (11, 27), (7, 40)])
    for i, a in enumerate(range(0, 360, 30)):           # raios em volta da roda
        cor = (232, 190, 80) if i % 3 == 0 else (76, 150, 178) if i % 3 == 1 else (84, 152, 98)
        pygame.draw.polygon(q, cor, [(31 + 26 * math.cos(math.radians(a + d)) * k,
                                      30 + 17 * math.sin(math.radians(a + d)) * k * 1.12)
                                     for d, k in ((-13, .9), (0, 1.06), (13, .9))])
    pygame.draw.ellipse(q, (196, 142, 56), (4, 16, 55, 31))
    pygame.draw.ellipse(q, (236, 200, 92), (4, 15, 55, 31))
    pygame.draw.ellipse(q, (240, 230, 208), (6, 17, 51, 27))
    marca(q, 31, 11, 8)
    letreiro(q, "TODO", 20, 16, (78, 62, 84))
    letreiro(q, "CARNAVAL", 8, 25, (184, 56, 72))
    for x, y in ((31, 3), (8, 11), (54, 11), (6, 42), (56, 42), (31, 51)):
        pygame.draw.circle(q, (196, 142, 56), (x, y), 3)
        pygame.draw.circle(q, (240, 206, 100), (x, y), 2)
        q.set_at((x - 1, y - 1), (255, 242, 190))
    return contornar(q)


def escultura():
    """A pedra em gancho do Parque das Esculturas, com um colar de fitas de carnaval no pedestal."""
    pequena = escultura_gancho()
    q = tela(44, 72)
    q.blit(pequena, (7, 1))
    ret(q, (186, 178, 172), 5, 58, 34, 12)              # pedestal de granito
    ret(q, (222, 216, 206), 5, 58, 34, 2)
    ret(q, (146, 138, 142), 36, 60, 3, 10)
    for x, y in ((10, 64), (17, 67), (24, 63), (30, 66), (13, 68), (27, 68)):
        ret(q, (154, 146, 148), x, y, 2, 1)
    for i in range(16):
        x = 6 + i * 2
        ret(q, FITAS[i // 2 % 5], x, 60 + round(2.2 * math.sin(math.pi * i / 7.5) ** 2), 2, 3)
    for x in (3, 38):                                   # tufos de folha
        for i, dx in enumerate((-3, -1, 1, 3)):
            pygame.draw.line(q, ((82, 150, 84), (132, 184, 98))[i % 2], (x + 1, 71), (x + 1 + dx, 64 + abs(dx)))
    return contornar(q)


def banco_e_arvorezinha():
    """Banco de seixo branco da praça do Parque Gourmet, com uma jardineira de folhas atrás."""
    q = tela(72, 62)
    for angulo, comprimento, tom in ((150, 30, 0), (30, 30, 0), (128, 33, 1), (52, 33, 1), (105, 31, 2), (76, 32, 2)):
        a = math.radians(angulo)
        cor = ((58, 124, 76), (82, 154, 84), (124, 186, 98))[tom]
        for i in range(comprimento):
            t = i / comprimento
            x, y = 36 + i * math.cos(a), 40 - i * math.sin(a) + 14 * t * t
            r = 3.6 * math.sin(math.pi * min(1, .1 + t * .9))
            ret(q, cor, round(x), round(y - r / 2), 2, max(1, round(r)))
            ret(q, clarear(cor, .3), round(x), round(y - r / 2), 1, 1)
    ret(q, (170, 96, 72), 24, 40, 24, 16)               # vaso cor de terra, como os brises
    ret(q, (204, 130, 94), 24, 40, 24, 3)
    ret(q, (204, 130, 94), 25, 43, 3, 13)
    ret(q, (128, 70, 60), 44, 43, 4, 13)
    pygame.draw.ellipse(q, (134, 132, 150), (6, 48, 60, 13))
    pygame.draw.ellipse(q, (182, 182, 196), (6, 47, 60, 11))
    pygame.draw.ellipse(q, (212, 212, 218), (6, 46, 58, 9))
    pygame.draw.ellipse(q, (232, 232, 232), (13, 47, 32, 3))
    return contornar(q)


def enfeites():
    return [carrinho(), estandarte(), escultura(), banco_e_arvorezinha()]


# ---------------------------------------------------------------- poste
def poste():
    """Poste do estacionamento: coluna fina cinza e duas luminárias achatadas, uma para cada lado."""
    q = tela(28, 112)
    claro, medio, escuro = (196, 202, 214), (148, 154, 172), (98, 102, 124)
    ret(q, medio, 12, 10, 3, 98)
    ret(q, claro, 12, 10, 1, 98)
    ret(q, escuro, 14, 10, 1, 98)
    ret(q, medio, 11, 88, 5, 20)
    ret(q, claro, 11, 88, 1, 20)
    ret(q, escuro, 15, 88, 1, 20)
    ret(q, (176, 172, 170), 8, 105, 11, 7)              # sapata de concreto
    ret(q, (212, 208, 200), 8, 105, 11, 1)
    ret(q, (132, 128, 134), 17, 106, 2, 6)
    for x, y, w in ((9, 9, 9), (6, 8, 4), (17, 8, 4)):
        ret(q, medio, x, y, w, 2)
        ret(q, claro, x, y, w, 1)
    for x in (0, 18):                                   # luminárias
        ret(q, claro, x + 1, 5, 8, 1)
        ret(q, medio, x, 6, 10, 2)
        ret(q, escuro, x, 8, 10, 1)
        ret(q, (255, 244, 200), x + 2, 9, 6, 1)
        ret(q, (255, 230, 150), x + 3, 10, 4, 1)
    return contornar(q)
