"""Desenha os dois personagens e todas as animacoes, pixel por pixel.

A feminina nasceu do player.png do primeiro Carnarcade: orelhas,
blusa amarela e saia listrada. O masculino tem cabelo curto, regata amarela
estampada, bermuda listrada e tornozeleiras. Os dois usam as mesmas poses.
Cada animacao vira uma tira em assets/personagens/feminino/ ou masculino/,
com quadros de 64 x 64 lado a lado.
A sombrinha arremessada, que gira sozinha, vai para assets/sprites/sombrinha.png.
Uso:  python ferramentas/desenhar_personagem.py
"""
import math
import os

import pygame

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "personagens")
LADO = 64
CENTRO, CHAO = 28, 56       # onde ficam o meio do corpo e os pes no quadro

CORES = {
    "K": (30, 22, 42),      # contorno
    "H": (44, 36, 62), "L": (86, 76, 126),                          # cabelo
    "S": (226, 168, 110), "s": (188, 124, 80), "C": (226, 98, 108), # pele
    "Y": (252, 226, 60), "y": (222, 164, 40),                       # amarelo
    "B": (99, 155, 255), "b": (56, 96, 206),                        # azul
    "G": (92, 190, 72), "g": (48, 134, 74),                         # verde
    "R": (222, 62, 66), "r": (166, 40, 58),                         # vermelho
    "W": (255, 255, 255), "w": (206, 210, 230),
    "M": (122, 70, 54), "P": (240, 134, 146),                       # orelhas
    "A": (120, 200, 255),                                           # lagrima
}

CABECA = {
    "frente": ["....HHHHH....",
               "..HHLLLHHHH..",
               ".HHLLHHHHHHH.",
               ".HHHHHHHHHHH.",
               "HHHHHHSHHHHHH",
               "HHHSHSSSHSHHH",
               "HHSSSSSSSSSHH",
               "HHSSSSSSSSSHH",
               "HHSSSSSSSSSHH",
               "HHCCSSSSSCCHH",
               "HHHSSSSSSSHHH",
               "HHH.sssss.HHH",
               "HH.........HH"],
    "costas": ["....HHHHH....",
               "..HHLLLHHHH..",
               ".HHLLLHHHHHH.",
               ".HLLHHHHHHHH.",
               "HHLHHHHHHHHHH",
               "HHHHHHHHHHHHH",
               "HHHHHHHHHHHHH",
               "HHHHHHHHHLHHH",
               "HHHHHHHHHLHHH",
               "HHHHHHHHLLHHH",
               "HHHHHHHHLHHHH",
               "HHHHHHHHHHHHH",
               "HHHHHHHHHHHHH",
               ".HH.HHHHH.HH."],
    "lado": ["....HHHHH....",
             "..HHLLLHHHH..",
             ".HHLLHHHHHHH.",
             ".HHHHHHHHHHHH",
             "HHHHHHHHHHSHH",
             "HHHHHHHSHSSSH",
             "HHHHHHSSSSSS.",
             "HHHHHHSSSSSS.",
             "HHHHHHSSSSSSS",
             "HHHHHHSSCCSS.",
             "HHHHHHSSSSSS.",
             "HHHHH..ssss..",
             ".HHHH........"],
}
ORELHA = [".M.", "MWM", "MWM", "MPM", "MPM", "MPM", "MPM", "MWM", ".M."]
BLUSA = {
    "frente": ["BBYYsssYYBB",
               ".bYBBRBBYb.",
               "..YYYYYYY..",
               "..GGYYYGG..",
               "..yyYYYyy..",
               "..sSSSSSs.."],
    "costas": ["BBYYYYYYYBB",
               ".bYYYYYYYb.",
               "..YYGYGYY..",
               "..YYYGYYY..",
               "..yyYYYyy..",
               "..sSSSSSs.."],
    "lado": ["...YYssY...",
             "...YYBBR...",
             "...YYYYYY..",
             "...yYYGGY..",
             "...yyYYY...",
             "...sSSSS..."],
}
LISTRAS = "BRYGBYRG"

