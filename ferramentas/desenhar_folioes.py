"""Desenha os foliões que assistem e o folião que vem correndo.

Cada fantasia tem o seu jeito: o palhaço faz malabarismo, o caboclo de lança sacode as fitas,
a la ursa balança, o pirata levanta a espada e a bailarina gira na ponta do pé.
Sai em assets/sprites/<fantasia>.png, com quadros de 32 x 40 e os pés na linha 38:
    0 a 3 parado, 4 a 11 festa, 12 a 15 triste.      O corredor tem 8 quadros de corrida.
Uso:  python ferramentas/desenhar_folioes.py
"""
import math

import pygame

from desenhar_sprites import CONTORNO, CORES, contornar, salvar, tela

CORES = {**CORES, "f": (206, 210, 226), "H": (255, 190, 90), "n": (226, 214, 204)}
# pele, sombra da pele, camisa (listras), manga, calça, sombra da calça, sapato
ROUPAS = {
    "palhaco": ("W", "f", "YR", "Y", "B", "b", "R"),
    "caboclo": ("S", "s", "RYGB", "R", "V", "v", "Y"),
    "ursa": ("M", "m", "M", "M", "M", "m", "m"),
    "pirata": ("S", "s", "WR", "W", "D", "d", "m"),
    "bailarina": ("s", "M", "P", "s", "s", "M", "P"),
    "corredor": ("S", "s", "GW", "G", "R", "r", "W"),
}


def ponto(q, x, y, cor, largura=1, altura=1):
    q.fill(CORES[cor], (round(x), round(y), largura, altura))


def linha(q, cor, a, b, grossura=2):
    pygame.draw.line(q, CORES[cor], (round(a[0]), round(a[1])), (round(b[0]), round(b[1])), grossura)


