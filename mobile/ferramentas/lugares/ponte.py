"""Ponte Duarte Coelho: o rio Capibaribe visto da ponte, em volta completa.

Da esquerda para a direita, a margem da Rua da Aurora (edifícios altos, Cinema São Luiz, casario,
Assembleia e Ginásio Pernambucano), a Ponte Princesa Isabel, a margem de Santo Antônio (Palácio, Teatro de
Santa Isabel, Correios e o prédio curvo da Av. Guararapes) e a Ponte da Boa Vista, que fecha a volta.
"""
import math
import random

import pygame

from lugares.comum import ALTURA_FUNDO, CONTORNO, CORES, LARGURA_FUNDO, LARGURA_LONGE
from lugares.comum import clarear, contornar, misturar, ponta_quebrada, ret, tela

NADA = (0, 0, 0, 0)
RUA = 144               # linha do fundo onde os prédios encostam no chão
VIDRO = (78, 100, 126)
AMBAR = [(255, 206, 112), (255, 224, 150), (250, 184, 92)]


def tom(cor, quanto):
    return tuple(max(0, min(255, int(c * quanto))) for c in cor[:3])


class Folha:
    """O desenho de dia e, junto, a folha do que acende à noite. O que tampa um tampa o outro."""

    def __init__(self, largura, altura, semente):
        self.dia, self.noite = tela(largura, altura), tela(largura, altura)
        self.sorteio = random.Random(semente)

    def ret(self, cor, x, y, largura, altura):
        if largura > 0 and altura > 0:
            pygame.draw.rect(self.dia, cor, (x, y, largura, altura))
            pygame.draw.rect(self.noite, NADA, (x, y, largura, altura))

    def ponto(self, cor, x, y):
        self.ret(cor, x, y, 1, 1)

    def linha(self, cor, a, b, grossura=1):
        pygame.draw.line(self.dia, cor, a, b, grossura)
        pygame.draw.line(self.noite, NADA, a, b, grossura)

    def forma(self, cor, pontos):
        pygame.draw.polygon(self.dia, cor, pontos)
        pygame.draw.polygon(self.noite, NADA, pontos)

    def luz(self, cor, x, y, largura=1, altura=1):
        pygame.draw.rect(self.noite, cor, (x, y, largura, altura))

    def talvez_luz(self, chance, x, y, largura, altura):
        if self.sorteio.random() < chance:
            cor = self.sorteio.choice(AMBAR)
            self.luz(cor, x, y, largura, altura)
            if altura > 3:                          # a parte de baixo da janela fica mais escura
                self.luz(tom(cor, .86), x, y + altura - 1, largura, 1)

    def fechar(self, qual, largura):
        """Dobra a sobra da direita para o começo, e a emenda casa."""
        pronta = tela(largura, qual.get_height())
        pronta.blit(qual, (0, 0))
        pronta.blit(qual, (-largura, 0))
        return pronta


# ---------------------------------------------------------------- peças
LETRAS = {
    "C": ("###", "#..", "#..", "#..", "###"), "I": ("#", "#", "#", "#", "#"),
    "N": ("#..#", "##.#", "#.##", "#..#", "#..#"), "E": ("###", "#..", "##.", "#..", "###"),
    "M": ("#...#", "##.##", "#.#.#", "#...#", "#...#"), "A": (".#.", "#.#", "###", "#.#", "#.#"),
    "S": ("###", "#..", "###", "..#", "###"), "O": ("###", "#.#", "#.#", "#.#", "###"),
    "L": ("#..", "#..", "#..", "#..", "###"), "U": ("#.#", "#.#", "#.#", "#.#", "###"),
    "Z": ("###", "..#", ".#.", "#..", "###"),
}


def escrever(d, texto, x, y, cor, luz):
    """Letrinhas de 5 pontos de altura, para o letreiro do cinema."""
    for letra in texto:
        if letra == " ":
            x += 2
            continue
        linhas = LETRAS["A" if letra == "Ã" else letra]
        pontos = [(x + i, y + j) for j, linha in enumerate(linhas) for i, c in enumerate(linha) if c == "#"]
        if letra == "Ã":
            pontos += [(x, y - 1), (x + 1, y - 2), (x + 2, y - 1)]
        for px, py in pontos:
            d.ponto(cor, px, py)
            d.luz(luz, px, py)
        x += len(linhas[0]) + 1