CABECA_MASCULINO = {
    "frente": ["...HHHHHHH...",
               "..HHLLLHHHH..",
               ".HHLLHHHHHHH.",
               ".HHHHHHHHHHH.",
               ".HHHHHHHHHHH.",
               ".HHSHHSSHSHH.",
               ".HHSSSSSSSHH.",
               "SHSSSSSSSSSHS",
               "sSSSSSSSSSSSs",
               ".SCCSSSSSCCS.",
               "..SSSSSSSSS..",
               "...sSSSSSs...",
               "....sssss...."],
    "costas": ["...HHHHHHH...",
               "..HHLLLHHHH..",
               ".HHLLLHHHHHH.",
               ".HLLHHHHHHHH.",
               ".HHHHHHHHHHH.",
               ".HHHHHHHHHHH.",
               ".HHHHHHHHLHH.",
               "SHHHHHHHLLHHS",
               "sHHHHHHHLHHHs",
               ".HHHHHHHHHHH.",
               "..HHHHHHHHH..",
               "...HsHHHsH...",
               "....sssss...."],
    "lado": ["...HHHHHHH...",
             "..HHLLLHHHH..",
             ".HHLLHHHHHHH.",
             ".HHHHHHHHHHHH",
             ".HHHHHHHHHHHH",
             ".HHHHHHHSHSS.",
             ".HHHHHSSSSSS.",
             ".HHHSSHSSSSS.",
             ".HHHSsHSSSSSS",
             "..HHSSSSCCSS.",
             "...HSSSSSSSS.",
             "....sSSSSSs..",
             "....ssss....."],
}
TOPETE = ["....H.H.", ".HHHHHHH"]
REGATA = {
    "frente": [".SBYsssYBS.",
               ".SBYYBYYBS.",
               "..YYGRGYY..",
               "..YBRGRBY..",
               "..yYGBGYy.."],
    "costas": [".SBYYsYYBS.",
               ".SBYYYYYBS.",
               "..YYBYBYY..",
               "..YYGRGYY..",
               "..yYYBYYy.."],
    "lado": ["...BYYs....",
             "...YBSBYY..",
             "...YYSYGY..",
             "...YYYBRG..",
             "...yyYYGY.."],
}
CINTO = "RGBYPGRBYGR"

# o que muda de um personagem para o outro
PELES = {"feminino": ((226, 168, 110), (188, 124, 80)),
         "masculino": ((244, 190, 148), (208, 142, 104))}
GOMOS = ["R", "Y", "B", "G"]


def novo():
    return pygame.Surface((LADO, LADO), pygame.SRCALPHA)


def ponto(img, x, y, cor):
    x, y = round(x), round(y)
    if 0 <= x < LADO and 0 <= y < LADO:
        img.set_at((x, y), CORES[cor])


def carimbar(img, desenho, x, y, inclinar=0):
    """Copia um desenho feito de letras. 'inclinar' empurra o topo para o lado."""
    altura = len(desenho)
    for j, linha in enumerate(desenho):
        empurrao = round(inclinar * (altura - 1 - j) / altura)
        for i, letra in enumerate(linha):
            if letra != ".":
                ponto(img, x + i + empurrao, y + j, letra)


