"""Rua do Bom Jesus, no Recife Antigo.

O fundo segue a ordem real dos sobrados de um lado da rua: do palacete da esquina, passando pela
Embaixada dos Bonecos Gigantes e pela Sinagoga Kahal Zur Israel, até a Praça do Arsenal, com a Torre Malakoff.
Tudo é desenhado com luz de dia; o que acende à noite vai junto, em uma segunda imagem.
"""
import math
import random

import pygame

from .comum import (ALTURA_FUNDO, CORES, LARGURA_FUNDO, LARGURA_LONGE, clarear, contornar,
                    escurecer, misturar, ponta_quebrada, ret, tela)

RUA = 193               # linha onde as paredes encontram a calçada
BRANCO = (240, 234, 220)
FERRO = (70, 62, 78)
NADA = (0, 0, 0, 0)


# ---------------------------------------------------------------- pincel que cuida das luzes
class Pintura:
    """Duas imagens juntas: q é o desenho de dia; l, o que acende. Pintar por cima de uma luz a apaga."""

    def __init__(self, largura, altura):
        self.q, self.l = tela(largura, altura), tela(largura, altura)

    def ret(self, cor, x, y, largura, altura):
        if largura > 0 and altura > 0:
            self.q.fill(cor, (x, y, largura, altura))
            self.l.fill(NADA, (x, y, largura, altura))

    def ponto(self, cor, x, y, luz=None):
        x %= self.q.get_width()                     # o que passa da beira continua do outro lado
        if 0 <= x < self.q.get_width() and 0 <= y < self.q.get_height():
            self.q.set_at((x, y), cor)
            self.l.set_at((x, y), luz or NADA)

    def linha(self, cor, a, b, grossura=1):
        pygame.draw.line(self.q, cor, a, b, grossura)
        pygame.draw.line(self.l, NADA, a, b, grossura)

    def forma(self, cor, pontos):
        pygame.draw.polygon(self.q, cor, pontos)
        pygame.draw.polygon(self.l, NADA, pontos)

    def disco(self, cor, centro, raio):
        pygame.draw.circle(self.q, cor, centro, raio)
        pygame.draw.circle(self.l, NADA, centro, raio)

    def colar(self, imagem, x, y):
        """Cola um desenho pronto (uma árvore) e apaga as luzes que ficaram atrás."""
        mascara = pygame.mask.from_surface(imagem, 127)
        for i in range(imagem.get_width()):
            for j in range(imagem.get_height()):
                if mascara.get_at((i, j)):
                    self.ponto(imagem.get_at((i, j)), x + i, y + j)

    def sombra(self, x, y, largura, altura, quanto=.8):
        for i in range(x, x + largura):
            for j in range(y, y + altura):
                if 0 <= i < self.q.get_width() and self.q.get_at((i, j))[3]:
                    self.q.set_at((i, j), escurecer(self.q.get_at((i, j)), quanto))

    def texto(self, frase, x, y, cor, luz=(255, 226, 150)):
        from fonte import criar_texto
        molde = criar_texto(frase, 1, cor, None)
        for i in range(molde.get_width()):
            for j in range(molde.get_height()):
                if molde.get_at((i, j))[3]:
                    self.ponto(cor, x + i, y + j, luz)