def dobra(a, b, comprido, lado):
    """O joelho ou o cotovelo entre a e b, para os dois pedaços terem sempre o mesmo tamanho."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(.1, math.hypot(dx, dy))
    fora = math.sqrt(max(0, comprido ** 2 - (d / 2) ** 2)) * lado
    return (a[0] + b[0]) / 2 - dy / d * fora, (a[1] + b[1]) / 2 + dx / d * fora


def cabeca_de(q, tipo, x, y, balanco, i):
    """Rosto, cabelo e chapéu. x, y é o canto de cima do rosto, que tem 9 x 9."""
    pele, sombra = ROUPAS[tipo][:2]
    x, y, b = round(x), round(y), balanco
    if tipo == "caboclo":                   # as fitas caem dos dois lados e balançam na ponta
        for n in range(19):
            fora = abs(n - 9)
            topo = y - 5 + fora * fora // 16
            fim = y + 11 - fora // 3 + (n + i) % 2
            meio = (topo + fim) / 2
            cor = "RYBGP"[n % 5]
            linha(q, cor, (x - 5 + n, topo), (x - 5 + n, meio), 1)
            linha(q, cor, (x - 5 + n, meio), (x - 5 + n + b, fim), 1)
    pygame.draw.rect(q, CORES[pele], (x, y, 9, 8))
    pygame.draw.rect(q, CORES[pele], (x + 1, y + 8, 7, 1))
    pygame.draw.rect(q, CORES[sombra], (x + 8, y + 1, 1, 7))
    if tipo == "palhaco":
        for lado in (-1, 9):
            cx = x + lado + (b if lado > 0 else 0) * .4
            pygame.draw.circle(q, CORES["O"], (cx, y + 3 - b * lado * .1), 3)
            ponto(q, cx - 1, y + 1, "H")
        pygame.draw.rect(q, CORES["B"], (x + 2 + round(b * .5), y - 5, 5, 4))
        pygame.draw.rect(q, CORES["b"], (x + 1, y - 1, 7, 1))
        ponto(q, x + 4 + round(b), y - 6, "Y")
    elif tipo == "caboclo":
        for n in range(11):                 # a franja em cima da testa
            ponto(q, x - 1 + n, y - 3 + abs(n - 5) // 3, "RYBGP"[(n + 4) % 5], 1, 3)
        ponto(q, x + 3, y - 1, "W", 3)
    elif tipo == "ursa":
        for lado in (-1, 7):
            pygame.draw.rect(q, CORES["M"], (x + lado, y - 3, 4, 4))
            ponto(q, x + lado + 1, y - 2, "O", 2, 2)
        for n in range(0, 9, 2):            # pelo arrepiado
            ponto(q, x + n, y - 1 - (n + i) % 3 // 2, "M")
        pygame.draw.rect(q, CORES["O"], (x + 2, y + 5, 5, 3))
        ponto(q, x + 3, y + 5, "K", 3)
    elif tipo == "pirata":
        pygame.draw.polygon(q, CORES["d"], [(x - 3, y), (x - 2, y - 3), (x + 4, y - 6), (x + 10, y - 3), (x + 11, y)])
        linha(q, "Y", (x - 3, y), (x + 11, y), 1)
        ponto(q, x + 3, y - 4, "W", 3, 2)
        ponto(q, x + 4, y - 2, "W")
        for n in range(3):                  # pontas da faixa no vento
            ponto(q, x + 10 + n, y + 2 + n + round(b * n * .4), "R")
        pygame.draw.rect(q, CORES["m"], (x + 1, y + 7, 7, 2))
    elif tipo == "bailarina":
        pygame.draw.rect(q, CORES["m"], (x - 1, y - 1, 11, 3))
        ponto(q, x - 1, y + 1, "m", 1, 3)
        ponto(q, x + 9, y + 1, "m", 1, 3)
        pygame.draw.circle(q, CORES["m"], (x + 4 + b * .5, y - 3), 3)
        ponto(q, x + 1, y, "Y", 7)
        ponto(q, x + 7, y - 1, "P", 2, 2)
    else:
        for n in range(6):                  # cabelo verde espetado, jogado para trás
            linha(q, "G", (x - 1 + n * 2, y + 1), (x + n * 2 + b, y - 5 + abs(n - 2)), 2)
        ponto(q, x - 1, y + 1, "R", 10)
        ponto(q, x + 10 + b, y + 2, "R", 2)


def rosto(q, tipo, x, y, cara, lado=0):
    x, y = round(x) + lado, round(y) - (tipo == "ursa")
    for n, coluna in enumerate((2, 6)):
        if tipo == "pirata" and n:          # tapa-olho
            ponto(q, x + 5, y + 3, "K", 3, 2)
            ponto(q, x + 8, y + 2, "K")
        elif cara == "feliz":
            ponto(q, x + coluna, y + 3, "K")
            ponto(q, x + coluna - 1, y + 4, "K")
            ponto(q, x + coluna + 1, y + 4, "K")
        elif cara == "pisca":
            ponto(q, x + coluna, y + 4, "K", 1 + (lado == 0))
        else:
            ponto(q, x + coluna, y + 3, "K", 1, 2)
            if cara == "triste":
                ponto(q, x + coluna + (1 if n else -1), y + 2, "K")
    if tipo == "ursa":
        if cara == "feliz":
            ponto(q, x + 4, y + 7, "r", 1, 2)
        return
    if tipo == "palhaco":
        ponto(q, x + 1, y + 6, "P")
        ponto(q, x + 7, y + 6, "P")
        ponto(q, x + 3, y + 4, "R", 2, 2)
    if cara == "feliz":
        ponto(q, x + 2, y + 6, "r", 5)
        ponto(q, x + 3, y + 7, "r", 3)
        ponto(q, x + 3, y + 6, "W", 3)
    elif cara == "triste":
        ponto(q, x + 3, y + 6, "r", 3)
        ponto(q, x + 2, y + 7, "r")
        ponto(q, x + 6, y + 7, "r")
    else:
        ponto(q, x + 2, y + 6, "r")
        ponto(q, x + 6, y + 6, "r")
        ponto(q, x + 3, y + 7, "r", 3)


def foliao(tipo, x=0, y=0, cabeca=(0, 0), maos=((-9, -12), (9, -12)), pes=((-3, 0), (3, 0)), cara="normal",
           balanco=0, i=0, lado=0, objeto=None):
    """Um quadro. Pés e mãos são contados a partir do meio (x = 16) e do chão (y = 38)."""
    pele, sombra, camisa, manga, calca, calca_escura, sapato = ROUPAS[tipo]
    q = tela(32, 40)
    cx, base = 16 + x, 38 + y
    if tipo == "caboclo" and objeto is not None:        # a lança fica atrás, enfeitada de fitas
        mx, my = 16 + maos[1][0], 38 + maos[1][1]
        ponta = (mx + objeto * 9, my - 17)
        linha(q, "M", (mx - objeto * 7, my + 13), ponta, 1)
        for n in range(5):
            ponto(q, mx + objeto * (4 + n) + (n + i) % 2, my - 7 - n * 2, "RYGBP"[n], 2)
    for n, (px, py) in enumerate(pes):
        quadril, pe = (cx + (-2 if n == 0 else 2), base - 11), (16 + px, 36 + py)
        joelho = dobra(quadril, pe, 4.8, (1 if n == 0 else -1) if not lado else 1)
        cor = calca_escura if (n if not lado else n == 0) else calca
        linha(q, cor, quadril, joelho, 3)
        linha(q, cor, joelho, pe, 3 if tipo == "ursa" else 2)
        frente = -1 if lado < 0 or (not lado and n == 0) else 0
        ponto(q, pe[0] - 1 + frente, pe[1], sapato, 4 + (tipo == "palhaco"), 2)
    ombro = (cx + cabeca[0] * .3, base - 20)
    bracos = []
    for n, (mx, my) in enumerate(maos):
        de = (ombro[0] + (-4 if n == 0 else 4), ombro[1] + 1)
        mao = (16 + mx, 38 + my)
        bracos.append((de, dobra(de, mao, 5.6, (1 if n == 0 else -1) * (1 if my > -19 else -1)), mao))
    for j in range(10):                     # tronco
        t = j / 9
        meio = ombro[0] + (cx - ombro[0]) * t
        cor = camisa[j // 2 % len(camisa)]
        meia = 5 if tipo == "ursa" else 4
        pygame.draw.rect(q, CORES[cor], (round(meio) - meia, round(base - 20 + j), meia * 2 + 1, 1))
        escura = {"W": "w", "M": "m"}.get(cor, cor.lower())
        pygame.draw.rect(q, CORES[escura], (round(meio) + meia - 1, round(base - 20 + j), 2, 1))
    if tipo == "ursa":
        pygame.draw.rect(q, CORES["O"], (round(cx) - 2, base - 17, 5, 6))
        ponto(q, cx - 3, base - 20, "R", 7)
    elif tipo == "palhaco":
        for n in range(-4, 5):              # gola de babado
            ponto(q, ombro[0] + n, base - 20 + n % 2, "WP"[n % 2], 1, 2)
        ponto(q, cx, base - 15, "B", 1, 1)
        ponto(q, cx, base - 12, "B", 1, 1)
    elif tipo == "caboclo":                 # gola de lantejoulas
        for j in range(8):
            meia = 6 - j // 2
            for n in range(-meia, meia + 1):
                ponto(q, cx + n, base - 19 + j, "YRBG"[(n + j * 2 + i) % 4])
    elif tipo == "pirata":
        ponto(q, cx - 4, base - 12, "R", 9, 2)
        ponto(q, cx - 1, base - 12, "Y", 2, 2)
    elif tipo == "bailarina":               # saia armada, que levanta quando ela gira
        for j, meia in enumerate((5, 7, 9)):
            alto = round(balanco * .4) if j else 0
            for n in range(-meia, meia + 1):
                ponto(q, cx + n, base - 13 + j - abs(alto) * (abs(n) > 4), "PWp"[j] if (n + i) % 3 else "P")
    for de, cotovelo, mao in bracos:
        linha(q, manga, de, cotovelo, 3 if tipo == "ursa" else 2)
        linha(q, pele, cotovelo, mao, 2)
        ponto(q, mao[0] - 1, mao[1] - 1, pele, 3, 3) if tipo != "bailarina" else ponto(q, mao[0], mao[1] - 1, pele, 2, 2)
    if tipo == "pirata" and objeto is not None:
        (mx, my), a = bracos[1][2], objeto
        linha(q, "w", (mx, my), (mx + 11 * math.sin(a), my - 11 * math.cos(a)), 2)
        linha(q, "Y", (mx - 2 * math.cos(a), my - 2 * math.sin(a)), (mx + 2 * math.cos(a), my + 2 * math.sin(a)), 1)
    hx, hy = cx - 4 + cabeca[0], base - 29 + cabeca[1]
    cabeca_de(q, tipo, hx, hy, balanco, i)
    if tipo == "palhaco" and objeto is not None:        # malabarismo com três bolinhas
        for n in range(3):
            volta = 2 * math.pi * (objeto + n / 3)
            bx, by = 16 + 12 * math.cos(volta), 10 - 8 * math.sin(volta)
            if by < 20:
                pygame.draw.circle(q, CORES["RGY"[n]], (round(bx), round(by)), 2)
    q = contornar(q)
    rosto(q, tipo, hx, hy, cara, -1 if lado < 0 else 0)
    if tipo == "ursa" and cara == "triste":
        ponto(q, hx + 2, hy + 5, "C")
    return q


def parado(tipo):
    quadros = []
    for i in range(4):
        r = (0, 1, 1, 0)[i]
        lado = (0, 1, 0, -1)[i]
        maos = ((-9, -12 + r), (9, -12 + r))
        objeto = None
        if tipo == "caboclo":
            maos, objeto = ((-8, -11 + r), (10, -15 + r)), .1
        elif tipo == "pirata":
            maos, objeto = ((-7, -12 + r), (9, -13 + r)), .5 + .1 * lado
        elif tipo == "bailarina":
            maos = ((-10, -15 - r), (10, -15 - r))
        quadros.append(foliao(tipo, cabeca=(0, r), maos=maos, balanco=lado, i=i, objeto=objeto,
                              cara="pisca" if i == 2 else "normal"))
    return quadros


def festa(tipo):
    quadros = []
    for i in range(8):
        f = 2 * math.pi * i / 8
        s, c = math.sin(f), math.cos(f)
        quica = -round(3 * abs(math.sin(f)))
        comum = dict(cara="feliz", balanco=2 * math.cos(f - .7), i=i)
        if tipo == "palhaco":
            quadros.append(foliao(tipo, x=round(s), y=(0, 1, 0, 0)[i % 4], cabeca=(s, 0), pes=((-4, -2 * (i in (1, 2))), (4, -2 * (i in (5, 6)))),
                                  maos=((-10, -16 + 3 * s), (10, -16 - 3 * s)), objeto=i / 8 + .02, **comum))
        elif tipo == "caboclo":             # avança e recua sacudindo a lança
            quadros.append(foliao(tipo, x=round(2 * s), y=quica, cabeca=(s, 0),
                                  pes=((-5, -4 * max(0, s) + quica * .3), (4, -4 * max(0, -s) + quica * .3)),
                                  maos=((-10, -20 - 4 * c), (10, -19 + 3 * c)), objeto=.25 * c, **comum))
        elif tipo == "ursa":                # pesada: joga o corpo inteiro de um pé para o outro
            quadros.append(foliao(tipo, x=round(2.4 * s), y=(1, 0, -1, 0)[i % 4], cabeca=(2 * s, 0),
                                  pes=((-5, -5 * max(0, s)), (5, -5 * max(0, -s))),
                                  maos=((-11 + s, -23 - 5 * s), (11 + s, -23 + 5 * s)), **comum))
        elif tipo == "pirata":              # finta de espada e chute
            quadros.append(foliao(tipo, x=round(s), y=quica, cabeca=(s, 0),
                                  pes=((-4 - 3 * max(0, -s), -5 * max(0, -s)), (4 + 3 * max(0, s), -5 * max(0, s))),
                                  maos=((-9, -14 - 5 * s), (9, -23 + 4 * c)), objeto=.2 + .9 * c, **comum))
        else:                               # gira na ponta do pé: os braços abrem e fecham
            quadros.append(foliao(tipo, y=(0, -2, -3, -2)[i % 4], cabeca=(0, 0),
                                  pes=((-1, (0, -2, -3, -2)[i % 4]), (2 + 5 * abs(c), -5 - 3 * abs(s))),
                                  maos=((-3 - 8 * abs(c), -32 + 8 * abs(c)), (3 + 8 * abs(c), -32 + 8 * abs(c))),
                                  **{**comum, "balanco": 2 + 3 * abs(s)}))
    return quadros


def triste(tipo):
    quadros = []
    for i in range(4):
        lado = (-1, 0, 1, 0)[i]             # balança a cabeça: que sujeira!
        objeto = {"caboclo": .05, "pirata": 2.7}.get(tipo)
        maos = ((-6, -10), (7, -10)) if i % 2 or tipo in ("caboclo", "pirata") else ((-6, -10), (7, -11))
        quadros.append(foliao(tipo, y=0, cabeca=(lado, 3), maos=maos, cara="triste", balanco=-lado, i=0, objeto=objeto))
    return quadros


CORRIDA = [(-8, -1), (-3, 0), (2, 0), (7, 0), (9, -4), (6, -7), (0, -7), (-6, -4)]


def corredor():
    """Correndo para a esquerda, de braços abanando e cabelo no vento."""
    quadros = []
    for i in range(8):
        f = 2 * math.pi * i / 8
        quadros.append(foliao("corredor", x=0, y=(-1, 0, -2, -3)[i % 4], cabeca=(-2, 0), lado=-1,
                              pes=(CORRIDA[i], CORRIDA[(i + 4) % 8]), cara="feliz", balanco=2 + (i % 4 == 1), i=i,
                              maos=((-6 + 6 * math.cos(f), -16 - 3 * abs(math.cos(f))),
                                    (3 - 7 * math.cos(f), -15 - 3 * abs(math.cos(f))))))
    return quadros


def main():
    for tipo in ("palhaco", "caboclo", "ursa", "pirata", "bailarina"):
        salvar(tipo, parado(tipo) + festa(tipo) + triste(tipo))
    salvar("corredor", corredor())
    print("Foliões prontos em assets/sprites/")


if __name__ == "__main__":
    main()