def contornar(img):
    """Pinta de escuro todo ponto vazio encostado no desenho."""
    copia = img.copy()
    for y in range(LADO):
        for x in range(LADO):
            if copia.get_at((x, y))[3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                vx, vy = x + dx, y + dy
                if 0 <= vx < LADO and 0 <= vy < LADO and copia.get_at((vx, vy))[3]:
                    img.set_at((x, y), CORES["K"])
                    break
    return img


def membro(img, inicio, fim, dobra, cor, largura=2):
    """Braco ou perna: vai do inicio ao fim passando pelo joelho ou cotovelo."""
    meio = ((inicio[0] + fim[0]) / 2 + dobra, (inicio[1] + fim[1]) / 2)
    for a, b in ((inicio, meio), (meio, fim)):
        for k in range(13):
            x = a[0] + (b[0] - a[0]) * k / 12
            y = a[1] + (b[1] - a[1]) * k / 12
            for i in range(largura):
                ponto(img, x + i, y, cor)


def sombrinha(mao, angulo, giro):
    """Sombrinha de frevo aberta. 'giro' roda os gomos em volta do cabo."""
    img = novo()
    rad = math.radians(angulo)
    cos, sen = math.cos(rad), math.sin(rad)
    topo = (mao[0] + 11 * sen, mao[1] - 11 * cos)       # onde o pano se abre
    for k in range(25):
        ponto(img, mao[0] - 2 * sen + (topo[0] - mao[0]) * k / 24,
              mao[1] + 2 * cos + (topo[1] - mao[1] - 2 * cos) * k / 24, "M")
    for y in range(LADO):
        for x in range(LADO):
            dx, dy = x - topo[0], y - topo[1]
            u, v = dx * cos + dy * sen, -dx * sen + dy * cos
            if -7.4 <= v <= 0.5 and (u / 9.4) ** 2 + (v / 7.4) ** 2 <= 1:
                # posicao em volta da sombrinha, como se ela fosse redonda
                beira = 9.4 * math.sqrt(max(0.01, 1 - (v / 7.4) ** 2))
                volta = math.asin(max(-1, min(1, u / beira))) / math.pi + 0.5
                cor = GOMOS[math.floor(volta * 3 + giro) % 4]
                if v > -1 or u > 6.2:
                    cor = cor.lower()       # sombra na barra e no lado direito
                ponto(img, x, y, cor)
            elif abs(u) < 0.6 and -9.4 < v < -7:
                ponto(img, x, y, "y")
    return contornar(img)


def rosto(img, vista, x, y, olhos, lagrima=0):
    if vista == "costas":
        return
    if vista == "frente":
        colunas, boca = (3, 9), 6
    else:
        colunas, boca = (10,), 11
    for c in colunas:
        if olhos == "aberto":
            ponto(img, x + c, y + 7, "K")
            ponto(img, x + c, y + 8, "K")
        elif olhos == "fechado":
            ponto(img, x + c, y + 8, "K")
        elif olhos == "feliz":                      # ^ ^
            ponto(img, x + c, y + 7, "K")
            ponto(img, x + c - 1, y + 8, "K")
            ponto(img, x + c + 1, y + 8, "K")
        elif olhos == "dor":                        # > <
            lado = 1 if c < 6 else -1
            ponto(img, x + c, y + 6, "K")
            ponto(img, x + c + lado, y + 7, "K")
            ponto(img, x + c, y + 8, "K")
        elif olhos == "triste":
            ponto(img, x + c, y + 8, "K")
            ponto(img, x + c, y + 7, "K")
            # a lágrima escorre pelo rosto e pinga
            ponto(img, x + c + (lagrima > 3) * (1 if c > 6 else -1), y + 9 + lagrima, "A")
            if lagrima % 3 == 0:
                ponto(img, x + c, y + 9, "A")
    if vista == "lado":
        ponto(img, x + boca - 1, y + 10, "r")
    elif olhos == "feliz":
        for i in (-1, 0, 1):
            ponto(img, x + boca + i, y + 9, "r")
        ponto(img, x + boca, y + 10, "C")
    elif olhos in ("dor", "triste"):
        ponto(img, x + boca, y + 9, "r")
        ponto(img, x + boca - 1, y + 10, "r")
        ponto(img, x + boca + 1, y + 10, "r")
    else:
        ponto(img, x + boca - 1, y + 9, "r")
        ponto(img, x + boca + 1, y + 9, "r")
        ponto(img, x + boca, y + 10, "r")


# Uma pose e um conjunto de numeros. Pes e maos sao medidos a partir do meio
# do corpo e do chao: (-3, 0) e um pe no chao, 3 pontos a esquerda.
POSE = dict(x=0, y=0, pe1x=-3, pe1y=0, pe2x=2, pe2y=0, joelho1=0, joelho2=0,
            mao1x=-8, mao1y=-10, mao2x=8, mao2y=-14, angulo=12, giro=0,
            orelha=0, saia=0, cabeca=0, tronco=0, lagrima=0, vira=0, sem=0)      # sem = 1: de mão vazia


def desenhar_bermuda(corpo, vista, cx, base, p):
    """Cinto colorido e listras. Cada perna da bermuda acompanha o seu pe."""
    meia = 3 if vista == "lado" else 4
    for j, cor in enumerate(" BGG"):
        for i in range(-meia, meia + 1):
            letra = CINTO[i + 4] if j == 0 else cor
            if abs(i) == meia:
                letra = letra.lower() if letra != "P" else "r"
            ponto(corpo, cx + i, base - 13 + j, letra)
    for n, lado in (("1", -1), ("2", 1)):
        inicio = cx + lado * (0.5 if vista == "lado" else 2.5)
        faixas = []
        for j, cor in enumerate("YRB"):
            t = (j + 1) / 7
            x = inicio + (CENTRO + p[f"pe{n}x"] + (0 if lado > 0 else 1) - inicio) * t
            faixas.append((math.floor(x - 1), base - 9 + j + min(0, p[f"pe{n}y"]) * t * 0.8, cor))
        # primeiro o forro, depois as listras: assim nenhuma some no movimento
        for subir in (1, 0):
            for x, y, cor in faixas:
                for i in range(4):
                    ponto(corpo, x + i, y - subir, cor)


def desenhar(quem, vista, olhos="aberto", **mudancas):
    homem = quem == "masculino"
    CORES["S"], CORES["s"] = PELES[quem]
    p = {**POSE, **mudancas}
    cx, base = CENTRO + p["x"], CHAO + p["y"]
    quadril = base - 8
    ombro = base - 18
    topo_cabeca = round(base - 31 + p["cabeca"])
    peito = cx + p["tronco"]                # onde ficam os ombros quando o corpo inclina
    camadas = []

    # pernas e sapatos
    pernas = novo()
    afastar = 1 if vista == "lado" else 3
    for lado, n, cor in ((-1, "1", "s" if vista == "lado" else "S"), (1, "2", "S")):
        quad = (cx + (lado * afastar if lado < 0 else afastar - 1), quadril)
        pe = (CENTRO + p[f"pe{n}x"], CHAO + p[f"pe{n}y"] - 2)
        membro(pernas, quad, pe, p[f"joelho{n}"], cor)
        if homem:           # descalco, com tornozeleira colorida
            for i in range(-1 if vista != "lado" else 0, 3):
                ponto(pernas, pe[0] + i, pe[1] + 1, cor)
            for i, faixa in enumerate("YRG" if vista != "lado" else "RG"):
                ponto(pernas, pe[0] + i - (vista != "lado"), pe[1] - 1, faixa)
            continue
        for i in range(-1 if vista != "lado" else 0, 3):
            ponto(pernas, pe[0] + i, pe[1] + 1, "R" if cor == "S" else "r")
            if 0 <= i < 2:
                ponto(pernas, pe[0] + i, pe[1], "Y")
    camadas.append(contornar(pernas))

    # roupa de baixo: bermuda, ou saia que alarga e balanca na barra
    corpo = novo()
    if homem:
        desenhar_bermuda(corpo, vista, cx, base, p)
    for j, meia in enumerate(() if homem else (4, 5, 5, 6, 7)):
        if vista == "lado":
            meia -= 1
        balanco = p["saia"] * j / 4
        for i in range(-meia, meia + 1):
            cor = LISTRAS[(i + 8) % 8]
            if j == 4:
                cor = "Y" if i % 2 else "R"
            elif abs(i) == meia:
                cor = cor.lower()
            ponto(corpo, cx + i + balanco, base - 12 + j, cor)
    carimbar(corpo, (REGATA if homem else BLUSA)[vista], round(cx) - 5, round(base - 18), p["tronco"] * 1.2)
    contornar(corpo)

    # bracos
    def braco(n, lado):
        img = novo()
        mao = (CENTRO + p[f"mao{n}x"], CHAO + p[f"mao{n}y"])
        inicio = (peito + (0 if vista == "lado" else lado * 5), ombro + 1)
        membro(img, inicio, mao, lado * 1.2, "S")
        if not homem:       # manga azul
            ponto(img, inicio[0], inicio[1], "B")
            ponto(img, inicio[0] + 1, inicio[1], "B")
        return contornar(img), mao

    livre, _ = braco("1", -1)
    segura, mao = braco("2", 1)
    guarda = sombrinha((mao[0] + 1, mao[1]), p["angulo"], p["giro"]) if not p["sem"] else novo()

    # cabeca e orelhas
    cabeca = novo()
    hx = round(peito + p["vira"]) - 6
    if homem:               # o topete balanca como as orelhas dela
        carimbar(cabeca, TOPETE, hx + 2, topo_cabeca - 1, p["orelha"] / 2)
    elif vista == "lado":
        carimbar(cabeca, ORELHA, hx + 2, topo_cabeca - 8, p["orelha"])
        carimbar(cabeca, ORELHA, hx + 6, topo_cabeca - 8, p["orelha"])
    else:
        carimbar(cabeca, ORELHA, hx + 1, topo_cabeca - 7, p["orelha"] - 1)
        carimbar(cabeca, ORELHA, hx + 9, topo_cabeca - 7, p["orelha"] + 1)
    carimbar(cabeca, (CABECA_MASCULINO if homem else CABECA)[vista], hx, topo_cabeca)
    rosto(cabeca, vista, hx, topo_cabeca, olhos, p["lagrima"])
    contornar(cabeca)

    if vista == "costas":
        ordem = [guarda, segura, livre] + camadas + [corpo, cabeca]
    elif vista == "lado":
        ordem = [livre] + camadas + [corpo, guarda, cabeca, segura]
    else:
        ordem = [guarda] + camadas + [corpo, livre, segura, cabeca]
    final = novo()
    for img in ordem:
        final.blit(img, (0, 0))
    return final


# ------------------------------------------------------------ animacoes
def parado(quem):
    """Respira, joga o peso de um lado para o outro, pisca, olha em volta e roda a sombrinha."""
    quadros = []
    for i in range(16):
        f = 2 * math.pi * i / 16
        respira = round(0.5 - 0.5 * math.cos(2 * f))
        lado = math.sin(f)
        quadros.append(desenhar(
            quem, "frente", "fechado" if i in (6, 14) else "aberto", cabeca=respira,
            x=round(lado * .8), vira=(0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, -1, -1, -1, 0, 0)[i],
            pe2y=-2 if i in (3, 5) else 0, pe1y=-2 if i in (11, 13) else 0,     # bate o pé no ritmo
            mao1x=-8 - max(0, lado), mao1y=-10 + respira, mao2x=8 + .6 * lado, mao2y=-14 + respira,
            angulo=12 + 7 * math.sin(f - .6), giro=i / 4, saia=1.2 * math.cos(f), orelha=1.8 * math.sin(f - .9)))
    return quadros


# Corrida: onde fica um pé em cada quadro (x, altura e joelho). O outro está meia volta adiante.
CORRIDA = [(7, -1, 0), (3, 0, 1), (-2, 0, 1), (-7, 0, 0), (-9, -4, 1), (-6, -7, 3), (0, -6, 4), (5, -4, 2)]


def andar(quem, vista):
    """Contato, afunda, empurra e voa. O tronco vai na frente; orelhas, saia e sombrinha vêm atrás."""
    quadros = []
    for i in range(8):
        f = 2 * math.pi * i / 8
        sobe = (0, 1, -1, -2)[i % 4]
        atras = (0, 1, -1, -2)[(i - 1) % 4]         # o que balança chega um quadro depois
        a, b = CORRIDA[i], CORRIDA[(i + 4) % 8]
        quadros.append(desenhar(
            quem, vista, y=sobe, tronco=2, cabeca=(0, 1, 0, 0)[i % 4],
            pe1x=a[0], pe1y=a[1], joelho1=a[2], pe2x=b[0], pe2y=b[1], joelho2=b[2],
            mao1x=1 - 8 * math.cos(f), mao1y=-12 - 2 * abs(math.cos(f)) + sobe,
            mao2x=11 + math.cos(f), mao2y=-16 + atras, angulo=4 - 5 * atras,
            giro=i / 2, saia=-2 - .8 * atras, orelha=-4 + 1.4 * atras))
    return quadros


def misturar(chaves, entre):
    """Cria os quadros do meio entre as poses-chave, acelerando e freando."""
    poses = []
    for n, (olhos, a) in enumerate(chaves):
        b = {**POSE, **chaves[(n + 1) % len(chaves)][1]}
        a = {**POSE, **a}
        for k in range(entre):
            t = k / entre
            t = t * t * (3 - 2 * t)
            poses.append((olhos, {c: a[c] + (b[c] - a[c]) * t for c in a}))
    return poses


def danca(quem):
    """Passos de frevo: agacha, salta chutando para um lado, cruza e repete."""
    agacha = dict(y=4, pe1x=-7, pe2x=6, joelho1=-2, joelho2=2, mao1x=-9, mao1y=-7,
                  mao2x=8, mao2y=-10, angulo=22, orelha=0, cabeca=1)
    chute_dir = dict(y=-6, x=-1, pe1x=-3, pe1y=-6, joelho1=-2, pe2x=10, pe2y=-11,
                     mao1x=-9, mao1y=-23, mao2x=8, mao2y=-24, angulo=2,
                     orelha=-2, saia=2)
    chute_esq = dict(y=-6, x=1, pe1x=-11, pe1y=-11, pe2x=2, pe2y=-6, joelho2=2,
                     mao1x=-9, mao1y=-21, mao2x=8, mao2y=-24, angulo=20,
                     orelha=2, saia=-2)
    tesoura = dict(y=0, pe1x=3, pe2x=-4, mao1x=-9, mao1y=-15, mao2x=9, mao2y=-18,
                   angulo=-4, orelha=0)
    abre = dict(y=2, pe1x=-8, pe2x=7, mao1x=-10, mao1y=-20, mao2x=10, mao2y=-20, angulo=14, orelha=1, saia=1)
    tesoura2 = dict(y=0, pe1x=2, pe2x=-3, mao1x=-8, mao1y=-12, mao2x=8, mao2y=-22, angulo=26, orelha=-1, saia=-1)
    chaves = [("feliz", agacha), ("feliz", chute_dir), ("feliz", agacha),
              ("feliz", chute_esq), ("aberto", agacha), ("feliz", tesoura), ("feliz", abre), ("feliz", tesoura2)]
    poses = misturar(chaves, 4)
    return [desenhar(quem, "frente", olhos, **{**p, "giro": 4 * i / len(poses) * 2})
            for i, (olhos, p) in enumerate(poses)]


def pular(quem):
    """0 dá o impulso, 1 sobe encolhendo, 2 flutua no alto, 3 começa a cair, 4 procura o chão."""
    return [
        desenhar(quem, "lado", y=-3, tronco=1, pe1x=-7, pe1y=-1, pe2x=5, pe2y=-8, joelho2=3, mao1x=-5, mao1y=-23,
                 mao2x=9, mao2y=-24, angulo=2, giro=0, orelha=-5, saia=-2, cabeca=-1),
        desenhar(quem, "lado", y=-3, tronco=1, pe1x=-6, pe1y=-6, joelho1=2, pe2x=5, pe2y=-9, joelho2=3, mao1x=-7,
                 mao1y=-20, mao2x=9, mao2y=-22, angulo=4, giro=1, orelha=-3, saia=-1),
        desenhar(quem, "lado", "feliz", y=-3, pe1x=-5, pe1y=-7, joelho1=3, pe2x=4, pe2y=-7, joelho2=3, mao1x=-9,
                 mao1y=-17, mao2x=9, mao2y=-21, angulo=0, giro=2, saia=1),
        desenhar(quem, "lado", y=-2, pe1x=-7, pe1y=-5, joelho1=1, pe2x=5, pe2y=-4, mao1x=-9, mao1y=-21, mao2x=8,
                 mao2y=-24, angulo=-6, giro=3, orelha=3, saia=2),
        desenhar(quem, "lado", y=-2, tronco=-1, pe1x=-4, pe1y=-2, pe2x=5, pe2y=-1, mao1x=-8, mao1y=-24, mao2x=8,
                 mao2y=-26, angulo=-10, giro=4, orelha=5, saia=2, cabeca=1)]


def pousar(quem):
    """Amortece a queda com os joelhos e levanta."""
    return [
        desenhar(quem, "lado", "fechado", y=4, tronco=1, cabeca=1, pe1x=-5, pe2x=5, joelho1=-1, joelho2=2, mao1x=-8,
                 mao1y=-6, mao2x=10, mao2y=-9, angulo=20, giro=4, orelha=-3, saia=2),
        desenhar(quem, "lado", y=2, tronco=1, pe1x=-4, pe2x=4, joelho2=1, mao1x=-7, mao1y=-8, mao2x=9, mao2y=-13,
                 angulo=14, giro=4.5, orelha=2, saia=-1)]


def bater(quem):
    """Arma a sombrinha atrás da cabeça e desce com ela na frente, dando um passo."""
    poses = [(-2, -25, -62, -1, (-4, 3)), (4, -28, -18, 0, (-4, 4)), (11, -23, 38, 2, (-6, 6)),
             (13, -16, 84, 3, (-7, 7)), (12, -12, 108, 3, (-7, 7)), (10, -13, 62, 1, (-5, 5))]
    return [desenhar(quem, "lado", y=1 if i in (3, 4) else 0, tronco=tronco, pe1x=pe[0], pe2x=pe[1],
                     mao1x=(-3, -4, -7, -8, -8, -6)[i], mao1y=-13, mao2x=x, mao2y=y, angulo=angulo, giro=i / 2,
                     orelha=(2, 1, -4, -5, -2, 1)[i], saia=(1, 0, -2, -2, -1, 0)[i])
            for i, (x, y, angulo, tronco, pe) in enumerate(poses)]


def jogar(quem):
    """Leva a sombrinha para trás e solta; a mão segue vazia para a frente."""
    return [
        desenhar(quem, "lado", tronco=-1, pe1x=-5, pe2x=4, mao1x=6, mao1y=-15, mao2x=-6, mao2y=-22, angulo=-50,
                 orelha=2),
        desenhar(quem, "lado", tronco=2, pe1x=-6, pe2x=6, mao1x=-5, mao1y=-14, mao2x=10, mao2y=-22, sem=1,
                 orelha=-4, saia=-2),
        desenhar(quem, "lado", tronco=3, y=1, pe1x=-7, pe2x=7, mao1x=-8, mao1y=-13, mao2x=12, mao2y=-17, sem=1,
                 orelha=-5, saia=-2),
        desenhar(quem, "lado", tronco=1, pe1x=-5, pe2x=5, mao1x=-7, mao1y=-12, mao2x=9, mao2y=-14, sem=1, orelha=1)]


def arremessada():
    """A sombrinha sozinha, dando uma volta inteira em oito quadros de 32 x 32."""
    quadros = []
    for i in range(8):
        rad = math.radians(45 * i)
        mao = (32 - 7 * math.sin(rad), 32 + 7 * math.cos(rad))      # o meio dela fica no centro
        quadros.append(sombrinha(mao, 45 * i, i / 2).subsurface((16, 16, 32, 32)))
    return quadros


def dano(quem):
    """O tranco joga a cabeça para trás; depois o corpo treme e a sombrinha gira solta."""
    quadros = []
    for i, (x, y, tronco, cabeca, mao1, mao2, angulo) in enumerate((
            (0, -3, -3, 0, (-11, -25), (9, -25), 64), (-1, -2, -4, 1, (-12, -21), (11, -20), 80),
            (0, 0, -2, 1, (-10, -14), (11, -14), 72), (1, 1, 1, 2, (-9, -10), (10, -12), 58),
            (0, 0, 0, 1, (-9, -12), (9, -13), 50))):
        quadros.append(desenhar(
            quem, "frente", "dor", x=x, y=y, tronco=tronco, cabeca=cabeca, pe1x=-7 + i % 2, pe1y=min(0, y),
            pe2x=6 - i % 2, pe2y=min(0, 2 * y), mao1x=mao1[0], mao1y=mao1[1], mao2x=mao2[0], mao2y=mao2[1],
            angulo=angulo, giro=i / 2, orelha=(-5, -3, 2, 4, 1)[i], saia=(2, 2, -1, -2, 0)[i]))
    return quadros


def triste(quem):
    """Soluça, a lágrima escorre e a mão enxuga o olho."""
    quadros = []
    for i in range(12):
        soluco = (0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0)[i]
        enxuga = (0, 0, 0, 0, 0, .5, 1, 1, 1, 1, .5, 0)[i]
        quadros.append(desenhar(
            quem, "frente", "fechado" if i in (7, 8) else "triste", cabeca=2 + soluco, lagrima=i % 6,
            y=soluco, pe1y=0, pe2y=0,
            mao1x=-6 + 2 * enxuga + (i in (7, 9)), mao1y=-8 - 13 * enxuga, mao2x=7, mao2y=-9 + soluco,
            angulo=68 + 3 * soluco, orelha=(0, 0, 1, -1, 1, 0, 0, 0, 0, 0, 0, 0)[i], giro=0))
    return quadros


def main():
    for quem in PELES:
        pasta = os.path.join(PASTA, quem)
        os.makedirs(pasta, exist_ok=True)
        animacoes = {"parado": parado(quem), "andar": andar(quem, "lado"),
                     "pular": pular(quem), "pousar": pousar(quem), "danca": danca(quem),
                     "dano": dano(quem), "triste": triste(quem), "bater": bater(quem),
                     "jogar": jogar(quem)}
        for nome, quadros in animacoes.items():
            tira = pygame.Surface((LADO * len(quadros), LADO), pygame.SRCALPHA)
            for i, quadro in enumerate(quadros):
                tira.blit(quadro, (i * LADO, 0))
            pygame.image.save(tira, os.path.join(pasta, nome + ".png"))
        print(quem, "pronto")
    tira = pygame.Surface((32 * 8, 32), pygame.SRCALPHA)
    for i, quadro in enumerate(arremessada()):
        tira.blit(quadro, (i * 32, 0))
    pygame.image.save(tira, os.path.join(PASTA, "..", "sprites", "sombrinha.png"))


if __name__ == "__main__":
    main()