def parede(d, x, w, h, cor, base=RUA):
    """Parede com luz à esquerda, sombra à direita, rodapé e umas manchas de reboco."""
    y = base - h
    d.ret(cor, x, y, w, h)
    for _ in range(w * h // 60):
        d.ret(tom(cor, .95), x + d.sorteio.randrange(max(1, w - 3)), y + d.sorteio.randrange(h), 3, 1)
    d.ret(clarear(cor, .35), x, y, 1, h)
    d.ret(tom(cor, .84), x + w - 2, y, 2, h)
    d.ret(tom(cor, .72), x, base - 2, w, 2)


def cornija(d, x, y, w, cor):
    d.ret(clarear(cor, .55), x - 1, y, w + 2, 1)
    d.ret(clarear(cor, .25), x, y + 1, w, 1)
    d.ret(tom(cor, .76), x, y + 2, w, 1)


def janela(d, x, y, w, h, moldura, vidro=VIDRO, arco=True, chance=.55, porta=False):
    """Janela de casarão: moldura clara, arco, folhas com travessa e luz à noite."""
    d.ret(moldura, x - 1, y + 1, w + 2, h)
    d.ret(moldura, x, y, w, 1)
    alto = y + 1
    d.ret(vidro, x, alto, w, h - (0 if porta else 1))
    if arco:
        d.ponto(moldura, x, alto)
        if w > 2:
            d.ponto(moldura, x + w - 1, alto)
    d.ret(tom(vidro, .78), x, alto + (1 if arco else 0), 1, h - 2)
    if h > 6:
        d.ret(misturar(vidro, moldura, .55), x, alto + 3, w, 1)
    if chance:
        d.talvez_luz(chance, x, alto + 1, w, h - (2 if not porta else 1))
    if not porta:
        d.ret(tom(moldura, .8), x - 1, y + h, w + 2, 1)


def sacada(d, x, y, w):
    """Guarda-corpo de ferro sobre uma laje fininha de pedra."""
    d.ret((70, 72, 92), x, y, w, 1)
    for i in range(0, w, 2):
        d.ret((92, 94, 112), x + i, y + 1, 1, 2)
    d.ret((232, 228, 218), x - 1, y + 3, w + 2, 1)
    d.ret((140, 136, 148), x, y + 4, w, 1)


def telhado(d, x, y, w, h, recuo=3):
    """Telha de barro, com as canaletas."""
    for i in range(h):
        aperto = round(recuo * (h - 1 - i) / max(1, h - 1))
        for px in range(x + aperto, x + w - aperto):
            canal = (px - x) % 3
            cor = ((206, 116, 78), (190, 98, 66), (160, 78, 58))[canal]
            d.ponto(tom(cor, 1 if i % 3 else .9), px, y + i)
    d.ret((222, 146, 106), x + recuo, y, w - 2 * recuo, 1)
    d.ret((124, 66, 58), x, y + h, w, 1)


def casarao(d, x, w, cor, vaos, andares, telha=0, topo="reto", moldura=(240, 236, 224), sacadas=(), vidro=VIDRO,
            arcos=True, portas=(92, 70, 68)):
    """Sobrado do casario. andares: altura de cada um, de baixo para cima. Devolve a linha do beiral."""
    altura = sum(andares) + 4
    beiral = RUA - altura
    if telha:
        telhado(d, x + 1, beiral - telha, w - 2, telha)
    parede(d, x, w, altura, cor)
    passo = (w - 2) / vaos
    largura = 4 if passo >= 8 else 3
    piso = RUA
    for n, alto in enumerate(andares):
        topo_andar = piso - alto
        if n:
            d.ret(clarear(cor, .45), x, piso, w, 1)
            d.ret(tom(cor, .85), x, piso + 1, w - 1, 1)
        for v in range(vaos):
            jx = x + 1 + round(passo * v + (passo - largura) / 2)
            if n == 0:
                janela(d, jx, topo_andar + 3, largura, alto - 4, moldura, portas if v % 2 == vaos // 2 % 2 else vidro,
                       arcos, .5, True)
            else:
                janela(d, jx, topo_andar + 3, largura, alto - 5, moldura, vidro, arcos and n < 3, .6)
        if n in sacadas:
            sacada(d, x + 1, piso - 4, w - 3)
        piso = topo_andar
    cornija(d, x, beiral, w, cor)
    if topo == "platibanda":
        d.ret(clarear(cor, .3), x, beiral - 3, w, 3)
        for i in range(2, w - 2, 4):
            d.ret(tom(cor, .82), x + i, beiral - 2, 2, 1)
        d.ret(clarear(cor, .6), x - 1, beiral - 4, w + 2, 1)
    elif topo == "curvo":                           # frontão redondo no meio
        meio = x + w // 2
        for i, meia in enumerate((3, 6, 8, w // 2 - 3, w // 2)):
            meia = min(meia, w // 2)
            d.ret(clarear(cor, .2), meio - meia, beiral - 5 + i, meia * 2, 1)
            d.ponto(clarear(cor, .65), meio - meia, beiral - 5 + i)
            d.ponto(tom(cor, .75), meio + meia - 1, beiral - 5 + i)
        d.ret(clarear(cor, .65), meio - 3, beiral - 6, 6, 1)
        d.ret(tom(cor, .75), meio - 1, beiral - 3, 2, 2)
    return beiral


def frontao(d, x, y, w, h, cor, borda):
    """Triângulo clássico, com moldura e sombra por dentro. y é a linha de baixo."""
    d.forma(borda, [(x, y), (x + w - 1, y), (x + (w - 1) / 2, y - h)])
    if h > 5:
        d.forma(cor, [(x + 5, y - 2), (x + w - 6, y - 2), (x + (w - 1) / 2, y - h + 3)])
    d.ret(clarear(borda, .4), x - 1, y, w + 2, 1)
    d.ret(tom(borda, .72), x, y + 1, w, 1)


def torre(d, x, w, h, cor, colunas, passo, chance=.4, janela_l=None, janela_a=4, vidro=(84, 104, 130), faixas=False):
    """Edifício alto: uma fileira de janelas por andar, com peitoril e aparelhos de ar."""
    parede(d, x, w, h, cor)
    vao = (w - 3) / colunas
    largura = janela_l or max(2, int(vao) - 2)
    y = RUA - h + 5
    while y < RUA - 9:
        if faixas:
            d.ret(tom(cor, .86), x + 1, y + janela_a, w - 3, 1)
        for c in range(colunas):
            jx = x + 1 + round(vao * c + (vao - largura) / 2)
            sorte = d.sorteio.random()
            tinta = vidro if sorte < .6 else tom(vidro, .82) if sorte < .85 else clarear(vidro, .28)
            d.ret(tinta, jx, y, largura, janela_a)
            d.ret(tom(vidro, .66), jx, y, largura, 1)
            if largura > 3:
                d.ret(clarear(cor, .2), jx + largura // 2, y, 1, janela_a)
            d.ret(clarear(cor, .4), jx, y + janela_a, largura, 1)
            d.talvez_luz(chance, jx, y, largura, janela_a)
            if d.sorteio.random() < .12:
                d.ret((206, 206, 208), jx, y + janela_a - 1, 2, 2)
        y += passo
    d.ret(clarear(cor, .5), x - 1, RUA - h, w + 2, 1)
    d.ret(tom(cor, .74), x, RUA - h + 1, w, 1)


def terreo(d, x, w, cor=(98, 92, 104)):
    """Lojas e pilotis no térreo dos prédios altos."""
    d.ret(cor, x, RUA - 9, w, 9)
    d.ret(tom(cor, .7), x, RUA - 8, w, 1)
    d.ret((206, 200, 196), x - 1, RUA - 10, w + 2, 2)
    for i in range(1, w - 4, 7):
        d.ret(tom(cor, .62), x + i, RUA - 7, 5, 6)
        d.talvez_luz(.45, x + i, RUA - 7, 5, 6)


# ---------------------------------------------------------------- verde
FOLHAS = [(44, 92, 74), (58, 116, 80), (80, 142, 86), (116, 170, 98)]
MANGUE = [(36, 78, 66), (50, 100, 70), (74, 126, 74), (108, 152, 84)]


def copa(d, cx, cy, rx, ry, cores=FOLHAS):
    """Copa feita de cachos: escuros embaixo e à direita, claros no alto e à esquerda."""
    for y in range(-ry, ry + 1):                    # miolo cheio, de borda recortada
        meia = round(rx * math.sqrt(max(0, 1 - (y / (ry + .5)) ** 2))) - d.sorteio.randint(0, 1)
        d.ret(cores[0], cx - meia, cy + y, meia * 2, 1)
    for _ in range(rx // 2 + 2):                    # galhos que saem do redondo
        a = d.sorteio.random() * math.tau
        px, py = round(cx + math.cos(a) * rx * .85), round(cy + math.sin(a) * ry * .8)
        d.ret(cores[0], px - 2, py - 1, 5, 2)
        d.ret(cores[1], px - 1, py - 2, 3, 1)
    for camada, quantos, sobe in ((1, .5, .25), (2, .36, .5), (3, .16, .7)):
        for _ in range(int(rx * ry * quantos)):
            a, r = d.sorteio.random() * math.tau, math.sqrt(d.sorteio.random()) * (1 - camada * .13)
            px = round(cx + (r * math.cos(a) - sobe * .28) * rx)
            py = round(cy + (r * math.sin(a) * .8 - sobe * .45) * ry)
            d.ret(cores[camada], px - 1, py, 2 if camada == 3 else 3, 1)
            if camada < 3:
                d.ret(cores[camada], px, py + 1, 2, 1)


def arvore(d, x, altura, rx, ry, cores=FOLHAS, flor=None):
    d.ret((92, 74, 72), x - 1, RUA - altura, 2, altura)
    d.ret((124, 100, 88), x - 1, RUA - altura, 1, altura)
    copa(d, x, RUA - altura, rx, ry, cores)
    for _ in range(rx if flor else 0):              # flamboyant florido
        d.ponto(flor, x + d.sorteio.randint(2 - rx, rx - 3), RUA - altura - d.sorteio.randint(0, ry - 1))


def palmeira(d, x, altura):
    """Palmeira-imperial: tronco claro e liso, palmito verde e folhas em arco."""
    alto = RUA - altura
    d.ret((168, 160, 150), x, alto + 3, 1, altura - 3)
    d.ret((122, 114, 116), x + 1, alto + 3, 1, altura - 3)
    d.ret((108, 150, 86), x, alto, 2, 4)
    for ponta, queda, cor in ((-8, 5, 1), (8, 5, 0), (-7, 0, 2), (8, 0, 1), (-4, -3, 3), (4, -3, 2), (-5, 7, 0), (5, 7, 0)):
        for i in range(1, 9):
            t = i / 8
            px, py = round(x + ponta * t), round(alto - 3 * math.sin(t * 2.2) + queda * t * t)
            d.ret(FOLHAS[cor], px, py, 1, 2 if 2 < i < 8 else 1)


def mangue(d, x1, x2, topo, fundo=157):
    """Mangue na lama da margem: copa cerrada e raízes que descem em arco até a água."""
    d.ret((110, 94, 88), x1 + 2, 153, x2 - x1 - 4, 3)
    d.ret((134, 116, 102), x1 + 4, 153, x2 - x1 - 8, 1)
    for x in range(x1 + 4, x2 - 3, 5):
        d.linha((84, 66, 62), (x, 150), (x - 2, fundo))
        d.linha((104, 82, 72), (x, 150), (x + 2, fundo - 1))
    x = x1 + 7
    while x < x2 - 5:
        alto = topo + d.sorteio.randint(-3, 3)
        copa(d, x, (alto + 152) // 2, d.sorteio.randint(7, 10), max(4, (152 - alto) // 2), MANGUE)
        x += d.sorteio.randint(7, 11)


# ---------------------------------------------------------------- margens
def cais(d, x1, x2, grama=False):
    """Rua, calçada, mureta e o muro de pedra que desce até o rio."""
    d.ret((172, 164, 166), x1, RUA, x2 - x1, 2)
    d.ret((112, 106, 122), x1, RUA + 2, x2 - x1, 3)                  # asfalto
    d.ret((206, 198, 188) if not grama else (112, 158, 92), x1, RUA + 5, x2 - x1, 1)
    d.ret((166, 154, 150), x1, RUA + 6, x2 - x1, 4)                  # muro
    d.ret((112, 104, 112), x1, RUA + 10, x2 - x1, 1)
    d.ret((90, 96, 96), x1, RUA + 11, x2 - x1, 1)                    # limo da maré
    for x in range(x1, x2):
        if x % 8 == 3:
            d.ret((138, 126, 128), x, RUA + 6, 1, 2)
        if x % 8 == 7:
            d.ret((138, 126, 128), x, RUA + 8, 1, 2)
        if x % 11 < 6 and d.sorteio.random() < .4:
            d.ponto((124, 132, 110), x, RUA + 9)


def reflexo(d, x1, x2, cor, luz=None):
    """Tracinhos de cor na água, logo abaixo da margem."""
    for y in range(157, 172, 2):
        quantos = max(1, int((x2 - x1) / 16 * (172 - y) / 11))
        for _ in range(quantos):
            comp = d.sorteio.randint(3, 7)
            x = d.sorteio.randint(x1, max(x1, x2 - comp))
            d.ret(misturar(cor, (96, 140, 176), .5), x, y, comp, 1)
            if luz and d.sorteio.random() < .5:
                d.luz(tom(luz, .62), x + 1, y, max(1, comp - 3), 1)


def lampiao(d, x):
    """Poste baixo da beira do rio, com o globo em gota."""
    d.ret((76, 80, 98), x, RUA - 13, 1, 18)
    d.ret((238, 234, 214), x - 1, RUA - 16, 3, 3)
    d.ponto((206, 202, 196), x, RUA - 17)
    d.luz((255, 238, 180), x - 1, RUA - 16, 3, 3)


def gente(d, x):
    """Foliões pequeninos no cais, de cor apagada."""
    roupa = d.sorteio.choice([(176, 104, 110), (190, 164, 100), (104, 140, 116), (106, 124, 166), (170, 116, 150)])
    pele = d.sorteio.choice([(150, 106, 84), (122, 84, 72), (184, 136, 106)])
    d.ret(pele, x, RUA - 2, 2, 2)
    d.ret(roupa, x, RUA, 2, 3)
    d.ret((82, 78, 100), x, RUA + 3, 2, 2)


def barco(d, x, y, faixa):
    """Lancha ancorada: no carnaval o rio enche delas."""
    d.ret((216, 216, 216), x, y, 17, 2)
    d.ret((188, 188, 198), x + 1, y + 2, 15, 1)
    d.ret(faixa, x + 1, y + 1, 14, 1)
    d.ret((112, 112, 134), x + 2, y + 3, 13, 1)
    d.ret((200, 202, 206), x + 6, y - 3, 6, 3)
    d.ret((92, 112, 136), x + 7, y - 2, 4, 1)
    d.ret((200, 202, 206), x + 16, y - 1, 2, 1)
    d.luz(AMBAR[0], x + 7, y - 2, 4, 1)


def baronesa(d, x, y, w):
    """Plantas aquáticas que descem o Capibaribe."""
    d.ret((62, 104, 78), x + 1, y, w - 2, 1)
    d.ret((50, 86, 76), x, y + 1, w, 1)
    for i in range(1, w - 1, 3):
        d.ponto((100, 144, 88), x + i, y - 1)


# ---------------------------------------------------------------- prédios da Rua da Aurora
def edificio_verde(d, x):
    torre(d, x, 22, 84, (106, 128, 118), 3, 7, .4, 5, 3, faixas=True)
    d.ret((88, 106, 104), x + 3, RUA - 90, 10, 6)
    d.ret((132, 152, 140), x + 3, RUA - 90, 10, 1)
    terreo(d, x, 22)


def edificio_vermelho(d, x):
    w, h = 38, 92
    torre(d, x, w, h, (216, 208, 206), 1, 7, 0, 1, 1)
    d.ret((206, 184, 180), x, RUA - h + 2, 8, h - 11)                 # lado
    for y in range(RUA - h + 5, RUA - 11, 7):
        for jx in (x + 1, x + 5):
            d.ret(VIDRO, jx, y, 2, 4)
            d.talvez_luz(.35, jx, y, 2, 4)
        for jx, larg in ((x + 16, 6), (x + 23, 6)):
            d.ret((112, 130, 150), jx, y, larg, 4)
            d.ret(tom(VIDRO, .75), jx, y, larg, 1)
            d.ret((226, 222, 218), jx + 3, y, 1, 4)
            d.ret((178, 170, 176), jx, y + 4, larg, 1)
            d.talvez_luz(.45, jx, y, larg, 4)
    for faixa in (x + 9, x + 31):                                     # as duas faixas vinho
        d.ret((158, 66, 78), faixa, RUA - h + 2, 6, h - 11)
        d.ret((182, 88, 94), faixa, RUA - h + 2, 1, h - 11)
        d.ret((126, 50, 68), faixa + 5, RUA - h + 2, 1, h - 11)
        for y in range(RUA - h + 5, RUA - 11, 7):
            d.ret((94, 74, 96), faixa + 2, y, 2, 3)
            d.talvez_luz(.3, faixa + 2, y, 2, 3)
    d.ret((190, 182, 188), x + 9, RUA - h - 4, 20, 4)
    d.ret((222, 214, 212), x + 9, RUA - h - 4, 20, 1)
    terreo(d, x, w)


def cinema_sao_luiz(d, x):
    """Edifício Duarte Coelho, creme, com o cinema no térreo e a marquise do letreiro."""
    w, h, cor = 62, 86, (226, 206, 164)
    # coroamento em degraus
    for recuo, alto in ((8, 5), (16, 10), (22, 13)):
        d.ret(tom(cor, .92), x + recuo, RUA - h - alto, w - 2 * recuo, alto)
        d.ret(clarear(cor, .4), x + recuo - 1, RUA - h - alto, w - 2 * recuo + 2, 1)
        d.ret(tom(cor, .72), x + w - recuo - 2, RUA - h - alto + 1, 2, alto - 1)
    parede(d, x, w, h, cor)
    d.ret(tom(cor, .9), x + 43, RUA - h, 19, h)                       # o lado da Conde da Boa Vista
    d.ret(tom(cor, .78), x + 43, RUA - h, 1, h)
    d.ret(clarear(cor, .25), x + 15, RUA - h, 1, h)
    d.ret(tom(cor, .82), x + 28, RUA - h, 1, h)
    for n, y in enumerate(range(RUA - h + 5, RUA - 20, 7)):
        for jx, larg in ((2, 3), (7, 3), (11, 3), (17, 10), (31, 3), (35, 3), (39, 3), (46, 3), (51, 3), (56, 3)):
            vidro = (110, 142, 142) if larg == 10 else (92, 104, 118)
            d.ret(vidro, x + jx, y, larg, 4)
            d.ret(tom(vidro, .7), x + jx, y, larg, 1)
            if larg == 10:
                for i in (3, 6):
                    d.ret((214, 206, 182), x + jx + i, y, 1, 4)
            d.ret(clarear(cor, .45), x + jx, y + 4, larg, 1)
            d.talvez_luz(.42, x + jx, y, larg, 4)
        if n in (0, 9):
            d.ret(tom(cor, .8), x, y - 2, w, 1)
    cornija(d, x, RUA - h, w, cor)
    d.ret((112, 82, 80), x, RUA - 9, w, 9)                            # entrada
    for i in range(3, w - 5, 8):
        d.ret((74, 56, 68), x + i, RUA - 7, 6, 7)
        d.luz(AMBAR[1], x + i, RUA - 7, 6, 6)
        d.ret((150, 104, 92), x + i + 6, RUA - 8, 2, 8)
    d.ret((236, 232, 222), x - 2, RUA - 20, w + 4, 11)                # marquise
    d.ret((255, 250, 238), x - 2, RUA - 20, w + 4, 1)
    d.ret((170, 162, 162), x - 2, RUA - 10, w + 4, 1)
    d.luz((255, 244, 214), x - 1, RUA - 19, w + 2, 9)
    escrever(d, "CINEMA SÃO LUIZ", x + 2, RUA - 16, (196, 60, 74), (222, 40, 60))


def edificio_laranja(d, x):
    """O prédio branco de pilastra laranja, na outra esquina da Conde da Boa Vista."""
    h = 98
    torre(d, x, 13, h - 8, (170, 168, 176), 3, 7, .3, 2, 4)
    parede(d, x + 13, 37, h, (222, 222, 222))
    for y in range(RUA - h + 12, RUA - 12, 6):
        d.ret((192, 194, 202), x + 18, y + 3, 30, 1)
        for i in range(6):
            jx = x + 19 + i * 5
            d.ret((116, 134, 156), jx, y, 4, 3)
            d.ret((84, 100, 126), jx, y, 4, 1)
            d.talvez_luz(.45, jx, y, 4, 3)
    laranja = (226, 122, 74)
    d.ret(laranja, x + 13, RUA - h + 8, 5, h - 17)
    d.ret((240, 152, 104), x + 13, RUA - h + 8, 1, h - 17)
    d.ret(laranja, x + 48, RUA - h + 8, 2, h - 17)
    d.ret(laranja, x + 18, RUA - h + 9, 30, 2)                        # o desenho em T do alto
    d.ret(laranja, x + 26, RUA - h + 15, 14, 2)
    d.ret(laranja, x + 30, RUA - h + 21, 6, 2)
    d.ret((236, 236, 234), x + 12, RUA - h, 39, 7)
    d.ret((178, 180, 192), x + 12, RUA - h + 7, 39, 1)
    d.ret((196, 196, 204), x + 20, RUA - h - 4, 18, 4)
    terreo(d, x, 50, (120, 84, 84))


def edificio_branco(d, x):
    """Bloco branco de 15 andares com a torre de TV e o vizinho cinza-azulado."""
    for i in range(18):                                               # torre vermelha e branca
        meia = 1 + i // 6
        cor = (196, 92, 88) if i // 3 % 2 else (214, 212, 216)
        d.ponto(cor, x + 21 - meia, RUA - 122 + i)
        d.ponto(cor, x + 21 + meia, RUA - 122 + i)
        if i % 3 == 0:
            d.ret(cor, x + 21 - meia, RUA - 122 + i, meia * 2, 1)
    d.ret((214, 212, 216), x + 21, RUA - 128, 1, 6)
    d.luz((255, 70, 70), x + 21, RUA - 128)
    torre(d, x + 41, 16, 94, (160, 172, 184), 2, 7, .35, 4, 3, faixas=True)
    torre(d, x, 42, 104, (224, 224, 226), 6, 7, .42, 5, 4)
    d.ret((110, 114, 128), x + 14, RUA - 102, 3, 92)                  # poços de cobogó
    for y in range(RUA - 101, RUA - 11, 2):
        d.ret((148, 152, 162), x + 14, y, 3, 1)
    terreo(d, x, 57)


def solar_do_frontao(d, x):
    """Casarão branco de frontão triangular, cinco janelões e arcos no térreo."""
    w, cor = 48, (236, 224, 190)
    parede(d, x, w, 36, cor)
    d.ret(clarear(cor, .3), x, RUA - 17, w, 1)
    for i in range(9):
        jx = x + 2 + i * 5
        meio = 2 <= i <= 6
        janela(d, jx, RUA - 15, 3, 14, (250, 246, 230), (110, 72, 66), True, .5, True)
        janela(d, jx, RUA - 32, 3, 13, (250, 246, 230), (120, 78, 68) if meio else (106, 74, 70), True, .7)
    sacada(d, x + 1, RUA - 21, w - 3)
    for jx in (x + 10, x + 35):                                      # pilastras do corpo central
        d.ret((252, 248, 234), jx, RUA - 36, 1, 34)
        d.ret(tom(cor, .8), jx + 1, RUA - 36, 1, 34)
    cornija(d, x, RUA - 37, w, cor)
    d.ret(clarear(cor, .3), x, RUA - 40, w, 3)
    frontao(d, x + 7, RUA - 38, 34, 11, tom(cor, .94), (252, 246, 226))
    d.ret((156, 128, 104), x + 23, RUA - 44, 2, 4)


def predio_azul(d, x):
    w, cor = 40, (148, 178, 200)
    parede(d, x, w, 54, cor)
    for y, alto in ((RUA - 49, 9), (RUA - 36, 9), (RUA - 23, 8)):
        for i in range(6):
            jx = x + 3 + i * 6
            d.ret((222, 230, 232), jx - 1, y - 1, 5, alto + 1)
            d.ret((74, 96, 126), jx, y, 3, alto - 1)
            d.ret((222, 230, 232), jx, y + 3, 3, 1)
            d.talvez_luz(.5, jx, y, 3, alto - 1)
    for px in (x, x + 13, x + 26, x + 37):
        d.ret(clarear(cor, .3), px, RUA - 54, 2, 52)
    terreo(d, x, w, (116, 126, 142))
    cornija(d, x, RUA - 55, w, cor)
    d.ret(clarear(cor, .2), x + 10, RUA - 60, 20, 5)
    d.ret(clarear(cor, .6), x + 9, RUA - 60, 22, 1)


def assembleia(d, x):
    """Assembleia Legislativa: palácio azul-claro, frontão e a cúpula dourada."""
    w, cor, branco = 56, (166, 194, 216), (236, 240, 240)
    meio = x + 28
    # tambor e cúpula
    d.ret(cor, meio - 11, RUA - 60, 22, 16)
    d.ret(tom(cor, .84), meio + 6, RUA - 60, 5, 16)
    for i, larg in enumerate((2, 3, 3, 2)):
        jx = meio - 9 + i * 5
        d.ret(branco, jx - 1, RUA - 57, larg + 2, 10)
        d.ret((88, 110, 142), jx, RUA - 56, larg, 8)
        d.luz((120, 190, 255), jx, RUA - 56, larg, 8)
    for y in (RUA - 61, RUA - 46):
        d.ret(branco, meio - 12, y, 24, 1)
        d.ret(tom(cor, .74), meio - 12, y + 1, 24, 1)
    for i in range(14):
        meia = round(11 * math.sqrt(1 - (1 - (i + 1) / 14.5) ** 2))
        y = RUA - 75 + i
        for px in range(meio - meia, meio + meia):
            t = (px - meio + meia) / max(1, 2 * meia)
            cor_c = (238, 190, 112) if t < .3 else (216, 156, 84) if t < .62 else (186, 122, 72) if t < .85 else (152, 94, 66)
            d.ponto(tom(cor_c, .93) if (px - meio) % 4 == 0 else cor_c, px, y)
        if i > 8:
            d.luz((96, 150, 240) if i % 2 else (116, 170, 250), meio - meia, y, 2 * meia, 1)
    for px, py in ((-6, 5), (0, 3), (5, 6), (-3, 8), (3, 9), (7, 9)):
        d.luz((255, 244, 200), meio + px, RUA - 75 + py)
    d.ret(branco, meio - 2, RUA - 79, 4, 4)
    d.ret((206, 146, 82), meio - 1, RUA - 82, 2, 3)
    d.ret((206, 146, 82), meio, RUA - 85, 1, 3)
    # corpo
    parede(d, x, w, 40, cor)
    for i in range(8):
        jx = x + 3 + i * 7
        janela(d, jx, RUA - 17, 3, 16, branco, (112, 92, 88), True, .9, True)
        janela(d, jx, RUA - 33, 3, 11, branco, (188, 168, 120), False, .9)
        d.ret(branco, jx - 1, RUA - 35, 5, 1)
        d.ponto(branco, jx + 1, RUA - 36)
        if i:
            d.ret(clarear(cor, .45), jx - 3, RUA - 40, 1, 38)
            d.luz((190, 120, 240), jx - 3, RUA - 38, 1, 36)           # iluminação cênica
    d.ret(branco, x, RUA - 19, w, 1)
    d.ret(tom(cor, .8), x, RUA - 18, w, 1)
    cornija(d, x, RUA - 41, w, cor)
    d.ret(clarear(cor, .35), x, RUA - 46, w, 5)
    for i in range(2, w - 4, 7):
        d.ret(tom(cor, .84), x + i, RUA - 45, 5, 2)
        d.luz((255, 224, 160), x + i, RUA - 45, 5, 2)
    d.ret(branco, x - 1, RUA - 47, w + 2, 1)
    frontao(d, x + 13, RUA - 40, 30, 9, clarear(cor, .15), branco)
    d.luz((120, 180, 255), meio - 4, RUA - 45, 8, 3)


def ginasio(d, x):
    """Ginásio Pernambucano: comprido, vinho, janelas brancas em arco e frontão no meio."""
    w, cor, branco = 88, (170, 72, 78), (238, 226, 214)
    telhado(d, x + 2, RUA - 41, w - 4, 5)
    parede(d, x, w, 34, cor)
    d.ret(branco, x, RUA - 18, w, 1)
    d.ret(tom(cor, .74), x, RUA - 17, w, 1)
    for i in range(14):
        jx = x + 3 + i * 6 + (i > 6)
        janela(d, jx, RUA - 31, 3, 11, branco, (152, 156, 162), True, .6)
        if i not in (6, 7):
            janela(d, jx, RUA - 15, 3, 11, branco, (152, 156, 162), True, .5)
    for px in (x, x + 14, x + 26, x + 38, x + 49, x + 61, x + 73, x + w - 2):
        d.ret(branco, px, RUA - 34, 1, 32)
    d.ret((206, 170, 120), x + 39, RUA - 16, 10, 14)                  # portada de pedra
    d.ret((226, 198, 148), x + 38, RUA - 17, 12, 2)
    d.ret((236, 230, 220), x + 41, RUA - 13, 6, 12)
    d.ret((172, 160, 158), x + 44, RUA - 13, 1, 12)
    d.luz(AMBAR[1], x + 41, RUA - 13, 6, 11)
    cornija(d, x, RUA - 35, w, (226, 208, 198))
    for i in range(0, w, 3):                                          # platibanda vazada
        d.ret(branco, x + i, RUA - 38, 1, 3)
    d.ret(branco, x, RUA - 38, w, 1)
    frontao(d, x + 24, RUA - 35, 40, 11, cor, branco)
    for i in range(0, w, 4):                                          # gradil da calçada
        d.ret((206, 158, 146), x + i, RUA - 1, 1, 3)
    d.ret((206, 158, 146), x, RUA - 1, w, 1)


def caranguejo_longe(d, x):
    """A escultura do caranguejo, na praça da beira do rio."""
    ferro, luz = (92, 74, 80), (140, 114, 110)
    for lado in (-1, 1):
        for i in range(3):
            joelho = (x + 13 + lado * (7 + i * 2), RUA - 17 + i * 2)
            d.linha(ferro, (x + 13 + lado * 4, RUA - 14), joelho)
            d.linha(ferro, joelho, (x + 13 + lado * (7 + i * 3), RUA + 2))
    d.ret(ferro, x + 8, RUA - 16, 11, 3)
    d.ret(ferro, x + 10, RUA - 13, 7, 1)
    d.ret(luz, x + 7, RUA - 17, 13, 1)
    d.ponto(ferro, x + 11, RUA - 19)
    d.ponto(ferro, x + 14, RUA - 19)
    d.linha(ferro, (x + 19, RUA - 16), (x + 22, RUA - 21), 2)         # garra erguida
    d.ret(ferro, x + 20, RUA - 26, 2, 5)
    d.ret(luz, x + 24, RUA - 26, 2, 4)
    d.ret(ferro, x + 22, RUA - 23, 3, 2)
    d.linha(ferro, (x + 10, RUA - 12), (x + 9, RUA - 8), 2)           # garra que pousa
    d.linha(luz, (x + 10, RUA - 7), (x + 16, RUA), 2)
    d.ret((206, 198, 188), x - 2, RUA + 3, 30, 1)


# ---------------------------------------------------------------- pontes e Santo Antônio
def globo(d, x, y):
    d.ret((78, 82, 100), x, y, 1, 10)
    d.ret((240, 236, 216), x - 1, y - 2, 3, 3)
    d.luz((255, 238, 180), x - 1, y - 2, 3, 3)


def ponte_princesa_isabel(d, x1, x2):
    """Concreto pintado, arcos bem abatidos, balaústres e pilares claros."""
    comp = x2 - x1
    pilares = [x1 + comp * k // 4 for k in (1, 2, 3)]
    for p in pilares:
        d.ret((206, 178, 118), p - 5, 148, 11, 9)
        d.ret((224, 200, 142), p - 5, 148, 2, 9)
        d.ret((160, 132, 98), p + 3, 148, 3, 9)
        d.ret((92, 90, 98), p - 5, 156, 11, 2)
    vao = comp / 4
    for x in range(x1, x2):
        t = (x - x1) / comp
        alto = 146 - round(3 * math.sin(math.pi * t))
        f = ((x - x1) % vao) / vao
        baixo = 154 - round(5 * math.sin(math.pi * f))
        d.ret((198, 116, 94), x, alto, 1, baixo - alto)
        d.ret((222, 146, 118), x, alto, 1, 1)
        d.ret((150, 82, 80), x, baixo - 1, 1, 1)
        d.ret((166, 162, 170), x, alto - 1, 1, 1)
        d.ret((196, 190, 192), x, alto - 6, 1, 1)
        if (x - x1) % 3 == 0:
            d.ret((166, 162, 170), x, alto - 5, 1, 4)
        if (x - x1) % 12 == 0:
            d.ret((184, 178, 184), x, alto - 7, 2, 6)
        d.luz((255, 180, 90) if x % 4 else (255, 232, 160), x, alto + 1)
    for k in range(1, 8):
        px = x1 + comp * k // 8
        globo(d, px, 146 - round(3 * math.sin(math.pi * k / 8)) - 16)


def palacio(d, x):
    """Palácio do Campo das Princesas, amarelo, atrás das palmeiras-imperiais."""
    w, cor = 48, (234, 208, 142)
    telhado(d, x + 1, RUA - 45, w - 2, 5)
    parede(d, x, w, 40, cor)
    for i in range(8):
        jx = x + 3 + i * 6 - (i > 3)
        janela(d, jx, RUA - 13, 3, 11, (250, 238, 206), (106, 88, 92), True, .7, True)
        janela(d, jx, RUA - 25, 3, 9, (250, 238, 206), VIDRO, False, .6)
        janela(d, jx, RUA - 36, 3, 8, (250, 238, 206), VIDRO, 2 < i < 5, .6)
    for y in (RUA - 14, RUA - 26):
        d.ret(clarear(cor, .5), x, y, w, 1)
    cornija(d, x, RUA - 40, w, cor)
    d.ret(clarear(cor, .3), x + 16, RUA - 45, 16, 5)
    d.ret(clarear(cor, .6), x + 15, RUA - 46, 18, 1)
    d.ret((206, 178, 116), x + 22, RUA - 44, 4, 3)


def teatro(d, x):
    """Teatro de Santa Isabel, cor-de-rosa e neoclássico, visto do rio."""
    w, cor, branco = 50, (232, 200, 200), (250, 238, 232)
    d.forma((204, 96, 68), [(x + 24, RUA - 60), (x + 45, RUA - 58), (x + w, RUA - 46), (x + 40, RUA - 46)])
    for i in range(0, 16, 3):
        d.linha((172, 74, 60), (x + 28 + i, RUA - 59), (x + 41 + i // 2, RUA - 47))
    d.ret(tom(cor, .9), x + 4, RUA - 48, w - 8, 16)                   # corpo alto
    d.ret(tom(cor, .78), x + w - 8, RUA - 48, 4, 16)
    frontao(d, x + 3, RUA - 47, 40, 13, cor, branco)
    for jx in (12, 22, 32):
        d.ret(branco, x + jx - 1, RUA - 43, 5, 5)
        d.ret((112, 92, 108), x + jx, RUA - 42, 3, 3)
        d.luz(AMBAR[0], x + jx, RUA - 42, 3, 3)
    parede(d, x, w, 34, cor)
    d.ret(branco, x, RUA - 17, w, 1)
    d.ret(tom(cor, .8), x, RUA - 16, w, 1)
    for i in range(6):
        jx = x + 4 + i * 8
        janela(d, jx, RUA - 30, 4, 11, branco, (112, 98, 116), True, .8)
        janela(d, jx, RUA - 14, 4, 13, branco, (112, 88, 96), True, .85, True)
        d.ret(branco, jx - 3, RUA - 33, 1, 31)
    cornija(d, x, RUA - 35, w, cor)


def predio_do_sol(d, x):
    """Prédio azul da Rua do Sol, sobre pilotis."""
    w = 24
    parede(d, x, w, 56, (222, 222, 220))
    for y in range(RUA - 50, RUA - 14, 9):
        d.ret((96, 134, 186), x + 1, y, w - 3, 6)
        d.ret((128, 162, 206), x + 1, y, w - 3, 1)
        for i in range(4):
            d.ret((66, 88, 126), x + 2 + i * 5, y + 2, 4, 3)
            d.talvez_luz(.4, x + 2 + i * 5, y + 2, 4, 3)
    d.ret((84, 82, 100), x, RUA - 8, w, 8)
    for i in range(1, w, 7):
        d.ret((206, 206, 208), x + i, RUA - 9, 2, 9)
    d.ret((206, 208, 214), x + 5, RUA - 61, 12, 5)


def correios(d, x):
    """Sede dos Correios: fachada de brises verticais, pilotis e a torre do relevo amarelo e azul."""
    cor = (222, 214, 194)
    parede(d, x + 30, 14, 80, tom(cor, .94))
    d.ret(clarear(cor, .5), x + 29, RUA - 80, 16, 1)
    d.ret((232, 194, 92), x + 32, RUA - 76, 9, 9)
    d.ret((82, 110, 170), x + 33, RUA - 73, 5, 1)
    d.ret((82, 110, 170), x + 35, RUA - 70, 5, 1)
    d.luz((255, 220, 110), x + 32, RUA - 76, 9, 2)
    d.luz((255, 220, 110), x + 32, RUA - 69, 9, 2)
    for y in range(RUA - 62, RUA - 12, 7):
        for i in range(3):
            d.ret(VIDRO, x + 32 + i * 4, y, 2, 4)
            d.talvez_luz(.4, x + 32 + i * 4, y, 2, 4)
    parede(d, x, 30, 60, cor)
    for i in range(1, 28, 3):
        d.ret((150, 146, 148), x + i, RUA - 55, 1, 43)
        d.ret((112, 114, 128), x + i + 1, RUA - 55, 1, 43)
        for y in range(RUA - 54, RUA - 14, 8):
            d.talvez_luz(.3, x + i + 1, y, 1, 6)
    d.ret(clarear(cor, .5), x - 1, RUA - 60, 32, 1)
    d.ret((92, 88, 104), x, RUA - 10, 44, 10)
    for i in range(0, 44, 7):
        d.ret(clarear(cor, .2), x + i, RUA - 10, 2, 10)
    d.ret(cor, x, RUA - 11, 44, 1)


def predio_curvo(d, x):
    """Esquina curva da Avenida Guararapes com a Rua do Sol: brises na curva e janelas na parte reta."""
    w, h, cor = 40, 62, (222, 212, 196)
    curva = 17
    for px in range(w):                                               # a curva aparece no sombreado
        luz = 1.04 if px >= curva else .74 + .3 * math.sin(px / curva * math.pi / 2)
        if px > w - 3:
            luz = .84
        d.ret(tom(cor, luz), x + px, RUA - h, 1, h)
        for y in range(RUA - h + 5, RUA - 13, 8):
            if px < curva:                                            # brises de concreto
                fresta = px in (1, 3, 5, 8, 11, 14)
                d.ret(tom((112, 112, 128) if fresta else cor, luz * .96), x + px, y, 1, 5)
            d.ret(tom((244, 236, 222), luz), x + px, y + 5, 1, 1)
            d.ret(tom(cor, luz * .84), x + px, y + 6, 1, 1)
    for y in range(RUA - h + 5, RUA - 13, 8):
        for i in range(4):
            jx = x + curva + 2 + i * 5
            d.ret((96, 108, 132), jx, y, 4, 4)
            d.ret((74, 84, 110), jx, y, 4, 1)
            d.ret(clarear(cor, .3), jx + 2, y, 1, 4)
            d.talvez_luz(.45, jx, y, 4, 4)
        for px in (1, 3, 5, 8, 11, 14):
            d.talvez_luz(.3, x + px, y, 1, 5)
    d.ret((248, 240, 226), x - 1, RUA - h, w + 2, 1)
    d.ret(tom(cor, .92), x + 12, RUA - h - 5, 18, 5)
    d.ret((244, 236, 222), x + 12, RUA - h - 5, 18, 1)
    d.ret((92, 82, 96), x, RUA - 10, w, 10)                           # galeria coberta
    for i in range(0, w, 6):
        d.ret(tom(cor, .92), x + i, RUA - 10, 2, 10)
        d.luz(AMBAR[0], x + i + 2, RUA - 9, min(4, w - i - 2), 3)
    d.ret((232, 222, 206), x - 1, RUA - 11, w + 2, 1)


def ponte_da_boa_vista(d, x1, x2):
    """Ponte de ferro: treliça amarela entre vigas azuis e os pilares vermelhos com dourado."""
    ouro, ouro2 = (222, 186, 96), (178, 140, 78)
    azul, azul2 = (62, 84, 144), (92, 116, 176)
    alto, piso = 122, 145
    meio = (x1 + x2) // 2
    d.ret((150, 146, 152), meio - 5, 150, 11, 8)                      # pilar no rio
    d.ret((184, 178, 180), meio - 5, 150, 11, 2)
    d.ret((98, 94, 108), meio + 3, 152, 3, 6)
    recorte = tela(x2 - x1, piso - alto)
    for i in range(-40, x2 - x1 + 40, 8):
        pygame.draw.line(recorte, ouro2, (i + 20, 0), (i, piso - alto))
        pygame.draw.line(recorte, ouro, (i, 0), (i + 20, piso - alto))
        pygame.draw.line(recorte, tom(ouro, 1.1), (i + 1, 0), (i + 21, piso - alto))
    d.dia.blit(recorte, (x1, alto))
    for x in range(x1, x2, 2):                                        # iluminada por dentro
        for y in range(alto + 2, piso):
            if recorte.get_at((x - x1, y - alto))[3] and (x + y) % 3 == 0:
                d.luz((255, 190, 90), x, y)
    for dx in range(-13, 14):                                         # arco baixinho sobre a viga
        y = alto - round(4 * math.cos(dx / 13 * math.pi / 2))
        d.ret(azul, meio + dx, y, 1, 2)
    d.ret(azul, x1, alto - 1, x2 - x1, 3)
    d.ret(azul2, x1, alto - 1, x2 - x1, 1)
    d.ret((176, 92, 88), x1, piso - 6, x2 - x1, 1)
    d.ret((196, 190, 188), x1, piso, x2 - x1, 3)
    d.ret((226, 218, 212), x1, piso, x2 - x1, 1)
    d.ret((118, 112, 126), x1, piso + 3, x2 - x1, 3)
    d.ret((78, 76, 96), x1, piso + 6, x2 - x1, 1)
    for x in (x1 - 2, x2 - 8):
        vinho = (168, 58, 62)
        d.ret(vinho, x, 116, 9, 32)
        d.ret((198, 86, 80), x, 116, 1, 32)
        d.ret((126, 42, 56), x + 7, 116, 2, 32)
        d.ret(vinho, x + 1, 113, 7, 3)
        d.ret(vinho, x + 2, 110, 5, 3)
        d.ret(ouro, x + 3, 107, 3, 3)
        d.ret(ouro, x, 116, 9, 1)
        d.ret(ouro2, x + 1, 113, 7, 1)
        for y in range(120, 144, 3):
            d.ret(ouro, x + 3, y, 2, 1)
            d.ponto(ouro2, x + 4, y + 1)
        d.ret((112, 104, 118), x - 1, 148, 11, 6)


# ---------------------------------------------------------------- montagem
_PRONTA = {}


def paisagem():
    if "perto" in _PRONTA:
        return _PRONTA["perto"]
    d = Folha(LARGURA_FUNDO + 120, ALTURA_FUNDO, 1943)
    cais(d, 0, 912)
    cais(d, 996, 1226, True)

    # Rua da Aurora, ao sul da ponte: os prédios altos e o cinema
    edificio_verde(d, 12)
    edificio_vermelho(d, 35)
    cinema_sao_luiz(d, 78)
    edificio_laranja(d, 154)
    # sobrados antigos entre os prédios
    casarao(d, 206, 20, (226, 196, 108), 3, (13, 14), topo="platibanda", sacadas=(1,))
    casarao(d, 227, 18, (190, 188, 190), 3, (13, 14), 5, sacadas=(1,))
    casarao(d, 246, 14, (206, 202, 196), 2, (13, 15), topo="platibanda", sacadas=(1,), vidro=(66, 66, 84))
    casarao(d, 261, 26, (234, 212, 172), 4, (14, 16), 7, sacadas=(1,), portas=(150, 72, 68))
    casarao(d, 288, 24, (164, 176, 188), 3, (14, 17), 7, topo="curvo")
    edificio_branco(d, 314)
    # o casario colorido
    casarao(d, 373, 21, (226, 188, 180), 3, (14, 15), 6, sacadas=(1,))
    casarao(d, 395, 23, (236, 222, 180), 3, (13, 13, 12, 11), topo="curvo", sacadas=(1, 2))
    casarao(d, 419, 34, (184, 206, 154), 5, (13, 13, 12), 5, topo="platibanda", sacadas=(1, 2))
    solar_do_frontao(d, 454)
    casarao(d, 503, 46, (186, 78, 74), 7, (15, 17), 5, sacadas=(1,), topo="platibanda")
    casarao(d, 550, 22, (152, 184, 210), 3, (14, 16), topo="curvo", sacadas=(1,))
    casarao(d, 573, 20, (214, 206, 222), 3, (14, 16), topo="platibanda", sacadas=(1,))
    casarao(d, 594, 26, (238, 228, 204), 4, (14, 16), 4, topo="curvo", sacadas=(1,), portas=(72, 142, 156))
    casarao(d, 621, 26, (236, 212, 132), 4, (14, 14, 13), 9, sacadas=(1, 2))
    casarao(d, 648, 20, (170, 206, 190), 3, (14, 14, 13), 8, sacadas=(1,), arcos=False)
    predio_azul(d, 669)
    assembleia(d, 720)
    ginasio(d, 786)
    # Santo Antônio
    palacio(d, 1000)
    teatro(d, 1056)
    predio_do_sol(d, 1109)
    correios(d, 1135)
    predio_curvo(d, 1181)
    ponte_princesa_isabel(d, 906, 1000)
    ponte_da_boa_vista(d, 1224, 1290)

    # árvores
    arvore(d, 148, 15, 9, 8)
    arvore(d, 714, 16, 8, 8)
    arvore(d, 781, 14, 8, 8)
    arvore(d, 871, 15, 6, 7)
    arvore(d, 1053, 17, 8, 9)
    for x, alto in ((1004, 43), (1019, 37), (1046, 49), (1105, 41)):
        palmeira(d, x, alto)
    arvore(d, 1027, 9, 9, 6)
    arvore(d, 1090, 9, 8, 6, flor=(206, 84, 70))
    arvore(d, 1131, 10, 7, 6)
    arvore(d, 1179, 10, 6, 6)
    for x in (222, 311, 452, 548, 666, 832):
        arvore(d, x, 11, 5, 5)
    caranguejo_longe(d, 880)
    for x in (30, 76, 144, 206, 288, 372, 478, 593, 668, 718, 784, 1012, 1110, 1182):
        lampiao(d, x)
    for x in (92, 96, 103, 121, 128, 133, 240, 244, 262, 300, 352, 405, 409, 430, 470, 474, 520, 534, 558, 580, 612,
              640, 690, 735, 740, 758, 812, 835, 860, 1036, 1066, 1070, 1098, 1140, 1158, 1190, 1196, 1208):
        gente(d, x)

    # mangue, do lado sul da Aurora e em moitas pelas margens
    mangue(d, -8, 78, 138)
    mangue(d, 172, 200, 145)
    mangue(d, 836, 862, 146)
    mangue(d, 1066, 1100, 144)
    mangue(d, 1204, 1226, 142)

    for x1, x2, cor, luz in ((84, 146, (226, 206, 164), AMBAR[0]), (154, 172, (226, 122, 74), AMBAR[0]),
                             (206, 312, (220, 200, 160), AMBAR[2]), (314, 372, (214, 214, 220), AMBAR[1]),
                             (374, 452, (206, 208, 160), AMBAR[0]), (454, 502, (236, 224, 190), AMBAR[1]),
                             (503, 549, (186, 78, 74), AMBAR[2]), (550, 594, (168, 184, 214), AMBAR[0]),
                             (594, 668, (234, 214, 150), AMBAR[1]), (720, 776, (166, 194, 216), (176, 130, 240)),
                             (786, 836, (170, 72, 78), AMBAR[0]), (1002, 1050, (234, 208, 142), AMBAR[1]),
                             (1102, 1134, (232, 200, 200), AMBAR[0]), (1136, 1204, (214, 204, 190), AMBAR[0]),
                             (1232, 1276, (222, 186, 96), (255, 180, 90))):
        reflexo(d, x1, x2, cor, luz)
    for x, y, cor in ((226, 159, (112, 146, 186)), (566, 161, (196, 104, 96)), (606, 158, (118, 156, 120)),
                      (1150, 160, (196, 104, 96)), (1112, 158, (112, 146, 186))):
        barco(d, x, y, cor)
    for x, y, w in ((398, 166, 13), (760, 170, 16), (956, 165, 11), (1222, 168, 12)):
        baronesa(d, x, y, w)
    _PRONTA["perto"] = d.fechar(d.dia, LARGURA_FUNDO), d.fechar(d.noite, LARGURA_FUNDO)
    return _PRONTA["perto"]


def fundo():
    return paisagem()[0]


def luzes_fundo():
    return paisagem()[1]


# ---------------------------------------------------------------- lá longe
ALTURA_LONGE = 150


def centro_ao_longe():
    """Boa Vista, Santo Antônio e São José por trás das margens, com torres e igrejas."""
    if "longe" in _PRONTA:
        return _PRONTA["longe"]
    d = Folha(LARGURA_LONGE + 80, ALTURA_LONGE, 1868)
    base = ALTURA_LONGE
    tons = [(168, 188, 216), (162, 182, 214), (176, 190, 216), (172, 182, 214)]

    def bloco(x, w, h, cor, colunas, passo=6):
        d.ret(cor, x, base - h, w, h)
        d.ret(clarear(cor, .3), x, base - h, 1, h)
        d.ret(clarear(cor, .3), x, base - h, w, 1)
        d.ret(tom(cor, .92), x + w - w // 4, base - h + 1, w // 4, h)
        for y in range(base - h + 4, base - 16, passo):
            for c in range(colunas):
                jx = x + 2 + c * (w - 3) // colunas
                d.ret(tom(cor, .91), jx, y, 2, 3)
                if d.sorteio.random() < .22:
                    d.luz(misturar(d.sorteio.choice(AMBAR), (120, 110, 160), .3), jx, y, 2, 2)

    x = 0                                           # fileira do fundo, mais clara
    while x < LARGURA_LONGE:
        w, h = d.sorteio.randint(14, 30), d.sorteio.randint(34, 72)
        bloco(x, min(w, LARGURA_LONGE - x), h, clarear(d.sorteio.choice(tons), .16), max(2, w // 6))
        x += w + d.sorteio.randint(-2, 7)
    for x, w, h in ((24, 22, 92), (118, 26, 78), (150, 16, 104), (262, 30, 84), (338, 20, 98), (372, 24, 74),
                    (470, 26, 90), (560, 20, 80), (748, 28, 86), (820, 18, 100), (898, 24, 82)):
        cor = d.sorteio.choice(tons)
        bloco(x, w, h, cor, w // 5)
        d.ret(cor, x + 4, base - h - 4, w // 2, 4)
        d.ret(tom(cor, .9), x + w // 2, base - h - 9, 1, 5)
    # as torres gêmeas do Cais de Santa Rita, as mais altas do centro
    for x, h in ((640, 124), (668, 120)):
        cor = (170, 186, 218)
        bloco(x, 18, h, cor, 4, 5)
        for i in range(5):
            d.ret(cor, x + 9 - i * 2, base - h - 5 + i, i * 4 + 1, 1)
        d.luz((255, 110, 110), x + 9, base - h - 6)
    # Matriz de Santo Antônio, com duas torres, e a Basílica do Carmo, com uma
    pedra = (196, 200, 216)
    for x, w, h in ((206, 9, 66), (228, 9, 66), (716, 11, 82)):
        d.ret(pedra, x, base - h, w, h)
        d.ret(tom(pedra, .88), x + w - 3, base - h, 3, h)
        d.ret(clarear(pedra, .4), x - 1, base - h, w + 2, 1)
        d.ret(tom(pedra, .74), x + w // 2 - 1, base - h + 5, 3, 6)
        d.luz(AMBAR[2], x + w // 2 - 1, base - h + 5, 3, 6)
        for i, meia in enumerate((0, 0, 1, 2, 1, 2, 3, 4, 4)):
            d.ret(tom(pedra, .95), x + w // 2 - meia, base - h - 9 + i, meia * 2 + 1, 1)
    d.ret(pedra, 215, base - 58, 13, 58)
    d.forma(clarear(pedra, .2), [(214, base - 58), (228, base - 58), (221, base - 67)])
    d.ret(pedra, 727, base - 58, 24, 58)
    # arvoredo e coqueiros junto da água
    verdes = [(110, 146, 158), (122, 160, 164), (138, 174, 170), (154, 188, 176)]
    for x in range(0, LARGURA_LONGE, 11):
        copa(d, x + 6, base - 8 - d.sorteio.randint(0, 4), 10, 7, verdes)
    d.ret(verdes[0], 0, base - 8, LARGURA_LONGE, 6)
    for x in (60, 92, 300, 420, 436, 602, 780, 868, 930):
        alto = d.sorteio.randint(26, 34)
        d.ret((134, 152, 166), x, base - alto, 1, alto - 8)
        for ponta, queda in ((-6, 4), (6, 4), (-6, 0), (6, 0), (-3, -3), (3, -3)):
            d.linha(verdes[1], (x, base - alto), (x + ponta, base - alto + queda))
    d.ret((150, 156, 172), 0, base - 3, LARGURA_LONGE, 1)
    d.ret((118, 128, 152), 0, base - 2, LARGURA_LONGE, 2)
    _PRONTA["longe"] = d.fechar(d.dia, LARGURA_LONGE), d.fechar(d.noite, LARGURA_LONGE)
    return _PRONTA["longe"]


def longe():
    return centro_ao_longe()[0]


def luzes_longe():
    return centro_ao_longe()[1]


# ---------------------------------------------------------------- a ponte onde se corre
CONCRETO = (176, 172, 178)
LARANJA = (222, 132, 66)


def piso():
    """Calçada de pedra portuguesa, cornija de concreto e a viga laranja; abaixo dela se vê o rio."""
    sorteio = random.Random(12)
    largo = tela(128, 46)
    ret(largo, (238, 230, 216), 0, 0, 128, 1)                         # meio-fio de granito
    ret(largo, (212, 204, 198), 0, 1, 128, 1)
    ret(largo, (150, 142, 150), 0, 2, 128, 1)
    for y in range(3, 9):                                             # pedrinhas
        for x in range(128):
            losango = abs(x % 32 - 16) + abs(y - 5.5) * 2.2 < 8
            miolo = abs(x % 32 - 16) + abs(y - 5.5) * 2.2 < 3
            cor = (96, 90, 108) if losango and not miolo else (214, 204, 194)
            largo.set_at((x, y), tom(cor, sorteio.choice((.92, .97, 1, 1.04))))
            if (x + y * 2) % 4 == 0:
                largo.set_at((x, y), tom(cor, .84))
    ret(largo, CONTORNO, 0, 9, 128, 1)
    ret(largo, clarear(CONCRETO, .35), 0, 10, 128, 1)                 # cornija
    ret(largo, CONCRETO, 0, 11, 128, 3)
    ret(largo, tom(CONCRETO, .66), 0, 14, 128, 1)
    ret(largo, tom(LARANJA, .72), 0, 15, 128, 1)                      # sombra na viga
    ret(largo, LARANJA, 0, 16, 128, 6)
    ret(largo, clarear(LARANJA, .18), 0, 17, 128, 1)
    ret(largo, tom(LARANJA, .84), 0, 22, 128, 2)
    ret(largo, tom(LARANJA, .66), 0, 24, 128, 1)
    ret(largo, CONTORNO, 0, 25, 128, 1)
    for x in range(0, 128, 32):                                       # juntas, embaixo dos pilaretes
        ret(largo, tom(CONCRETO, .7), x, 11, 1, 3)
        ret(largo, tom(LARANJA, .84), x + 15, 16, 1, 6)
    for x in range(4, 128, 8):                                        # as lampadinhas da ponte no carnaval
        ret(largo, (255, 236, 170), x, 15, 1, 1)
    for _ in range(14):                                               # marcas de chuva
        x = sorteio.randrange(128)
        ret(largo, tom(LARANJA, .88), x, 16, 1, sorteio.randint(2, 5))
        ret(largo, tom(CONCRETO, .84), sorteio.randrange(128), 11, 1, sorteio.randint(1, 3))
    blocos = [largo.subsurface((x, 0, 16, 46)).copy() for x in range(0, 128, 16)]
    ponta = ponta_quebrada(blocos[0])
    for y in (12, 19):                                                # ferros aparecendo
        pygame.draw.line(ponta, CORES["o"], (11, y), (15, y + 1))
    return blocos + [ponta]


def grade():
    """Guarda-corpo de concreto: corrimão, balaústres redondos e um pilarete."""
    q = tela(32, 22)
    claro, medio, escuro = clarear(CONCRETO, .3), tom(CONCRETO, .9), tom(CONCRETO, .66)
    ret(q, claro, 0, 1, 32, 1)
    ret(q, CONCRETO, 0, 2, 32, 2)
    ret(q, escuro, 0, 4, 32, 1)
    for x in (8, 13, 18, 23, 28):
        ret(q, medio, x, 5, 3, 12)
        ret(q, claro, x, 5, 1, 12)
        ret(q, escuro, x + 2, 5, 1, 12)
        ret(q, CONCRETO, x, 5, 3, 1)
        ret(q, CONCRETO, x, 15, 3, 1)
    ret(q, claro, 0, 17, 32, 1)
    ret(q, medio, 0, 18, 32, 3)
    ret(q, escuro, 0, 21, 32, 1)
    ret(q, claro, 0, 0, 6, 1)                                         # pilarete
    ret(q, CONCRETO, 0, 1, 5, 21)
    ret(q, claro, 0, 1, 1, 21)
    ret(q, escuro, 5, 1, 1, 21)
    ret(q, escuro, 0, 3, 5, 1)
    ret(q, medio, 2, 6, 2, 9)
    return q


def pilar():
    """Pé da ponte: a viga abre em curva e apoia no bloco de concreto, com a marca da maré."""
    q = tela(26, 24)
    for y in range(6):                                                # a curva do arco
        aperto = round(3 * math.sin(y / 5 * math.pi / 2))
        ret(q, LARANJA, aperto, y, 26 - 2 * aperto, 1)
        ret(q, clarear(LARANJA, .25), aperto, y, 2, 1)
        ret(q, tom(LARANJA, .7), 22 - aperto, y, 4, 1)
    ret(q, tom(LARANJA, .6), 3, 6, 20, 1)
    ret(q, (178, 98, 74), 3, 7, 20, 3)
    ret(q, CONCRETO, 3, 10, 20, 14)
    ret(q, clarear(CONCRETO, .25), 3, 7, 2, 17)
    ret(q, tom(CONCRETO, .84), 13, 10, 5, 14)
    ret(q, tom(CONCRETO, .66), 18, 7, 5, 17)
    for x in range(3, 23):
        alto = 17 + (x * 7 % 5) // 2
        ret(q, tom((116, 126, 112), 1 if x < 13 else .78), x, alto, 1, 24 - alto)
    ret(q, (72, 82, 88), 3, 22, 20, 2)
    return q


def poste():
    """Candelabro de globos sobre o pilarete grande da ponte. As lâmpadas ficam em x=4 e x=22, y=9."""
    q = tela(28, 112)
    ferro, brilho, sombra = (74, 80, 100), (116, 122, 144), (50, 54, 76)
    ret(q, ferro, 12, 8, 3, 80)
    ret(q, brilho, 12, 8, 1, 80)
    ret(q, sombra, 14, 8, 1, 80)
    for y in (30, 58):
        ret(q, ferro, 11, y, 5, 2)
        ret(q, brilho, 11, y, 5, 1)
    for x, y in ((4, 9), (22, 9), (13, 5)):                           # globos em gota
        ret(q, (255, 244, 204), x - 2, y - 2, 5, 5)
        ret(q, (255, 244, 204), x - 1, y - 4, 3, 2)
        ret(q, (236, 214, 164), x + 2, y - 2, 1, 5)
        ret(q, (255, 255, 246), x - 1, y - 2, 2, 2)
        ret(q, ferro, x, y - 5, 1, 1)
        ret(q, ferro, x - 1, y + 3, 3, 1)
    for x in (4, 22):                                                 # braços em curva
        ret(q, ferro, x, 13, 1, 3)
        ret(q, ferro, min(x, 13), 16, 10, 1)
        ret(q, sombra, min(x + 2, 13), 17, 8, 1)
    ret(q, ferro, 10, 18, 7, 2)
    ret(q, CONCRETO, 7, 88, 13, 24)                                   # pilarete de concreto
    ret(q, clarear(CONCRETO, .3), 7, 88, 1, 24)
    ret(q, tom(CONCRETO, .7), 17, 88, 3, 24)
    ret(q, clarear(CONCRETO, .4), 6, 87, 15, 1)
    ret(q, tom(CONCRETO, .75), 6, 90, 15, 1)
    ret(q, tom(CONCRETO, .86), 10, 94, 5, 12)
    ret(q, tom(CONCRETO, .7), 6, 109, 15, 3)
    return q


# ---------------------------------------------------------------- enfeites
def caranguejo():
    """A escultura de ferro da Rua da Aurora, homenagem ao manguebeat: corpo pequeno e patas compridas."""
    q = tela(74, 70)
    ferro, claro, escuro, ferrugem = (122, 94, 92), (176, 142, 126), (84, 66, 78), (158, 100, 78)
    for joelho, pe in (((9, 25), (2, 61)), ((16, 20), (11, 61)), ((22, 23), (20, 61))):
        for lado in (0, 1):
            pontos = [(28, 27), joelho, pe]
            if lado:
                pontos = [(73 - x, y) for x, y in pontos]
            pygame.draw.lines(q, escuro if lado else ferro, False, pontos, 1)
            ret(q, claro, pontos[1][0], pontos[1][1], 1, 2)           # a junta
    pygame.draw.polygon(q, ferro, [(24, 22), (49, 22), (45, 30), (40, 32), (33, 32), (28, 30)])
    pygame.draw.polygon(q, escuro, [(42, 24), (48, 24), (44, 30), (39, 32)])
    ret(q, claro, 23, 21, 28, 1)
    ret(q, ferro, 23, 22, 28, 1)
    for x in range(28, 42, 4):                                        # chapas rebitadas
        ret(q, escuro, x, 24, 1, 6)
        ret(q, claro, x + 2, 25, 1, 1)
    for x in (33, 40):                                                # olhos em haste
        ret(q, ferro, x, 15, 1, 6)
        ret(q, claro, x, 14, 1, 1)
    pygame.draw.lines(q, ferro, False, [(48, 24), (56, 18), (56, 12)], 2)     # garra erguida
    pygame.draw.polygon(q, ferrugem, [(55, 13), (51, 8), (52, 2), (55, 1), (55, 7), (58, 11)])
    pygame.draw.polygon(q, ferro, [(58, 12), (62, 8), (62, 3), (59, 1), (59, 7), (56, 11)])
    ret(q, claro, 52, 4, 1, 4)
    pygame.draw.lines(q, ferro, False, [(33, 31), (28, 38), (32, 43)], 2)     # garra grande, para baixo
    pygame.draw.polygon(q, ferro, [(30, 41), (37, 41), (45, 47), (50, 55), (41, 52), (34, 48)])
    pygame.draw.polygon(q, ferrugem, [(30, 45), (35, 50), (47, 58), (36, 57), (31, 52)])
    pygame.draw.line(q, claro, (32, 41), (43, 46))
    pygame.draw.line(q, claro, (32, 47), (37, 53))
    ret(q, CONCRETO, 1, 62, 72, 7)                                    # base de concreto
    ret(q, clarear(CONCRETO, .4), 1, 62, 72, 1)
    ret(q, tom(CONCRETO, .76), 1, 66, 72, 3)
    ret(q, (206, 176, 96), 32, 64, 10, 3)
    return contornar(q)


def capiba():
    """Estátua do compositor Capiba, acenando atrás da sacadinha de ferro, na Rua do Sol."""
    q = tela(44, 78)
    claro, medio, escuro, fundo_c = (198, 196, 190), (160, 158, 160), (122, 120, 130), (92, 90, 106)
    ret(q, escuro, 17, 47, 5, 19)                                     # pernas
    ret(q, medio, 23, 47, 5, 19)
    ret(q, claro, 23, 47, 1, 19)
    ret(q, fundo_c, 15, 65, 7, 2)
    ret(q, fundo_c, 23, 65, 7, 2)
    ret(q, medio, 15, 26, 15, 22)                                     # paletó
    ret(q, claro, 15, 27, 2, 20)
    ret(q, escuro, 27, 28, 3, 20)
    pygame.draw.polygon(q, claro, [(19, 26), (26, 26), (22, 34)])
    ret(q, fundo_c, 22, 34, 1, 13)
    ret(q, escuro, 18, 40, 3, 1)
    ret(q, claro, 18, 14, 8, 10)                                      # cabeça
    ret(q, claro, 19, 24, 6, 1)
    ret(q, medio, 25, 15, 2, 8)
    ret(q, medio, 19, 12, 7, 1)
    ret(q, medio, 18, 13, 9, 2)
    ret(q, escuro, 25, 14, 3, 5)
    ret(q, claro, 20, 20, 1, 2)
    ret(q, fundo_c, 18, 18, 3, 2)                                     # óculos
    ret(q, fundo_c, 22, 18, 3, 2)
    ret(q, fundo_c, 21, 18, 1, 1)
    ret(q, escuro, 20, 22, 4, 1)
    ret(q, medio, 20, 24, 5, 3)
    pygame.draw.lines(q, medio, False, [(16, 29), (10, 24), (9, 14)], 4)      # braço que acena
    pygame.draw.lines(q, claro, False, [(15, 28), (9, 23), (8, 14)], 1)
    ret(q, claro, 7, 7, 5, 5)
    for x in (7, 9, 11):
        ret(q, claro, x, 4, 1, 4)
    pygame.draw.lines(q, escuro, False, [(29, 30), (33, 37), (29, 43)], 3)    # o outro, no corrimão
    ferro, ferro2 = (226, 208, 160), (176, 154, 116)                  # sacadinha
    ret(q, (136, 82, 66), 3, 45, 38, 2)
    ret(q, (170, 108, 82), 3, 45, 38, 1)
    for x in range(4, 41, 5):
        for y in range(47, 67):
            ret(q, ferro if x % 2 else ferro2, x + (y // 2 % 2 if x % 2 else 0), y, 1, 1)
    ret(q, ferro2, 3, 50, 38, 1)
    ret(q, ferro, 3, 64, 38, 1)
    ret(q, CONCRETO, 1, 67, 42, 10)                                   # base com azulejos
    ret(q, clarear(CONCRETO, .4), 1, 67, 42, 1)
    ret(q, tom(CONCRETO, .76), 1, 74, 42, 3)
    for x in range(5, 40, 7):
        pygame.draw.polygon(q, (188, 142, 70), [(x, 71), (x + 2, 69), (x + 4, 71), (x + 2, 73)])
    return contornar(q)


def pilar_da_boa_vista():
    """Pilar de entrada da Ponte da Boa Vista, com a placa de datas e a voluta dourada."""
    q = tela(34, 88)
    vinho, claro, escuro = (164, 54, 60), (198, 84, 78), (118, 38, 54)
    ouro, ouro2 = (232, 192, 96), (180, 138, 72)
    ret(q, vinho, 4, 21, 17, 62)                                      # frente
    ret(q, claro, 4, 21, 1, 62)
    ret(q, escuro, 21, 21, 9, 62)                                     # lado
    ret(q, tom(escuro, .8), 23, 26, 5, 52)
    for y in range(28, 76, 6):                                        # volutas
        ret(q, ouro, 24, y, 3, 1)
        ret(q, ouro, 24, y + 1, 1, 3)
        ret(q, ouro2, 26, y + 3, 1, 2)
        ret(q, ouro2, 25, y + 4, 2, 1)
    for i, (x, w) in enumerate(((3, 28), (6, 22), (9, 16))):          # degraus do alto
        ret(q, vinho, x, 17 - i * 4, w, 4)
        ret(q, ouro, x, 17 - i * 4, w, 1)
        ret(q, escuro, x + w * 2 // 3, 18 - i * 4, w - w * 2 // 3, 3)
    ret(q, ouro, 13, 2, 8, 7)                                         # coroamento
    ret(q, ouro2, 18, 3, 3, 6)
    ret(q, vinho, 15, 4, 3, 3)
    ret(q, ouro, 16, 1, 2, 1)
    ret(q, ouro, 4, 21, 26, 1)
    ret(q, ouro, 6, 25, 13, 6)                                        # medalhão
    ret(q, vinho, 6, 25, 1, 1), ret(q, vinho, 18, 25, 1, 1)
    ret(q, vinho, 6, 30, 1, 1), ret(q, vinho, 18, 30, 1, 1)
    ret(q, ouro2, 8, 27, 9, 2)
    ret(q, ouro, 7, 35, 11, 40)                                       # placa
    ret(q, ouro2, 17, 36, 1, 39)
    for y in range(38, 73, 9):
        ret(q, (132, 92, 58), 10, y, 5, 2)
        ret(q, ouro2, 9, y + 4, 7, 1)
    ret(q, escuro, 2, 82, 30, 5)
    ret(q, vinho, 2, 82, 19, 5)
    ret(q, ouro2, 2, 82, 30, 1)
    return contornar(q)


def enfeites():
    return [caranguejo(), capiba(), pilar_da_boa_vista()]