# ---------------------------------------------------------------- partes das fachadas
def parede(p, x, topo, largura, base, cor, semente, juntas=0):
    """Reboco pintado: luz à esquerda, sombra à direita, manchas do tempo e umidade embaixo."""
    sorteio = random.Random(semente)
    p.ret(cor, x, topo, largura, base - topo)
    for _ in range(largura * (base - topo) // 260):
        w, h = sorteio.randint(3, 9), sorteio.randint(1, 3)
        a, b = sorteio.randint(x + 1, x + largura - w - 2), sorteio.randint(topo, base - h)
        p.ret(clarear(cor, .09) if sorteio.random() < .5 else escurecer(cor, .95), a, b, w, h)
    if juntas:                                      # pedra fingida no térreo
        for y in range(base - 5, juntas, -6):
            p.ret(escurecer(cor, .88), x, y, largura, 1)
            p.ret(clarear(cor, .14), x, y + 1, largura, 1)
    for i in range(x, x + largura):                 # barra de baixo, encardida
        alto = 3 + (sorteio.random() < .4)
        p.ret(escurecer(misturar(cor, (120, 108, 116), .35), .85), i, base - alto, 1, alto)
    p.ret(clarear(cor, .3), x, topo, 1, base - topo)
    p.ret(escurecer(cor, .86), x + largura - 3, topo, 2, base - topo)
    p.ret(escurecer(cor, .66), x + largura - 1, topo, 1, base - topo)


def cornija(p, x, y, largura, cor=BRANCO, denticulos=False, alto=4):
    p.ret(clarear(cor, .55), x, y, largura, 1)
    p.ret(cor, x, y + 1, largura, alto - 2)
    p.ret(escurecer(cor, .74), x, y + alto - 1, largura, 1)
    p.sombra(x, y + alto, largura, 2, .84)
    if denticulos:
        for i in range(x + 1, x + largura - 2, 4):
            p.ret(cor, i, y + alto, 2, 2)


def pilastra(p, x, y, base, cor=BRANCO, largura=4):
    p.ret(cor, x, y, largura, base - y)
    p.ret(clarear(cor, .5), x, y, 1, base - y)
    p.ret(escurecer(cor, .78), x + largura - 1, y, 1, base - y)
    for a in (y, base - 4):
        p.ret(clarear(cor, .4), x - 1, a, largura + 2, 1)
        p.ret(cor, x - 1, a + 1, largura + 2, 2)
        p.ret(escurecer(cor, .72), x - 1, a + 3, largura + 2, 1)


def vidro(dx, dy, w, h, acesa):
    """Cor do vidro de dia e, se a sala estiver acesa, a cor da luz."""
    if (dx + dy) % 13 < 2 and dy < h * .7:
        dia = (136, 160, 176)
    else:
        dia = (72, 88, 108) if dy < h * .5 else (58, 68, 88)
    if not acesa:
        return dia, None
    t = dy / h
    return dia, (255, 236, 164) if t < .3 else (255, 212, 118) if t < .7 else (240, 172, 84)


def vao(p, x, y, w, h, folha, tipo="vidro", arco=False, moldura=BRANCO, acesa=False, cimalha=False,
        peitoril=False, linhas=6, volta=2):
    """Uma porta ou janela. (x, y) é o canto de cima do buraco, sem a moldura.

    tipo: vidro (caixilho), porta (madeira com almofadas), veneziana, meia (embaixo madeira, em cima vidro)
    ou aberta (dá para ver a sala).
    """
    def topo(dx, largura):
        if not arco:
            return 0
        r = largura / 2
        return r - math.sqrt(max(0, r * r - (dx + .5 - r) ** 2))

    clara, escura = clarear(moldura, .5), escurecer(moldura, .76)
    for i in range(w + 2 * volta):                  # moldura
        a = round(y - volta + topo(i, w + 2 * volta))
        p.ret(moldura, x - volta + i, a, 1, y + h - a)
        p.ponto(clara, x - volta + i, a)
    meio = y + (w // 2 if arco else 0)
    p.ret(clara, x - volta, meio, 1, y + h - meio)
    p.ret(escura, x + w + volta - 1, meio, 1, y + h - meio)
    corte = max(w // 2, round(h * .28)) if arco else round(h * .24)     # onde começa a bandeira
    fa, fc, fe = folha, clarear(folha, .25), escurecer(folha, .62)
    for dx in range(w):
        t = topo(dx, w)
        for dy in range(h):
            if dy < round(t):
                continue
            beira = dx in (0, w - 1) or dy <= t + .5
            centro = dx in ((w - 1) // 2, w // 2) if w % 2 == 0 else dx == w // 2
            cor = luz = None
            if tipo == "aberta":
                claro = dy < h * .5                 # sala com prateleiras no fundo
                estante = dy > h * .3 and dy % 6 == 0 or dy > h * .3 and dy % 6 > 2 and dx * 5 % 7 < 3
                cor = (62, 48, 58) if not estante else (88, 68, 72)
                if acesa:
                    luz = (214, 146, 78) if estante else (255, 226, 146) if claro else (246, 196, 108)
                if dx < 2 or dx > w - 3:
                    cor, luz = (fa if dx % 2 else fe), None
            elif beira:
                cor = fe
            elif dy == corte and tipo != "veneziana":
                cor = fa
            elif dy < corte and tipo != "veneziana":
                if centro and dx == w // 2:
                    cor = fa
                elif arco and w > 8 and abs(abs(dx - w / 2 + .5) - (corte - dy) * .9) < .6:
                    cor = fa                        # raios da bandeira em leque
                else:
                    cor, luz = vidro(dx, dy, w, h, acesa)
            elif tipo == "vidro" or tipo == "meia" and dy < corte + (h - corte) * .55:
                if dx == w // 2 or (dy - corte) % linhas == 0:
                    cor = fa
                elif w >= 11 and dx in (w // 4, w - 1 - w // 4):
                    cor = fa
                else:
                    cor, luz = vidro(dx, dy, w, h, acesa)
            elif tipo == "veneziana":
                cor = fe if dx == w // 2 else (fc, fa, fe)[dy % 3]
            else:                                   # madeira com almofadas
                lado = dx if dx < w // 2 else dx - w // 2
                metade = w // 2
                v = (dy - corte - 1) % 11
                if dx == w // 2:
                    cor = fe
                elif 1 < lado < metade - 1 and 1 < v < 10:
                    cor = fc if v == 2 or lado == 2 else fe if v == 9 or lado == metade - 2 else fa
                else:
                    cor = fa
            p.ponto(cor, x + dx, y + dy, luz)
    for dx in range(w):                             # sombra da moldura dentro do vão
        a = y + round(topo(dx, w))
        p.sombra(x + dx, a, 1, 2, .7)
    if cimalha:                                     # beiral pequeno em cima
        a = y - volta - 4
        p.ret(clara, x - volta - 2, a, w + 2 * volta + 4, 1)
        p.ret(moldura, x - volta - 1, a + 1, w + 2 * volta + 2, 1)
        p.ret(escura, x - volta, a + 2, w + 2 * volta, 1)
    if peitoril:
        p.ret(clara, x - volta - 1, y + h, w + 2 * volta + 2, 1)
        p.ret(escura, x - volta - 1, y + h + 1, w + 2 * volta + 2, 1)
        p.sombra(x - volta, y + h + 2, w + 2 * volta, 1)


def sacada_ferro(p, x, y, largura, cor=FERRO, laje=BRANCO, maos=True):
    """Gradil de ferro trabalhado, em cima de uma laje de pedra."""
    p.sombra(x, y + 3, largura, 3, .78)
    for i in range(x, x + largura):
        k = i - x
        if k % 3 == 0 or k == largura - 1:
            p.ret(cor, i, y - 9, 1, 9)
        elif k % 6 in (1, 2):
            p.ponto(cor, i, y - 6)
            p.ponto(cor, i, y - 4)
        else:
            p.ponto(cor, i, y - 5)
    p.ret(clarear(cor, .22), x - 1, y - 10, largura + 2, 1)
    p.ret(cor, x, y - 2, largura, 1)
    p.ret(clarear(laje, .5), x - 1, y, largura + 2, 1)
    p.ret(laje, x - 1, y + 1, largura + 2, 1)
    p.ret(escurecer(laje, .66), x, y + 2, largura, 1)
    if maos:
        for i in (x + 2, x + largura - 5):
            p.ret(laje, i, y + 3, 3, 2)
            p.ret(escurecer(laje, .7), i, y + 5, 2, 1)


def balaustrada(p, x, y, largura, cor=BRANCO, alto=9, laje=True):
    """Balaústres torneados de massa. y é a linha do piso."""
    escura = escurecer(cor, .68)
    p.ret(escurecer(cor, .5), x, y - alto + 2, largura, alto - 2)
    for i in range(x, x + largura - 1, 3):
        p.ret(cor, i, y - alto + 2, 2, alto - 2)
        p.ret(escura, i + 1, y - alto + 2, 1, alto - 2)
        p.ponto(escura, i, y - alto + 3)
    for i in (x, x + largura - 4):
        p.ret(cor, i, y - alto, 4, alto)
        p.ret(clarear(cor, .5), i, y - alto, 1, alto)
        p.ret(escura, i + 3, y - alto, 1, alto)
    p.ret(clarear(cor, .55), x - 1, y - alto, largura + 2, 1)
    p.ret(cor, x - 1, y - alto + 1, largura + 2, 1)
    if laje:
        p.ret(clarear(cor, .4), x - 1, y, largura + 2, 1)
        p.ret(cor, x - 1, y + 1, largura + 2, 1)
        p.ret(escura, x, y + 2, largura, 1)
        p.sombra(x, y + 3, largura, 3, .8)
        for i in range(x + 3, x + largura - 3, max(8, (largura - 8) // 3)):
            p.ret(cor, i, y + 3, 3, 3)
            p.ret(escura, i, y + 6, 2, 1)


def frontao(p, x, y, largura, alto, cor, borda=BRANCO):
    """Triângulo de massa em cima da fachada ou da janela. y é a base."""
    for i in range(alto + 1):
        k = round(i * largura / 2 / alto)
        p.ret(cor, x + k, y - i, max(1, largura - 2 * k), 1)
        for lado in (x + k, x + largura - k - 3):
            p.ret(borda, lado, y - i, 3, 1)
    p.ret(clarear(borda, .4), x, y, largura, 1)
    p.ret(escurecer(borda, .72), x, y + 1, largura, 1)


def grinalda(p, cx, y, cor=BRANCO):
    """Florão de estuque."""
    e = escurecer(cor, .75)
    for dx, dy in ((-5, 0), (-4, 1), (-3, 2), (-2, 2), (2, 2), (3, 2), (4, 1), (5, 0), (0, 3), (-6, -1), (6, -1)):
        p.ponto(e, cx + dx, y + dy + 1)
        p.ponto(cor, cx + dx, y + dy)
    p.ret(cor, cx - 1, y - 1, 3, 4)
    p.ponto(e, cx + 1, y + 1)


def pinaculo(p, x, y, cor=BRANCO):
    p.ret(cor, x - 1, y - 6, 3, 6)
    p.ret(cor, x - 2, y - 4, 5, 2)
    p.ret(clarear(cor, .5), x - 1, y - 6, 1, 6)
    p.ret(escurecer(cor, .7), x + 2, y - 4, 1, 4)
    p.ponto(cor, x, y - 7)


def telhado(p, x, y, largura, alto=9):
    """Telha canal, com o beiral dos sobrados coloniais."""
    for i in range(x - 2, x + largura + 2):
        onda = (i - x) % 4
        cor = ((206, 122, 88), (190, 102, 74), (160, 80, 64), (124, 62, 58))[onda]
        for j in range(alto):
            p.ponto(escurecer(cor, .88) if j % 4 == 3 else cor, i, y + j)
        if onda < 2:
            p.ponto((206, 122, 88), i, y + alto)
    p.ret((222, 146, 110), x - 1, y - 1, largura + 2, 1)
    p.sombra(x, y + alto + 1, largura, 3, .72)


def cachepo(p, x, y):
    """Samambaia pendurada no gradil."""
    for dx, dy, cor in ((-2, 0, 0), (-1, -1, 1), (0, -1, 1), (1, -1, 0), (2, 0, 1), (-3, 1, 0), (3, 1, 0),
                        (0, 0, 0), (-1, 1, 1), (1, 1, 0), (-2, 2, 1), (2, 2, 0)):
        p.ponto(((74, 124, 84), (108, 156, 96))[cor], x + dx, y + dy)


def franjas(p, x1, x2, y, semente, barriga=5):
    """Festão de fitas de papel, a decoração que a rua ganha no carnaval."""
    sorteio = random.Random(semente)
    cores = ((226, 168, 74), (214, 118, 64), (204, 88, 72), (232, 190, 98), (214, 118, 64))
    vaos = max(1, round((x2 - x1) / 26))
    for x in range(x1, x2):
        t = (x - x1) / (x2 - x1) * vaos % 1
        a = y + round(barriga * 4 * t * (1 - t))
        cor = cores[(x // 2 + sorteio.randrange(2)) % 5]
        alto = sorteio.randint(4, 7)
        p.ret(cor, x, a, 1, alto)
        p.ponto(clarear(cor, .3), x, a)
        p.ponto(escurecer(cor, .8), x, a + alto - 1)


def centros(x, largura, quantos, margem=4):
    passo = (largura - 2 * margem) / quantos
    return [round(x + margem + passo * (i + .5)) for i in range(quantos)]


# ---------------------------------------------------------------- as construções, na ordem da rua
def palacete_da_esquina(p, x, largura):
    """Branco e verde-água, com torreão e cúpula, na esquina com a Avenida Marquês de Olinda."""
    cor, verde = (214, 224, 216), (142, 188, 182)
    topo = RUA - 146
    parede(p, x, topo, largura, RUA, cor, 1)
    p.ret(verde, x + 1, RUA - 46, largura - 4, 42)
    for a, b in ((RUA - 48, 5), (RUA - 84, 4), (RUA - 116, 4)):
        cornija(p, x, a, largura, (232, 232, 220), b == 5, b)
    torre = 34                                      # torreão arredondado, do lado da avenida
    p.ret(verde, x, RUA - 44, torre, 40)
    for i in range(torre):                          # volume redondo
        k = abs(i - torre * .38) / torre
        if k > .42:
            p.sombra(x + i, topo, 1, 98, .9)
    vao(p, x + 11, RUA - 36, 12, 36, (74, 96, 102), "meia", True, acesa=True)
    for andar, alto in ((RUA - 78, 24), (RUA - 110, 21), (RUA - 140, 18)):
        vao(p, x + 5, andar, 9, alto, (110, 86, 88), "vidro", True, acesa=andar == RUA - 110)
        vao(p, x + 20, andar, 9, alto, (110, 86, 88), "vidro", True)
        for i, cx in enumerate(centros(x + torre, largura - torre, 3)):
            vao(p, cx - 4, andar, 8, alto, (110, 86, 88), "vidro", andar == RUA - 78,
                acesa=(i + andar) % 3 == 0, cimalha=andar == RUA - 110, peitoril=andar == RUA - 140)
    balaustrada(p, x + 1, RUA - 48, torre - 2, (232, 232, 220), laje=False)
    sacada_ferro(p, x + torre + 4, RUA - 49, largura - torre - 9)
    for i, cx in enumerate(centros(x + torre, largura - torre, 3)):
        vao(p, cx - 5, RUA - 35, 10, 35, (86, 110, 112), "porta", True, acesa=i == 1)
    for a in (x + torre - 2, x + largura - 6):
        pilastra(p, a, topo + 4, RUA - 48, (230, 230, 218))
    cornija(p, x, topo - 4, largura, (232, 232, 220), True, 5)
    balaustrada(p, x + torre, topo - 4, largura - torre, (232, 232, 220), 8, False)
    p.ret(cor, x, topo - 14, torre, 10)             # tambor e cúpula de escamas cinza
    for i in range(3, torre - 4, 7):
        p.ret((96, 104, 120), x + i, topo - 12, 4, 6)
    cornija(p, x, topo - 17, torre, (232, 232, 220), False, 3)
    cx, base = x + torre // 2, topo - 17
    for j in range(17):
        meia = round(13.5 * math.sqrt(max(0, 1 - (j / 17.5) ** 2)))
        for i in range(-meia, meia + 1):
            luz = -i / 14 + j / 30
            tom = (170, 176, 188) if luz > .55 else (138, 144, 162) if luz > -.1 else (108, 114, 138)
            p.ponto(escurecer(tom, .88) if (i + j // 2 * 2) % 4 == 0 else tom, cx + i, base - 1 - j)
    p.ret((150, 156, 170), cx - 2, base - 20, 5, 3)
    p.ret((120, 126, 146), cx, base - 27, 1, 7)
    p.ret((222, 180, 96), cx - 1, base - 23, 3, 2)


def arcada_de_azulejo(p, x, largura):
    """Dois andares cinzentos com desenho miúdo na parede e uma fila de arcos brancos."""
    cor, traco = (190, 194, 196), (166, 172, 180)
    topo = RUA - 104
    parede(p, x, topo, largura, RUA, cor, 2)
    for i in range(x + 2, x + largura - 3):         # losangos pequenos do revestimento
        for j in range(topo + 2, RUA - 6):
            if (i + j) % 6 == 0 or (i - j) % 6 == 0:
                p.ponto(traco, i, j)
    cornija(p, x, RUA - 52, largura, (226, 222, 212), False, 4)
    for i, cx in enumerate(centros(x, largura, 6, 3)):
        vao(p, cx - 5, RUA - 95, 10, 41, (92, 78, 84), "meia", True, acesa=i in (0, 3, 4), volta=3)
        vao(p, cx - 5, RUA - 38, 10, 38, ((66, 96, 88), (112, 78, 66))[i % 2], "porta", True, acesa=i % 3 == 1,
            volta=3)
    sacada_ferro(p, x + 2, RUA - 53, largura - 5, maos=False)
    cornija(p, x - 1, topo - 5, largura + 1, (232, 226, 212), True, 6)
    p.ret((220, 200, 132), x, topo - 8, largura, 3)
    p.ret((236, 222, 172), x, topo - 9, largura, 1)
    p.ret((200, 200, 198), x, topo - 14, largura, 5)
    cornija(p, x - 1, topo - 17, largura + 1, (232, 226, 212), False, 3)
    franjas(p, x + 2, x + largura - 3, topo + 3, 21, 4)
    franjas(p, x + 2, x + largura - 3, RUA - 55, 22, 3)


def predio_ocre(p, x, largura):
    """O intruso dos anos 1960: faixas ocres e janelas corridas."""
    cor = (198, 150, 88)
    topo = RUA - 138
    parede(p, x, topo, largura, RUA, cor, 3)
    for y in range(topo + 6, RUA - 50, 29):
        p.ret((224, 214, 196), x, y - 2, largura, 1)
        for i in range(x + 2, x + largura - 3):
            for j in range(17):
                if (i - x) % 7 == 2 or j in (0, 8, 16):
                    p.ponto((190, 188, 184), i, y + j)
                else:
                    acesa = (i - x) // 7 in ((1, 2), (4,), (0, 5))[(y // 29) % 3]
                    dia, luz = vidro(i - x, j, largura, 17, acesa)
                    p.ponto(dia, i, y + j, luz)
        p.ret(escurecer(cor, .8), x, y + 17, largura, 1)
        p.ret(clarear(cor, .2), x, y + 18, largura, 1)
    p.ret((168, 118, 74), x, RUA - 44, largura, 4)
    p.sombra(x, RUA - 40, largura, 3, .75)
    vao(p, x + 5, RUA - 32, 13, 32, (96, 76, 72), "porta", moldura=(214, 180, 128))
    vao(p, x + 25, RUA - 32, 14, 32, (96, 76, 72), "vidro", moldura=(214, 180, 128), acesa=True)
    cornija(p, x, topo - 3, largura, (222, 200, 160), False, 4)


def sobrado_vermelho(p, x, largura):
    """Quatro andares vermelhos, molduras de pedra e duas sacadas de ferro."""
    cor, pedra = (186, 82, 76), (224, 208, 186)
    topo = RUA - 150
    parede(p, x, topo, largura, RUA, cor, 4)
    for i, cx in enumerate(centros(x, largura, 3)):
        vao(p, cx - 5, RUA - 34, 10, 34, (112, 48, 52), "porta", moldura=pedra, acesa=i == 1)
        vao(p, cx - 4, RUA - 77, 9, 30, (124, 56, 56), "meia", moldura=pedra, acesa=i != 1)
        vao(p, cx - 4, RUA - 113, 9, 30, (124, 56, 56), "meia", moldura=pedra, acesa=i == 1)
        vao(p, cx - 4, RUA - 142, 9, 16, (124, 56, 56), "vidro", moldura=pedra, peitoril=True, acesa=i == 0)
    for y in (RUA - 47, RUA - 83):
        sacada_ferro(p, x + 3, y, largura - 7, (96, 46, 56), pedra)
    cachepo(p, x + 9, RUA - 54)
    cachepo(p, x + 48, RUA - 90)
    cornija(p, x - 1, topo - 4, largura + 1, pedra, False, 5)
    p.ret(cor, x, topo - 10, largura, 6)
    cornija(p, x, topo - 12, largura, pedra, False, 3)
    franjas(p, x + 3, x + largura - 4, RUA - 49, 41, 3)


def sobrado_turquesa(p, x, largura):
    """Estreito, com arcos no térreo, balaustrada, frontão e o último andar de ripas escuras."""
    cor, claro = (112, 184, 184), (200, 226, 216)
    topo = RUA - 146
    parede(p, x, topo, largura, RUA, cor, 5, RUA - 44)
    for i, cx in enumerate(centros(x, largura, 3, 3)):
        vao(p, cx - 5, RUA - 39, 10, 39, (56, 62, 78), "porta", True, claro, acesa=i != 1)
        vao(p, cx - 4, RUA - 83, 8, 29, (66, 74, 88), "vidro", False, claro, acesa=i == 1)
    balaustrada(p, x + 2, RUA - 50, largura - 5, claro)
    cornija(p, x, RUA - 92, largura, claro, True, 4)
    frontao(p, x + 9, RUA - 93, largura - 19, 11, cor, claro)
    p.disco(claro, (x + largura // 2, RUA - 97), 2)
    for i in range(x + 3, x + largura - 4):         # muxarabi de ripas
        for j in range(topo + 4, RUA - 107):
            k = i - x - 3
            escura = (58, 62, 80) if k % 2 else (84, 88, 104)
            p.ponto((112, 112, 122) if k % 15 == 0 or (j - topo) % 18 == 4 else escura, i, j)
    cornija(p, x, topo - 1, largura, claro, False, 5)


def sobrado_de_madeira(p, x, largura):
    """Laranja, com caixilho de madeira e vidro nos andares de cima e varanda curva."""
    cor, madeira = (222, 146, 104), (176, 84, 52)
    topo = RUA - 142
    parede(p, x, topo, largura, RUA, cor, 6)
    a, w = x + 7, largura - 15
    p.ret(madeira, a - 2, topo + 5, w + 4, RUA - topo - 5)
    p.ret(clarear(madeira, .25), a - 2, topo + 5, 1, RUA - topo - 5)
    p.ret(escurecer(madeira, .7), a + w + 1, topo + 5, 1, RUA - topo - 5)
    for i in range(3):
        v = a + round(i * w / 3)
        vao(p, v + 2, topo + 9, w // 3 - 3, 42, (92, 50, 50), "vidro", moldura=madeira, acesa=i != 2,
            linhas=9, volta=1)
    for i in range(4):
        v = a + round(i * w / 4)
        vao(p, v + 1, topo + 58, w // 4 - 2, 32, (128, 62, 50), "vidro", moldura=madeira, acesa=i in (1, 3),
            linhas=7, volta=1)
    y = RUA - 48
    sacada_ferro(p, a - 1, y, w + 2, (164, 62, 62), madeira, False)
    p.ret(escurecer(madeira, .8), a + 3, y + 3, w - 6, 1)
    for i in range(3):
        v = a + round(i * w / 3)
        vao(p, v + 2, RUA - 39, w // 3 - 3, 39, (150, 70, 50), ("meia", "aberta", "meia")[i], moldura=madeira,
            acesa=True, volta=1)
    cornija(p, x - 1, topo - 3, largura + 1, (236, 190, 150), True, 5)
    p.ret((206, 132, 98), x + 2, topo - 7, largura - 4, 4)
    p.ret((240, 198, 160), x + 2, topo - 8, largura - 4, 1)


def sobrado_azul_claro(p, x, largura):
    """Quase branco, cheio de estuque, com frontão no alto."""
    cor, azul = (206, 222, 230), (150, 186, 206)
    topo = RUA - 128
    parede(p, x, topo, largura, RUA, cor, 7, RUA - 44)
    for i, cx in enumerate(centros(x, largura, 3)):
        vao(p, cx - 5, RUA - 37, 10, 37, (78, 106, 112), "porta", True, (236, 238, 234), acesa=i == 0)
        vao(p, cx - 4, RUA - 82, 9, 28, (70, 96, 112), "vidro", True, (236, 238, 234), acesa=i != 1)
        vao(p, cx - 4, RUA - 119, 9, 22, (70, 96, 112), "vidro", False, (236, 238, 234), cimalha=True, acesa=i == 1)
        grinalda(p, cx, RUA - 91, (236, 238, 234))
    balaustrada(p, x + 3, RUA - 50, largura - 7, (232, 236, 234))
    cornija(p, x, RUA - 95, largura, (232, 236, 234), False, 3)
    for a in (x + 1, x + largura - 6):
        pilastra(p, a, topo + 3, RUA - 50, azul)
    cornija(p, x - 1, topo - 4, largura + 1, (236, 238, 234), True, 5)
    p.ret(cor, x + 1, topo - 10, largura - 2, 6)
    frontao(p, x + 12, topo - 10, largura - 24, 10, azul, (236, 238, 234))
    p.ret((236, 238, 234), x + largura // 2 - 1, topo - 17, 3, 3)
    pinaculo(p, x + 5, topo - 10)
    pinaculo(p, x + largura - 6, topo - 10)


def sobrado_colonial(p, x, largura):
    """Branco, com telhado de telha canal aparecendo e sacadas pretas."""
    cor, pedra = (232, 228, 216), (198, 184, 168)
    topo = RUA - 116
    parede(p, x, topo, largura, RUA, cor, 8)
    for i, cx in enumerate(centros(x, largura, 3)):
        vao(p, cx - 5, RUA - 34, 10, 34, (74, 104, 84), "porta", moldura=pedra, acesa=i == 2)
        vao(p, cx - 4, RUA - 76, 9, 30, (84, 116, 96), "meia", moldura=pedra, acesa=i == 0)
        vao(p, cx - 4, RUA - 109, 9, 28, (84, 116, 96), "meia", moldura=pedra, acesa=i != 0)
        for y in (RUA - 46, RUA - 81):
            sacada_ferro(p, cx - 7, y, 15, maos=False)
    for a in (x, x + largura - 5):
        p.ret(pedra, a, topo + 4, 4, RUA - topo - 8)
        p.ret(clarear(pedra, .3), a, topo + 4, 1, RUA - topo - 8)
        p.ret(escurecer(pedra, .8), a + 3, topo + 4, 1, RUA - topo - 8)
    telhado(p, x, topo - 9, largura)


def embaixada_dos_bonecos(p, x, largura):
    """Embaixada de Pernambuco: portas verdes, janelas azuis e, na porta, a placa."""
    cor, pedra = (230, 222, 204), (246, 240, 226)
    topo = RUA - 152
    parede(p, x, topo, largura, RUA, cor, 9)
    for i, cx in enumerate(centros(x, largura, 3)):
        vao(p, cx - 6, RUA - 33, 12, 33, (62, 126, 84), ("porta", "aberta", "porta")[i], True, pedra, acesa=True)
        for n, y in enumerate((RUA - 82, RUA - 115, RUA - 146)):
            vao(p, cx - 5, y, 10, (25, 25, 22)[n], (88, 142, 168), "vidro", moldura=pedra, acesa=(i + n) % 3 == 0)
    for y in (RUA - 57, RUA - 90, RUA - 124):
        sacada_ferro(p, x + 3, y, largura - 7, maos=False)
    # placa marrom: a rua inteira a conhece pelos bonecos
    p.ret((112, 78, 70), x + 4, RUA - 53, largura - 9, 19)
    p.ret((150, 110, 90), x + 4, RUA - 53, largura - 9, 1)
    p.ret((80, 56, 58), x + 4, RUA - 35, largura - 9, 1)
    p.texto("BONECOS", x + 12, RUA - 56, (244, 224, 176))
    p.texto("GIGANTES", x + 9, RUA - 48, (244, 224, 176))
    cornija(p, x - 1, topo - 4, largura + 1, pedra, False, 5)
    p.ret(cor, x, topo - 9, largura, 5)
    p.ret(pedra, x, topo - 10, largura, 1)


def sobrado_de_janelas_azuis(p, x, largura):
    """Branco, reformado, com janelas azuis fortes e sacadas de massa arredondadas."""
    cor, creme = (238, 234, 224), (228, 208, 164)
    topo = RUA - 118
    parede(p, x, topo, largura, RUA, cor, 10)
    for i, cx in enumerate(centros(x, largura, 3)):
        for n, y in enumerate((RUA - 78, RUA - 111)):
            vao(p, cx - 5, y, 10, 27, (66, 122, 178), "vidro", moldura=(218, 220, 220), acesa=(i + n) % 2 == 0,
                volta=1)
        vao(p, cx - 5, RUA - 33, 10, 33, (96, 74, 70), "aberta" if i == 1 else "porta", moldura=creme, acesa=i == 1)
    for y in (RUA - 51, RUA - 84):
        sacada_ferro(p, x + 4, y, largura - 9, (70, 104, 142), creme, False)
        p.ret(creme, x + 6, y + 3, largura - 13, 2)
        p.ret(escurecer(creme, .75), x + 9, y + 5, largura - 19, 1)
    for i in range(x, x + largura, 14):             # platibanda em degraus
        p.ret(cor, i, topo - 8, min(9, x + largura - i), 9)
        p.ret(clarear(cor, .6), i, topo - 8, min(9, x + largura - i), 1)
    cornija(p, x, topo - 2, largura, (232, 224, 208), False, 4)


def casa_estreita(p, x, largura):
    """Vizinha da sinagoga: três andares, só dois vãos, arcos no térreo."""
    cor = (222, 208, 176)
    topo = RUA - 122
    parede(p, x, topo, largura, RUA, cor, 11)
    for i, cx in enumerate(centros(x, largura, 2, 3)):
        vao(p, cx - 6, RUA - 38, 12, 38, (118, 122, 128), "porta", True, acesa=i == 0)
        vao(p, cx - 5, RUA - 79, 10, 28, (206, 208, 206), "vidro", True, acesa=i == 1)
        vao(p, cx - 5, RUA - 114, 10, 26, (206, 208, 206), "vidro", True, acesa=i == 0)
    for y in (RUA - 51, RUA - 88):
        sacada_ferro(p, x + 2, y, largura - 5)
    cachepo(p, x + 32, RUA - 58)
    cornija(p, x - 1, topo - 4, largura + 1, BRANCO, False, 5)
    p.ret(cor, x, topo - 9, largura, 5)
    cornija(p, x, topo - 11, largura, BRANCO, False, 3)


def sinagoga(p, x, largura):
    """Kahal Zur Israel: dois sobrados unidos, creme, arcos brancos, madeira vinho e o letreiro."""
    cor, vinho = (232, 216, 168), (150, 58, 62)
    topo = RUA - 106
    parede(p, x, topo, largura, RUA, cor, 12)
    p.ret((206, 198, 182), x + 1, RUA - 7, largura - 3, 7)
    p.ret((228, 222, 206), x + 1, RUA - 8, largura - 3, 1)
    for i, cx in enumerate(centros(x, largura, 4, 6)):
        vao(p, cx - 9, RUA - 98, 18, 39, vinho, "meia", True, (246, 242, 230), acesa=i in (1, 2), volta=3)
    for i, cx in enumerate(centros(x, largura, 5, 4)):
        vao(p, cx - 7, RUA - 39, 14, 39, (166, 66, 64), "aberta" if i == 2 else "porta", True, (246, 242, 230),
            acesa=i == 2, volta=3)
        if i in (0, 3):                             # placas de pedra e bronze ao lado das portas
            p.ret((116, 98, 90), cx + 13, RUA - 28, 6, 7)
            p.ret((176, 156, 128), cx + 14, RUA - 27, 4, 1)
            p.ret((176, 156, 128), cx + 14, RUA - 25, 4, 1)
    meio = largura // 2
    sacada_ferro(p, x + 5, RUA - 59, meio - 9, (106, 58, 64), (240, 230, 200), False)
    sacada_ferro(p, x + meio + 3, RUA - 59, meio - 9, (106, 58, 64), (240, 230, 200), False)
    p.ret(cor, x + 1, RUA - 55, largura - 4, 11)
    p.texto("SINAGOGA KAHAL ZUR ISRAEL", x + 3, RUA - 57, (92, 78, 62))
    cornija(p, x - 1, topo - 3, largura + 1, (244, 238, 222), False, 4)
    p.ret(cor, x, topo - 11, largura, 8)
    cornija(p, x - 1, topo - 14, largura + 1, (244, 238, 222), True, 4)


def sobrado_salmao(p, x, largura):
    """O mais enfeitado: vão largo em arco, consoles de estuque, balaustrada e janelas aos pares."""
    cor, vinho = (222, 142, 112), (110, 52, 58)
    topo = RUA - 154
    parede(p, x, topo, largura, RUA, cor, 13, RUA - 46)
    meio = [x + 19, x + 43, x + 60]
    for i, (cx, w) in enumerate(zip(meio, (20, 11, 11))):
        vao(p, cx - w // 2, RUA - 36, w, 36, (128, 68, 62), "meia", moldura=(232, 170, 142), acesa=i == 0)
        vao(p, cx - w // 2, RUA - 84, w, 33, vinho, "vidro", True, (236, 184, 158), acesa=i != 1)
        p.ret(BRANCO, cx - 1, RUA - 89, 3, 5)
    sacada_ferro(p, x + 7, RUA - 51, 24, vinho, (238, 214, 194), False)
    cornija(p, x, RUA - 48, largura, (240, 224, 208), False, 4)
    for cx in (x + 6, x + 32, x + 66):              # consoles
        p.ret(BRANCO, cx - 2, RUA - 94, 5, 6)
        p.ret(escurecer(BRANCO, .7), cx + 2, RUA - 94, 1, 6)
        p.ret(BRANCO, cx - 1, RUA - 88, 3, 5)
        p.ponto(escurecer(BRANCO, .7), cx, RUA - 83)
    for i, cx in enumerate((x + 12, x + 25, x + 44, x + 58)):
        vao(p, cx - 4, RUA - 122, 8, 24, (138, 66, 62), "vidro", moldura=BRANCO, acesa=i in (1, 2), volta=1)
        vao(p, cx - 3, RUA - 147, 7, 16, (138, 66, 62), "vidro", True, BRANCO, acesa=i == 3, peitoril=True)
    balaustrada(p, x + 2, RUA - 97, largura - 5, (238, 226, 210))
    cornija(p, x, RUA - 128, largura, (238, 222, 206), False, 3)
    cornija(p, x - 1, topo - 4, largura + 1, (238, 222, 206), True, 5)
    p.ret(cor, x, topo - 10, largura, 6)
    for i in range(x, x + largura - 5, 11):
        p.ret((238, 222, 206), i, topo - 13, 6, 4)
        p.ret(clarear(cor, .75), i, topo - 13, 6, 1)


def sobrado_amarelo(p, x, largura):
    """Amarelo-mostarda, janelas de madeira laranja e duas sacadas corridas."""
    cor, laranja = (224, 184, 98), (186, 94, 56)
    topo = RUA - 146
    parede(p, x, topo, largura, RUA, cor, 14)
    for i, cx in enumerate(centros(x, largura, 3)):
        vao(p, cx - 5, RUA - 34, 10, 34, (128, 76, 56), ("porta", "aberta", "porta")[i], acesa=i == 1,
            moldura=(236, 226, 202))
        vao(p, cx - 4, RUA - 77, 9, 29, laranja, "meia", acesa=i == 2)
        vao(p, cx - 4, RUA - 112, 9, 28, laranja, "meia", acesa=i == 0)
        vao(p, cx - 4, RUA - 139, 9, 15, laranja, "veneziana", peitoril=True)
    for y in (RUA - 47, RUA - 83):
        sacada_ferro(p, x + 2, y, largura - 5, (134, 82, 62), (206, 164, 88))
    cornija(p, x - 1, topo - 4, largura + 1, (236, 208, 140), False, 5)
    p.ret(cor, x, topo - 9, largura, 5)
    p.ret(clarear(cor, .4), x, topo - 10, largura, 1)
    franjas(p, x + 3, x + largura - 4, RUA - 85, 71, 3)


def predio_azul_e_branco(p, x, largura):
    """Um prédio só, pintado em duas cores: a metade azul e a metade branca."""
    topo = RUA - 150
    metade = largura // 2
    for lado, (cor, massa) in enumerate((((138, 196, 220), (226, 238, 240)), ((218, 230, 234), (242, 244, 240)))):
        a = x + lado * metade
        parede(p, a, topo, metade, RUA, cor, 15 + lado, RUA - 46)
        for i, cx in enumerate(centros(a, metade, 3)):
            vao(p, cx - 5, RUA - 37, 10, 37, (56, 98, 98), "porta" if i != 1 else "meia", moldura=massa, acesa=i == 1)
            for n, y in enumerate((RUA - 80, RUA - 113, RUA - 143)):
                alto = (24, 22, 18)[n]
                vao(p, cx - 4, y, 9, alto, (62, 114, 124), "vidro", moldura=massa, acesa=(i * 2 + n + lado) % 4 == 0,
                    volta=1, cimalha=n < 2)
        balaustrada(p, a + 1, RUA - 50, metade - 3, massa)
        for y in (RUA - 88, RUA - 121):
            balaustrada(p, a + 4, y, metade - 9, massa, 5)
        for b in (a, a + metade - 5):
            pilastra(p, b, topo + 3, RUA - 52, massa)
        cornija(p, a, topo - 4, metade, massa, True, 5)
        balaustrada(p, a, topo - 4, metade, massa, 7, False)


def predio_rosa(p, x, largura):
    """Rosa-claro e liso, na esquina da Praça do Arsenal."""
    cor, massa = (224, 194, 202), (236, 216, 218)
    topo = RUA - 136
    parede(p, x, topo, largura, RUA, cor, 17)
    vao(p, x + 7, RUA - 37, 13, 37, (92, 70, 74), "porta", moldura=massa)
    vao(p, x + 28, RUA - 37, 12, 37, (92, 70, 74), "aberta", moldura=massa, acesa=True)
    for n, y in enumerate((RUA - 82, RUA - 122)):
        for i in (0, 1):
            vao(p, x + 9 + i * 21, y, 11, 22, (122, 66, 72), "vidro", moldura=massa, peitoril=True, acesa=i == n,
                linhas=8)
    cornija(p, x, RUA - 49, largura, massa, False, 5)
    cornija(p, x, RUA - 91, largura, massa, False, 3)
    for a in (x, x + largura - 5):
        pilastra(p, a, topo + 3, RUA - 50, massa)
    cornija(p, x - 1, topo - 4, largura + 2, massa, True, 6)
    p.ret(cor, x, topo - 9, largura, 5)
    p.ret(clarear(massa, .5), x, topo - 10, largura, 1)


def torre_malakoff(p, cx, base):
    """O portão do antigo Arsenal da Marinha, com relógio e cúpula de observatório."""
    creme, branco = (226, 214, 172), (236, 232, 218)
    x, largura = cx - 51, 102
    topo = base - 58
    parede(p, x, topo, largura, base, creme, 30)
    p.ret(branco, cx - 28, topo, 56, 58)
    for a in (x, x + 13, cx - 28, cx + 25, x + largura - 17, x + largura - 4):
        pilastra(p, a, topo + 3, base, branco, 3)
    for lado in (-1, 1):                            # janelas do corpo e as faixas de exposição
        a = cx + lado * 42 - 4
        vao(p, a, base - 52, 8, 17, (74, 84, 96), "vidro", True, branco, volta=1, linhas=4, acesa=lado < 0)
        vao(p, a, base - 26, 8, 16, (74, 84, 96), "vidro", True, branco, volta=1, linhas=4)
        a = cx + lado * 21 - 4
        p.ret(((96, 140, 118), (172, 90, 82))[lado > 0], a, base - 46, 9, 30)
        p.ret((220, 206, 170), a + 2, base - 42, 5, 6)
        for j in (34, 31, 28):
            p.ret((220, 206, 170), a + 2, base - j, 5, 1)
    # portão monumental de ferro
    for r, cor in ((14, escurecer(creme, .78)), (13, branco), (11, creme), (10, (84, 92, 108))):
        p.disco(cor, (cx, base - 24), r)
        p.ret(cor, cx - r, base - 24, 2 * r + 1, 24)
    for i in range(-9, 10, 3):
        p.ret((52, 56, 72), cx + i, base - 23 - round(math.sqrt(100 - i * i)) + 2, 1, 40)
    p.ret((52, 56, 72), cx - 10, base - 23, 21, 2)
    p.ret((52, 56, 72), cx - 10, base - 10, 21, 1)
    p.ret((116, 158, 116), cx - 9, base - 4, 18, 4)
    cornija(p, x - 2, topo - 4, largura + 4, branco, False, 5)
    p.ret(creme, x, topo - 8, largura, 4)
    p.ret(branco, x - 1, topo - 9, largura + 2, 1)
    # a torre
    a, alto = cx - 27, 68
    teto = topo - 8 - alto
    parede(p, a, teto, 54, topo - 8, creme, 31)
    p.ret(branco, a + 11, teto, 32, alto)
    p.ret(escurecer(creme, .8), a + 43, teto, 1, alto)
    p.ret((178, 160, 128), cx - 2, topo - 14, 5, 5)  # brasão
    cornija(p, a, teto + 47, 54, branco, False, 3)
    for y in (teto + 31, teto + 51):
        for lado in (-1, 1):
            vao(p, cx + lado * 7 - 3, y, 7, 12, (70, 80, 92), "vidro", True, creme, volta=1, linhas=4,
                acesa=(y == teto + 31) == (lado > 0))
    p.disco(escurecer(creme, .8), (cx, teto + 17), 9)
    p.disco((244, 240, 226), (cx, teto + 17), 8)
    for i in range(-7, 8):                          # o mostrador acende
        for j in range(-7, 8):
            if i * i + j * j <= 50:
                p.ponto((244, 240, 226), cx + i, teto + 17 + j, (255, 244, 204))
    for i in range(12):
        g = math.radians(i * 30)
        p.ponto((86, 80, 96), cx + round(6 * math.sin(g)), teto + 17 - round(6 * math.cos(g)))
    p.ret((60, 54, 72), cx, teto + 13, 1, 5)
    p.ret((60, 54, 72), cx, teto + 17, 4, 1)
    cornija(p, a - 2, teto - 4, 58, branco, False, 5)
    for i, b in enumerate((a - 3, a + 5, a + 43, a + 51)):              # palmetas dos cantos
        alto = 7 if i in (0, 3) else 4
        p.ret(branco, b, teto - 4 - alto, 6, alto)
        p.ret(clarear(branco, .5), b, teto - 4 - alto, 1, alto)
        p.ret(escurecer(branco, .76), b + 5, teto - 4 - alto, 1, alto)
        p.ret(branco, b + 2, teto - 5 - alto, 2, 1)
    for j in range(12):                             # cúpula metálica
        meia = round(14 * math.sqrt(1 - (j / 12.2) ** 2))
        for i in range(-meia, meia + 1):
            luz = -i / 14 + j / 18
            tom = (176, 194, 206) if luz > .6 else (136, 158, 180) if luz > 0 else (104, 124, 152)
            p.ponto(escurecer(tom, .84) if i % 7 == 0 else tom, cx + i, teto - 5 - j)
    p.ret((110, 118, 140), cx, teto - 22, 1, 6)


# ---------------------------------------------------------------- plantas e praça
VERDES = ((44, 84, 70), (58, 110, 76), (86, 142, 84), (128, 176, 98))


def folhagem(q, cachos, semente, tons=VERDES):
    """Copa feita de cachos: cada um tem luz em cima, à esquerda, e folhas soltas na beira."""
    sorteio = random.Random(semente)
    for cx, cy, r in cachos:
        for dy in range(-r - 1, r + 2):
            for dx in range(-r - 1, r + 2):
                d = math.hypot(dx, dy * 1.15) / r
                if d > 1.05 or d > .84 and sorteio.random() < .45:
                    continue
                ruido = random.Random((cx + dx) // 2 * 733 + (cy + dy) // 2 * 191 + dx % 2).random() - .5
                luz = (-dx * .45 - dy * .9) / r + ruido * .9
                tom = 3 if luz > .82 else 2 if luz > .22 else 1 if luz > -.45 else 0
                x, y = cx + dx, cy + dy
                if 0 <= x < q.get_width() and 0 <= y < q.get_height():
                    q.set_at((x, y), tons[tom])


def ficus(semente, largura=140, altura=150):
    """As árvores enormes da rua: vários troncos torcidos e juntos, raízes que descem e copa larga."""
    q = tela(largura, altura)
    sorteio = random.Random(semente)
    casca = ((80, 66, 68), (108, 88, 82), (134, 112, 98), (156, 134, 114))
    meio, base = largura // 2, altura - 1
    abre = largura / 140
    # (até onde vai, quanto se torce, grossura, onde nasce)
    for alvo, curva, grosso, pe in ((-44, -5, 4, -5), (42, 6, 4, 5), (-10, 6, 4, -1), (24, -7, 4, 3), (-24, 4, 4, -3)):
        for passo in range(90):
            t = passo / 89
            x = meio + pe + alvo * abre * t ** 2.1 + curva * math.sin(t * 6)
            w = grosso * (1.15 - t * .75)
            for i in range(-round(w), round(w) + 1):
                tom = 2 if i < -w * .35 else 1 if i < w * .35 else 0
                if (passo // 2 + i * 2) % 9 == 0:
                    tom = max(0, tom - 1)
                elif i == -round(w) and passo % 7 < 4:
                    tom = 3
                q.set_at((round(x + i), base - passo), casca[tom])
    for pe, alto in ((-15, 5), (-11, 9), (-6, 13), (-1, 9), (4, 14), (9, 10), (14, 5)):     # raízes no pé
        for j in range(alto):
            largo = 2 if j < alto * .6 else 1
            x = meio + pe - round(j * pe / 26)
            for i in range(-largo, largo + 1):
                q.set_at((x + i, base - j), casca[2 if i < 0 else 1 if i < largo else 0])
    for _ in range(8):                              # raízes aéreas
        x = meio + sorteio.randint(-24, 24)
        a = base - sorteio.randint(52, 62)
        for j in range(sorteio.randint(12, 26)):
            q.set_at((x + (j // 9) % 2, a + j), casca[1 - j % 2])
    cachos = []
    for volta, quantos in ((1, 17), (.62, 11), (.25, 5)):
        for i in range(quantos):
            g = math.tau * i / quantos + sorteio.uniform(-.12, .12)
            embaixo = .62 if math.sin(g) > 0 else 1             # a copa é mais reta embaixo
            cachos.append((round(meio + volta * math.cos(g) * (meio - 14)),
                           round(48 + volta * math.sin(g) * 34 * embaixo * (.45 + .55 * abre)), sorteio.randint(9, 13)))
    cachos.sort(key=lambda c: -c[1])
    folhagem(q, cachos, semente)
    return q


def palmeira(altura, semente, largura=70):
    """Palmeira-imperial: tronco cinza liso, palmito verde e folhas em arco."""
    q = tela(largura, altura)
    cx, base = largura // 2, altura - 1
    olho = 30
    for y in range(olho + 10, base + 1):
        t = (y - olho) / (base - olho)
        meia = 2.2 + 1.6 * math.sin(t * math.pi * .8) + (1.2 if t > .95 else 0)
        for i in range(-round(meia), round(meia) + 1):
            tom = (184, 172, 166) if i < -meia * .3 else (154, 142, 144) if i < meia * .45 else (118, 108, 122)
            q.set_at((cx + i, y), escurecer(tom, .88) if y % 7 == 0 else tom)
    for y in range(olho - 2, olho + 11):
        for i in range(-2, 3):
            q.set_at((cx + i, y), ((142, 184, 104), (110, 158, 92), (76, 122, 80))[0 if i < -1 else 1 if i < 2 else 2])
    sorteio = random.Random(semente)
    folhas = [(-24, 24), (204, 24), (4, 31), (176, 31), (26, 34), (154, 34), (47, 34), (133, 34), (68, 30),
              (112, 30), (90, 26)]
    for n, (g, longo) in enumerate(folhas):
        a = math.radians(g + sorteio.randint(-3, 3))
        escura, media, clara = VERDES[:3] if n < 4 else VERDES[1:]
        for passo in range(longo * 2):
            t = passo / (longo * 2)
            x = cx + longo * t * math.cos(a)
            y = olho - longo * t * math.sin(a) + 23 * t * t
            pende = round(7.5 * math.sin(math.pi * min(1, t * .9 + .12)))
            for j in range(pende + 1):              # folíolos caídos, com frestas entre eles
                if (passo // 2 + j // 2) % 3 != 2 or j < 2:
                    px, py = round(x + math.cos(a) * j * .5), round(y + j)
                    if 0 <= px < largura and 0 <= py < altura:
                        q.set_at((px, py), clara if j == 0 else media if j < pende * .55 else escura)
    return q


def banco_da_arvore(p, x, largura):
    """Banco de tubo vermelho que abraça o pé das árvores."""
    cor = (168, 72, 68)
    p.ret(clarear(cor, .3), x, RUA - 9, largura, 1)
    p.ret(cor, x, RUA - 8, largura, 2)
    p.ret(escurecer(cor, .7), x, RUA - 6, largura, 1)
    for i in (x + 3, x + largura // 3, x + 2 * largura // 3, x + largura - 5):
        p.ret(cor, i, RUA - 5, 2, 7)
        p.ret(escurecer(cor, .7), i + 1, RUA - 5, 1, 7)


def barraquinha(p, x, cor, semente):
    """Feirinha de domingo: toldo de lona listrada e artesanato na mesa."""
    sorteio = random.Random(semente)
    for i in (x + 2, x + 24):
        p.ret((150, 146, 158), i, RUA - 25, 1, 27)
    for i in range(27):
        faixa = cor if i // 4 % 2 == 0 else (228, 222, 210)
        p.ret(faixa, x + i, RUA - 31 + (i < 2 or i > 24), 1, 7)
        p.ret(escurecer(faixa, .8), x + i, RUA - 24, 1, 2 if i // 4 % 2 == 0 else 1)
    for i in range(x + 5, x + 22, 4):               # peças penduradas
        p.ret(sorteio.choice(((176, 112, 82), (120, 146, 150), (190, 156, 96))), i, RUA - 21, 2, sorteio.randint(3, 5))
    p.ret((178, 140, 112), x + 1, RUA - 10, 25, 2)
    p.ret((150, 108, 104), x + 2, RUA - 8, 23, 9)
    p.ret((128, 90, 92), x + 2, RUA - 8, 23, 1)
    for i in range(x + 4, x + 23, 4):
        p.ret(sorteio.choice(((176, 112, 82), (186, 166, 130), (112, 134, 142))), i, RUA - 13, 3, 3)


def praca_do_arsenal(p, x, largura):
    """Jardim, palmeiras-imperiais e a Torre Malakoff no fim da rua."""
    base = RUA
    torre_malakoff(p, x + largura // 2, base - 7)
    for i in range(x, x + largura):                 # gramado e canteiro
        alto = 7 + (i * 7 % 5 == 0)
        p.ret((112, 158, 88), i, base - alto, 1, 2)
        p.ret((86, 134, 80), i, base - alto + 2, 1, alto - 2)
    copa = tela(largura, 80)
    folhagem(copa, [(4, 44, 9), (13, 50, 8), (10, 40, 7), (largura - 12, 52, 8), (largura - 5, 46, 9)], 5)
    for a in (8, largura - 8):
        ret(copa, (96, 78, 76), a, 52, 3, 28)
    p.colar(copa, x, base - 84)
    for a in (x - 29, x + largura - 41):
        p.colar(palmeira(150, a), a, base - 150)
    barraquinha(p, x + 12, (176, 92, 82), 1)
    barraquinha(p, x + largura - 39, (94, 138, 148), 2)
    a = x + largura // 2 - 13                       # banco da praça
    p.ret((132, 98, 84), a, base - 8, 26, 2)
    p.ret((110, 80, 76), a, base - 4, 26, 2)
    for i in (a + 2, a + 22):
        p.ret((84, 78, 92), i, base - 8, 2, 8)


def calcada(p):
    """Pedra portuguesa da calçada, vista de raspão, com o meio-fio de lioz."""
    for x in range(LARGURA_FUNDO):
        onda = math.sin(x * math.tau / 20)
        for y in range(RUA, ALTURA_FUNDO):
            j = y - RUA
            if j >= 5:
                cor = (196, 184, 172) if j == 5 else (158, 146, 146)
                if x % 20 == 0:
                    cor = (138, 126, 132)
            elif j == 0:
                cor = (152, 144, 148)               # sombra no pé das paredes
            else:
                cor = (196, 190, 184) if (x + j) % 3 else (182, 174, 172)
                if abs(j - 2.5 - onda * 1.4) < .7:
                    cor = (158, 150, 158)
            p.ponto(cor, x, y)


LADO_DA_RUA = (
    (palacete_da_esquina, 92), (arcada_de_azulejo, 108), (predio_ocre, 46), (sobrado_vermelho, 60),
    (sobrado_turquesa, 54), (sobrado_de_madeira, 60), (sobrado_azul_claro, 56), (sobrado_colonial, 60),
    (embaixada_dos_bonecos, 66), (sobrado_de_janelas_azuis, 58), (casa_estreita, 42), (sinagoga, 158),
    (sobrado_salmao, 72), (sobrado_amarelo, 60), (predio_azul_e_branco, 104), (predio_rosa, 48),
    (praca_do_arsenal, 136),
)
_pronta = None


def luz_dos_lampioes(p):
    """A rua dourada das noites do Recife Antigo: a parte de baixo das paredes pega a luz dos postes."""
    praca = LARGURA_FUNDO - LADO_DA_RUA[-1][1]
    for x in range(LARGURA_FUNDO):
        for y in range(36, ALTURA_FUNDO):
            cor = p.q.get_at((x, y))
            if cor[3] and not p.l.get_at((x, y))[3]:
                pontilhado = (x % 2) * 6 + (y % 2) * 9
                forca = min(5, (y - 70 + pontilhado) // 24)
                if praca + 17 < x < LARGURA_FUNDO - 17:         # a Malakoff tem refletores próprios
                    forca = min(8, 2 + (y - 40 + pontilhado) // 18)
                if forca > 0:
                    p.l.set_at((x, y), (min(255, int(cor[0] * 1.06)), int(cor[1] * .80), int(cor[2] * .52),
                                        18 + forca * 18))


def pintar():
    global _pronta
    if _pronta:
        return _pronta
    p = Pintura(LARGURA_FUNDO, ALTURA_FUNDO)
    x = 0
    lugar = {}
    for construir, largura in LADO_DA_RUA:
        construir(p, x, largura)
        lugar[construir.__name__] = x
        x += largura
    assert x == LARGURA_FUNDO, x
    calcada(p)
    for nome, dx, semente, copa in (("predio_ocre", 23, 11, 136), ("sobrado_colonial", 2, 12, 96),
                                 ("predio_azul_e_branco", 54, 14, 124)):
        centro = lugar[nome] + dx
        banco_da_arvore(p, centro - 24, 48)
        p.colar(ficus(semente, copa), centro - copa // 2, RUA - 146)
    p.colar(palmeira(158, 3), lugar["arcada_de_azulejo"] - 35, RUA - 155)
    # um véu leve em tudo, para os personagens e as moedas saltarem mais
    for x in range(LARGURA_FUNDO):
        for y in range(ALTURA_FUNDO):
            cor = p.q.get_at((x, y))
            if cor[3]:
                p.q.set_at((x, y), misturar(cor[:3], (190, 178, 186), .10 if y < 84 else .15))
    luz_dos_lampioes(p)
    _pronta = p
    return p


def fundo():
    return pintar().q


def luzes_fundo():
    return pintar().l


# ---------------------------------------------------------------- lá atrás
_longe = None


def pintar_longe():
    """Por cima dos telhados: o casario, as torres da Madre de Deus, os prédios do Cais do Apolo e o porto."""
    global _longe
    if _longe:
        return _longe
    altura = 172
    p = Pintura(LARGURA_LONGE, altura)
    sorteio = random.Random(77)
    base = altura
    claro, medio, escuro, janela = (196, 208, 226), (176, 190, 214), (156, 172, 202), (140, 158, 192)

    def acende(chance):
        return (240, 196, 130) if sorteio.random() < chance else None

    def torre_moderna(x, w, h, passo, lamina):
        p.ret(claro, x, base - h, w, h)
        p.ret(escuro, x + w - max(3, w // 5), base - h, max(3, w // 5), h)
        p.ret(clarear(claro, .4), x, base - h, w, 1)
        for y in range(base - h + 5, base - 20, passo):
            if lamina:                              # faixas de janela
                p.ret(janela, x + 2, y, w - 4, 2)
                for i in range(x + 2, x + w - 4, 5):
                    luz = acende(.3)
                    for k in range(4):
                        for j in range(2):
                            if luz:
                                p.ponto(janela, i + k, y + j, luz)
            else:
                for i in range(x + 3, x + w - 3, 5):
                    luz = acende(.3)
                    for k in range(2):
                        for j in range(3):
                            p.ponto(janela, i + k, y + j, luz)

    def casario(x, w, h):
        cor = sorteio.choice((claro, medio, (204, 204, 216), (188, 206, 218)))
        p.ret(cor, x, base - h, w, h)
        p.ret(clarear(cor, .4), x - 1, base - h, w + 2, 2)
        p.ret(escurecer(cor, .88), x + w - 2, base - h + 2, 2, h)
        for y in range(base - h + 8, base - 12, 17):
            for i in range(x + 4, x + w - 5, 8):
                luz = acende(.25)
                for k in range(3):
                    for j in range(8):
                        p.ponto(janela, i + k, y + j, luz)

    torre_moderna(70, 34, 150, 6, True)             # a prefeitura e os vizinhos do Cais do Apolo
    torre_moderna(112, 24, 132, 7, False)
    torre_moderna(410, 28, 158, 7, False)
    torre_moderna(446, 36, 138, 6, True)
    torre_moderna(770, 26, 146, 7, False)
    x = 0
    while x < LARGURA_LONGE:
        w = min(sorteio.randint(26, 46), LARGURA_LONGE - x)
        if LARGURA_LONGE - x - w < 26:
            w = LARGURA_LONGE - x
        casario(x, w, sorteio.randint(74, 104))
        x += w
    # Igreja da Madre de Deus: frontão curvo entre duas torres
    cx = 270
    p.ret(claro, cx - 32, base - 122, 64, 122)
    p.ret(medio, cx + 27, base - 122, 5, 122)
    for lado in (-1, 1):
        a = cx + lado * 24 - 8
        p.ret(claro, a, base - 142, 16, 40)
        p.ret(escuro, a + 13, base - 142, 3, 40)
        p.ret(clarear(claro, .4), a - 1, base - 143, 18, 2)
        p.ret(clarear(claro, .4), a - 1, base - 122, 18, 2)
        p.ret(janela, a + 5, base - 137, 5, 11)
        for j in range(12):
            meia = round(7 * math.sqrt(1 - (j / 12.5) ** 2))
            p.ret(medio, a + 8 - meia, base - 144 - j, 2 * meia, 1)
        p.ret(escuro, a + 7, base - 163, 1, 8)
    for i in range(-15, 16):
        h = round(13 * math.cos(i / 15 * math.pi / 2) ** .6)
        p.ret(claro, cx + i, base - 122 - h, 1, h)
        p.ponto(clarear(claro, .5), cx + i, base - 123 - h)
    p.ret(escuro, cx, base - 145, 1, 9)
    p.ret(escuro, cx - 2, base - 142, 5, 1)
    for i in (-12, -2, 8):
        p.ret(janela, cx + i, base - 112, 5, 13)
    # palacete de cúpula, como os da Praça do Marco Zero
    cx = 600
    p.ret(claro, cx - 40, base - 116, 80, 116)
    p.ret(clarear(claro, .4), cx - 42, base - 118, 84, 2)
    for i in range(-36, 36, 8):
        for y in (base - 110, base - 92):
            luz = acende(.4)
            for k in range(4):
                for j in range(10):
                    p.ponto(janela, cx + i + k, y + j, luz)
    p.ret(medio, cx - 14, base - 128, 28, 10)
    for j in range(17):
        meia = round(14 * math.sqrt(1 - (j / 17.5) ** 2))
        p.ret(escuro, cx - meia, base - 129 - j, 2 * meia, 1)
        p.ret(medio, cx - meia, base - 129 - j, meia, 1)
    p.ret(escuro, cx, base - 154, 1, 9)
    # guindastes e silos do Porto do Recife
    for a in (690, 726):
        p.ret(escuro, a, base - 138, 2, 60)
        p.ret(escuro, a + 10, base - 138, 2, 60)
        for y in range(base - 134, base - 80, 10):
            p.linha(escuro, (a, y), (a + 11, y + 9))
        p.ret(medio, a - 1, base - 144, 14, 7)
        p.linha(escuro, (a + 6, base - 144), (a - 22, base - 164), 2)
        p.linha(escuro, (a - 22, base - 164), (a - 22, base - 134))
    for a in range(850, 906, 14):
        p.ret(claro, a, base - 128, 13, 128)
        p.ret(clarear(claro, .35), a + 2, base - 128, 3, 128)
        p.ret(escuro, a + 10, base - 128, 3, 128)
    p.ret(medio, 850, base - 134, 55, 7)
    # copas distantes
    copa = tela(LARGURA_LONGE, altura)
    tons = ((132, 164, 172), (146, 178, 180), (160, 192, 186), (176, 204, 194))
    cachos = [(a, base - 62 - sorteio.randint(0, 14), sorteio.randint(9, 14)) for a in range(16, LARGURA_LONGE - 12, 15)
              if a % 220 < 130]
    folhagem(copa, cachos, 9, tons)
    p.colar(copa, 0, 0)
    _longe = p
    return p


def longe():
    return pintar_longe().q


def luzes_longe():
    return pintar_longe().l


# ---------------------------------------------------------------- chão
def piso():
    """Paralelepípedos gastos com o trilho do bonde; embaixo, areia e restos de muro de tijolo holandês."""
    blocos = 8
    largura = 16 * blocos
    q = tela(largura, 46)
    sorteio = random.Random(1636)
    junta = (82, 74, 90)
    q.fill((126, 100, 92))
    ret(q, junta, 0, 0, largura, 15)
    tons = ((156, 148, 160), (142, 134, 150), (168, 158, 164), (150, 138, 144), (134, 128, 148))
    for y, alto in ((0, 4), (4, 4), (10, 4)):
        x = -sorteio.randint(1, 5)
        inicio = x
        while x < largura + inicio:
            w = sorteio.randint(8, 12)
            if largura + inicio - x - w < 8:
                w = largura + inicio - x
            cor = sorteio.choice(tons)
            for i in range(w - 1):
                px = (x + i) % largura
                for j in range(alto - 1):
                    if j and i in (0, w - 2) and sorteio.random() < .4:
                        continue
                    tom = clarear(cor, .5) if j == 0 and y == 0 else clarear(cor, .22) if j == 0 else (
                        escurecer(cor, .84) if j == alto - 2 or i == w - 2 else cor)
                    q.set_at((px, y + j), tom)
            if sorteio.random() < .3:
                q.set_at(((x + w // 2) % largura, y + 1), escurecer(cor, .78))
            x += w
    for x in range(largura):                        # na primeira linha, só uma frestinha entre as pedras
        if q.get_at((x, 0))[:3] == junta:
            q.set_at((x, 0), (156, 146, 158))
    ret(q, (182, 184, 198), 0, 8, largura, 1)       # trilho do bonde: aço polido e sulco
    ret(q, (60, 54, 72), 0, 9, largura, 1)
    ret(q, (52, 44, 62), 0, 14, largura, 1)
    for x in range(largura):                        # cama de areia
        for y in range(15, 19):
            q.set_at((x, y), (190, 160, 126) if (x * 5 + y * 3) % 11 else (164, 134, 110))
        q.set_at((x, 19 + (x * 7 % 16 < 7)), (150, 120, 104))
    for _ in range(34):                             # terra com pedrinhas
        x, y = sorteio.randrange(largura - 4), sorteio.randint(21, 43)
        ret(q, sorteio.choice(((108, 84, 82), (144, 116, 102), (112, 90, 88))), x, y, sorteio.randint(2, 4), 2)
    for a, fiadas in ((34, 4),):                    # muro antigo: tijolinhos estreitos, amarelos e vermelhos
        for f in range(fiadas):
            for t in range((4, 6, 7, 9)[f]):
                x = a - (0, 4, 8, 12)[f] + t * 8
                cor = sorteio.choice(((156, 98, 82), (166, 126, 96), (146, 90, 80)))
                ret(q, cor, x, 27 + f * 4, 7, 3)
                ret(q, clarear(cor, .18), x, 27 + f * 4, 7, 1)
    for x, y in ((14, 30), (112, 34), (100, 26), (6, 40)):    # conchas do aterro
        ret(q, (214, 200, 182), x, y, 3, 1)
        ret(q, (180, 164, 152), x, y + 1, 2, 1)
    for x in range(largura):
        for y in range(42, 46):
            q.set_at((x, y), escurecer(q.get_at((x, y)), .86))
    lista = [q.subsurface((i * 16, 0, 16, 46)).copy() for i in range(blocos)]
    return lista + [ponta_quebrada(lista[0])]


# ---------------------------------------------------------------- enfeites
def boneco_gigante():
    """Calunga de Olinda inventada: cabeção de papel machê, flores no cabelo e vestido de chita."""
    q = tela(56, 90)
    pele, pele_e, pele_c = (190, 122, 84), (156, 92, 72), (216, 152, 108)
    cabelo = (66, 44, 60)
    for x in (22, 31):                              # pernas de quem carrega
        ret(q, (72, 84, 138), x, 78, 5, 9)
        ret(q, (238, 234, 226), x - 1, 87, 7, 2)
    # vestido rodado
    for y in range(44, 80):
        meia = round(11 + (y - 44) * .27)
        for i in range(-meia, meia):
            prega = (i + 40) % 7
            tom = (222, 74, 82) if prega < 4 else (196, 58, 74) if prega < 6 else (164, 44, 68)
            q.set_at((28 + i, y), tom)
    sorteio = random.Random(5)
    for y in range(50, 76, 7):                      # flores da chita
        meia = round(9 + (y - 44) * .25)
        for x in range(28 - meia + (y // 7 % 2) * 4, 28 + meia - 2, 8):
            cor = sorteio.choice(((255, 214, 84), (250, 246, 236), (244, 150, 190)))
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                q.set_at((x + dx, y + dy), cor)
            q.set_at((x, y), (232, 140, 52))
            q.set_at((x + 2, y + 1), (86, 160, 96))
    for i in range(-20, 20):                        # babado de renda
        ret(q, (250, 244, 230) if i % 4 else (212, 200, 206), 28 + i, 78 + abs(i % 4 - 2) // 2, 1, 3)
    # braços compridos e soltos
    for lado in (-1, 1):
        for j in range(26):
            x = 28 + lado * (13 + round(j * .32))
            ret(q, (250, 206, 84) if j < 9 else pele, x - 2, 45 + j, 5, 1)
            ret(q, (218, 160, 56) if j < 9 else pele_e, x + 2, 45 + j, 1, 1)
        x = 28 + lado * 22
        ret(q, pele, x - 3, 70, 6, 5)
        ret(q, pele_e, x - 3, 74, 6, 1)
        ret(q, (255, 214, 84), x - 3, 68, 6, 1)
    ret(q, (250, 206, 84), 18, 43, 20, 4)           # gola
    ret(q, (255, 236, 170), 18, 43, 20, 1)
    # cabeça
    pygame.draw.ellipse(q, cabelo, (10, 6, 36, 36))
    pygame.draw.ellipse(q, pele, (13, 10, 30, 34))
    pygame.draw.ellipse(q, pele_e, (31, 18, 12, 22))
    pygame.draw.ellipse(q, pele, (13, 10, 26, 34))
    pygame.draw.ellipse(q, pele_c, (16, 14, 10, 12))
    pygame.draw.ellipse(q, cabelo, (12, 6, 32, 9))
    ret(q, (96, 66, 82), 18, 8, 12, 1)
    for x in (17, 31):                              # olhos grandes pintados, de sobrancelha arqueada
        pygame.draw.ellipse(q, (250, 248, 240), (x, 20, 8, 8))
        ret(q, (72, 48, 60), x + 3, 22, 3, 5)
        q.set_at((x + 3, 23), (255, 255, 255))
        ret(q, (112, 176, 206), x + 1, 19, 6, 1)
        ret(q, (72, 44, 58), x + 1, 20, 6, 1)
        ret(q, cabelo, x + 2, 16, 4, 1)
        ret(q, cabelo, x, 17, 2, 1)
        ret(q, cabelo, x + 6, 17, 2, 1)
    ret(q, pele_e, 27, 27, 3, 4)
    ret(q, pele_c, 26, 27, 1, 4)
    for x in (15, 35):
        ret(q, (226, 112, 100), x, 30, 5, 3)
    ret(q, (188, 42, 62), 20, 33, 2, 2)             # sorrisão, com os cantos para cima
    ret(q, (188, 42, 62), 35, 33, 2, 2)
    ret(q, (188, 42, 62), 21, 34, 15, 4)
    ret(q, (255, 252, 244), 22, 34, 13, 2)
    ret(q, (188, 42, 62), 23, 38, 11, 1)
    ret(q, (188, 42, 62), 25, 39, 7, 1)
    for x in (11, 44):                              # brincos
        ret(q, (255, 214, 84), x, 30, 2, 5)
        ret(q, (222, 156, 40), x, 34, 2, 1)
    for x, y, cor in ((13, 9, "Y"), (20, 5, "P"), (28, 4, "W"), (36, 6, "O"), (43, 10, "B")):
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            pygame.draw.circle(q, CORES[cor], (x + dx, y + dy), 1)
        ret(q, "R" if cor != "O" else "Y", x - 1, y - 1, 2, 2)
        ret(q, "g", x + 3, y + 3, 2, 1)
    return contornar(q)


def antonio_maria():
    """O bronze do Circuito da Poesia: o cronista Antônio Maria, de paletó, na mesa vermelha."""
    q = tela(68, 50)
    claro, medio, escuro, fundo_ = (206, 174, 130), (164, 130, 96), (120, 92, 78), (82, 62, 66)
    verm, verm_c, verm_e = (206, 58, 62), (236, 100, 92), (150, 38, 54)
    # banquinho e corpo sentado
    ret(q, verm, 10, 34, 13, 15)
    ret(q, verm_c, 10, 34, 13, 1)
    ret(q, verm_e, 20, 35, 3, 14)
    pygame.draw.polygon(q, medio, [(10, 17), (24, 16), (26, 34), (8, 34)])
    pygame.draw.polygon(q, claro, [(10, 17), (15, 16), (13, 33), (8, 33)])
    pygame.draw.polygon(q, escuro, [(22, 17), (25, 18), (26, 34), (21, 34)])
    ret(q, claro, 17, 17, 4, 7)                     # camisa e gravata
    ret(q, escuro, 18, 18, 2, 9)
    pygame.draw.line(q, fundo_, (16, 17), (19, 27))
    pygame.draw.line(q, fundo_, (22, 17), (19, 27))
    ret(q, medio, 12, 33, 20, 6)                    # coxa, perna e sapato
    ret(q, claro, 12, 33, 19, 1)
    ret(q, escuro, 14, 38, 17, 1)
    ret(q, medio, 27, 37, 5, 11)
    ret(q, escuro, 31, 38, 1, 10)
    ret(q, escuro, 26, 46, 9, 3)
    ret(q, medio, 26, 46, 7, 1)
    pygame.draw.line(q, claro, (11, 19), (13, 28), 3)   # braço que descansa na mesa
    pygame.draw.line(q, medio, (13, 28), (31, 25), 3)
    ret(q, claro, 31, 23, 4, 3)
    pygame.draw.ellipse(q, medio, (11, 3, 13, 14))      # cabeça sorrindo
    pygame.draw.ellipse(q, claro, (12, 4, 8, 10))
    pygame.draw.arc(q, fundo_, (11, 2, 13, 10), .3, 2.9, 2)
    ret(q, fundo_, 16, 9, 2, 1)
    ret(q, fundo_, 21, 9, 2, 1)
    ret(q, escuro, 19, 10, 1, 2)
    ret(q, fundo_, 17, 13, 5, 1)
    ret(q, claro, 18, 12, 3, 1)
    # mesa de uma peça só, em arco reto
    ret(q, verm, 29, 27, 38, 5)
    ret(q, verm_c, 29, 27, 38, 1)
    ret(q, verm_e, 30, 31, 32, 1)
    ret(q, verm, 61, 27, 6, 22)
    ret(q, verm_e, 64, 30, 3, 19)
    ret(q, (246, 240, 226), 40, 25, 9, 2)           # a crônica do dia
    ret(q, (190, 184, 190), 41, 26, 6, 1)
    return contornar(q)


def totem_do_frevo():
    """Os recortes pintados que a prefeitura põe na rua: passista em cima de um pedestal estampado."""
    q = tela(50, 90)
    amarelo, marrom = (240, 196, 70), (178, 84, 52)
    for y in range(50, 89):                         # pedestal, com folhas pintadas
        for x in range(13, 37):
            u, v = (x - 13) % 12 - 6, (y - 50) % 13 - 6
            borda = abs(abs(u) * 1.25 + abs(v) - 6) < .8 or u == 0 and abs(v) < 6
            cor = marrom if borda else amarelo
            q.set_at((x, y), clarear(cor, .3) if x == 13 else escurecer(cor, .8) if x > 33 else cor)
    ret(q, (255, 228, 130), 11, 48, 28, 2)
    ret(q, (196, 140, 48), 11, 50, 28, 1)
    # a passista, de braços abertos e fita nas mãos
    pele, pele_e, azul, azul_c, azul_e = (184, 114, 78), (150, 86, 66), (66, 132, 206), (118, 178, 236), (42, 88, 160)
    ret(q, pele, 18, 38, 4, 7)
    ret(q, pele_e, 21, 38, 1, 7)
    ret(q, (244, 218, 84), 16, 45, 7, 3)
    pygame.draw.line(q, pele, (28, 37), (35, 42), 4)
    ret(q, (244, 218, 84), 35, 39, 3, 6)
    pygame.draw.polygon(q, azul, [(21, 24), (29, 24), (38, 37), (33, 40), (25, 38), (16, 40), (12, 36)])
    pygame.draw.polygon(q, azul_c, [(21, 24), (24, 24), (18, 38), (12, 36)])
    pygame.draw.polygon(q, azul_e, [(29, 25), (38, 37), (33, 40)])
    for i, (x, y) in enumerate(((17, 36), (22, 34), (27, 36), (32, 36), (24, 29), (29, 31))):
        ret(q, "RYWRYW"[i], x, y, 2, 2)
    ret(q, (226, 58, 66), 21, 17, 8, 8)
    ret(q, (250, 112, 100), 21, 17, 2, 8)
    ret(q, (255, 218, 64), 21, 23, 8, 2)
    for a, b, c in (((22, 18), (13, 15), (9, 6)), ((28, 18), (37, 14), (42, 7))):
        pygame.draw.lines(q, pele, False, (a, b, c), 3)
        pygame.draw.circle(q, pele, c, 2)
        for n, cor in enumerate("RYGB"):            # punhado de fitas
            lado = -1 if c[0] < 25 else 1
            for t in range(15):
                x = c[0] + lado * round(t * .25) + round(1.6 * math.sin(t / 2.2 + n * 1.5)) + n - 1
                if 1 <= x < 49:
                    q.set_at((x, c[1] + t + n % 2), CORES[cor])
    pygame.draw.ellipse(q, pele, (20, 6, 11, 12))
    ret(q, (72, 48, 60), 20, 6, 11, 4)
    ret(q, (72, 48, 60), 19, 8, 2, 7)
    ret(q, (72, 44, 58), 23, 12, 1, 2)
    ret(q, (72, 44, 58), 28, 12, 1, 2)
    ret(q, (255, 250, 240), 24, 15, 4, 1)
    for i in range(5):                              # coroa de flores
        ret(q, "RYPYR"[i], 19 + i * 3, 4 - (i in (1, 2, 3)), 3, 3)
        ret(q, "W", 20 + i * 3, 5 - (i in (1, 2, 3)), 1, 1)
    return contornar(q)


def estandarte():
    """Estandarte de clube de frevo: veludo, bordado de ouro e franja, preso em um pé de madeira."""
    q = tela(46, 90)
    ouro, ouro_c, ouro_e = (232, 178, 62), (255, 230, 134), (184, 124, 44)
    roxo, roxo_c, roxo_e = (124, 52, 132), (154, 78, 160), (92, 38, 108)
    ret(q, (140, 92, 62), 22, 8, 3, 78)             # haste e pé
    ret(q, (178, 124, 82), 22, 8, 1, 78)
    pygame.draw.lines(q, (120, 78, 58), False, [(12, 88), (23, 80), (34, 88)], 3)
    pygame.draw.circle(q, ouro, (23, 5), 3)
    ret(q, ouro_c, 21, 3, 2, 2)
    ret(q, ouro_e, 2, 11, 42, 3)
    ret(q, ouro_c, 2, 11, 42, 1)
    for x in (2, 43):
        pygame.draw.circle(q, ouro, (x, 12), 2)
    for x in range(4, 42):                          # pano com três pontas
        fim = 60 - round(5 * abs(math.sin((x - 4) / 38 * math.pi * 3))) + 5
        for y in range(14, fim):
            prega = (x + (y // 14)) % 12
            q.set_at((x, y), roxo_c if prega < 3 else roxo_e if prega > 9 else roxo)
        ret(q, ouro, x, fim, 1, 2)
        ret(q, ouro_c if x % 2 else ouro_e, x, fim + 2, 1, 3)
    for x in (4, 41):
        ret(q, ouro, x, 14, 1, 48)
    ret(q, ouro, 5, 15, 36, 1)
    from fonte import criar_texto
    q.blit(criar_texto("FREVO", 1, ouro_c, None), (8, 15))
    for i in range(16):                             # sol bordado atrás da máscara
        a = math.radians(i * 22.5)
        longo = 12 if i % 2 else 9
        pygame.draw.line(q, ouro if i % 2 else ouro_e, (23, 42),
                         (23 + round(longo * math.cos(a)), 42 + round(longo * math.sin(a))))
    pygame.draw.circle(q, ouro_e, (23, 42), 8)
    pygame.draw.circle(q, (250, 244, 232), (23, 42), 7)
    pygame.draw.circle(q, (218, 208, 218), (25, 44), 5)
    pygame.draw.circle(q, (250, 244, 232), (22, 41), 6)
    for x in (18, 25):
        ret(q, (82, 50, 98), x, 39, 4, 1)
        ret(q, (82, 50, 98), x, 40, 1, 1)
        ret(q, (82, 50, 98), x + 3, 40, 1, 1)
        ret(q, (222, 70, 90), x + 1, 43, 2, 1)
    ret(q, (200, 50, 74), 19, 45, 1, 1)
    ret(q, (200, 50, 74), 27, 45, 1, 1)
    ret(q, (200, 50, 74), 20, 46, 7, 1)
    ret(q, (200, 50, 74), 21, 47, 5, 1)
    for x, cor in ((6, "R"), (40, "G")):            # fitas do travessão
        for j in range(24):
            ret(q, cor, x + round(1.5 * math.sin(j / 3)), 14 + j, 2, 1)
    return contornar(q)


def enfeites():
    return [boneco_gigante(), antonio_maria(), totem_do_frevo(), estandarte()]


# ---------------------------------------------------------------- lampião
def poste():
    """Poste de ferro fundido do Recife Antigo: coluna canelada, base larga e dois globos."""
    q = tela(28, 112)
    claro, medio, escuro = (128, 132, 150), (88, 90, 114), (58, 56, 80)

    def anel(y, meia, alto=2):
        ret(q, medio, 13 - meia, y, 2 * meia + 1, alto)
        ret(q, claro, 13 - meia, y, meia, 1)
        ret(q, escuro, 13 + meia, y, 1, alto)

    for y in range(22, 92):                         # fuste
        meia = 1 if y < 54 else 2
        for i in range(-meia, meia + 1):
            q.set_at((13 + i, y), claro if i == -meia else escuro if i == meia else medio)
    for y in range(92, 111):                        # base em sino
        meia = 3 + (y - 92) // 6
        for i in range(-meia, meia + 1):
            q.set_at((13 + i, y), claro if i < -meia + 2 else escuro if i > meia - 2 or i == 0 else medio)
    for y, meia in ((22, 3), (28, 2), (53, 3), (74, 3), (91, 4), (100, 5)):
        anel(y, meia)
    anel(108, 7, 3)
    ret(q, medio, 12, 10, 3, 12)                    # ponta do meio
    ret(q, claro, 12, 10, 1, 12)
    pygame.draw.circle(q, medio, (13, 8), 2)
    q.set_at((12, 7), claro)
    for lado in (-1, 1):                            # braços em voluta
        for t in range(10):
            x = 13 + lado * t
            y = 22 - round(3 * math.sin(t / 9 * math.pi * .5)) + (t < 3)
            ret(q, medio, x, y, 1, 2)
            q.set_at((x, y), claro)
        q.set_at((13 + lado * 4, 23), medio)
        q.set_at((13 + lado * 5, 24), medio)
        q.set_at((13 + lado * 6, 23), medio)
        cx = 13 + lado * 9
        ret(q, medio, cx - 2, 15, 5, 2)
        ret(q, claro, cx - 2, 15, 3, 1)
        ret(q, escuro, cx - 1, 17, 3, 3)
        pygame.draw.circle(q, (255, 226, 146), (cx, 10), 4)
        ret(q, (255, 226, 146), cx - 2, 14, 5, 1)
        pygame.draw.circle(q, (255, 248, 212), (cx - 1, 9), 2)
        ret(q, (236, 178, 96), cx + 3, 9, 1, 4)
        ret(q, medio, cx - 1, 5, 3, 1)
        q.set_at((cx, 4), medio)
    return contornar(q)
