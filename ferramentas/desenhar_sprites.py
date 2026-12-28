"""Desenha os lixos, a latinha, a mancha, os blocos da ponte, o trio elétrico e o Galo.

Tudo vai para assets/sprites/. Para mudar um desenho, altere aqui e rode de novo.
Uso:  python ferramentas/desenhar_sprites.py
"""
import math
import os
import random

import pygame

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites")

CONTORNO = (30, 22, 42)
CORES = {
    "K": CONTORNO, "W": (255, 255, 255), "w": (206, 214, 234), "q": (150, 162, 196),
    "R": (226, 58, 66), "r": (160, 36, 58), "Y": (255, 218, 64), "y": (222, 156, 40),
    "G": (74, 190, 90), "g": (36, 124, 74), "B": (72, 138, 246), "b": (40, 78, 184),
    "P": (244, 104, 176), "p": (176, 56, 140), "O": (250, 146, 50), "o": (196, 92, 34),
    "V": (150, 90, 214), "v": (98, 52, 156), "S": (214, 150, 100), "s": (168, 104, 70),
    "M": (126, 78, 56), "m": (84, 50, 44), "C": (86, 220, 226), "D": (62, 56, 86),
    "d": (44, 38, 64), "E": (116, 110, 140), "e": (86, 80, 110),
}


def tela(largura, altura):
    return pygame.Surface((largura, altura), pygame.SRCALPHA)


def contornar(imagem):
    """Põe um pixel escuro em volta de tudo o que foi desenhado."""
    mascara = pygame.mask.from_surface(imagem)
    borda = mascara.to_surface(setcolor=CONTORNO, unsetcolor=(0, 0, 0, 0))
    pronta = tela(*imagem.get_size())
    for passo in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        pronta.blit(borda, passo)
    pronta.blit(imagem, (0, 0))
    return pronta


def carimbar(img, linhas, x, y):
    for j, linha in enumerate(linhas):
        for i, letra in enumerate(linha):
            if letra != ".":
                img.set_at((x + i, y + j), CORES[letra])


def salvar(nome, quadros):
    """Salva os quadros lado a lado, em uma tira."""
    largura, altura = quadros[0].get_size()
    tira = tela(largura * len(quadros), altura)
    for i, quadro in enumerate(quadros):
        tira.blit(quadro, (i * largura, 0))
    pygame.image.save(tira, os.path.join(PASTA, nome + ".png"))


# ---------------------------------------------------------------- lixos
LIXOS = {
    "garrafa": ["..YY..", "..gg..", "..GG..", "..GG..", ".GGGg.", "GWGGGg", "GWGGGg",
                "YYYYYy", "YRRRYy", "YYYYYy", "GWGGGg", "GGGGGg", "gGGGgg"],
    "lata": [".wwwwww.", "wqqWWqqw", "RRWRRRRr", "RRWRRRRr", "RWWWWWWr", "RRYYYYRr",
             "RWWWWWWr", "RRWRRRRr", "RRWRRRRr", ".qwwwwq."],
    "copo": ["......RR.", ".....RR..", "WWWWWWWWW", "wWwwwwwwq", ".Wwwwwwq.", ".WBBBBBb.",
             ".WBYYBBb.", ".WBBBBBb.", "..Wwwwq..", "..Wwwwq..", "..wwwqq.."],
    "confete": ["......Y.P......", "...G..RB.Y.....", "..PYBGYPRG.B...", ".RBGPYRBGYPR.Y.",
                "YGPRYBGPYRBGPRB", "BRYGBPRYGBRYPGR"],
}


def lixos():
    for nome, linhas in LIXOS.items():
        q = tela(18, 18)
        largura = max(len(l) for l in linhas)
        carimbar(q, linhas, (18 - largura) // 2, 17 - len(linhas))
        salvar(nome, [contornar(q)])


def girar(imagem, angulo):
    """Gira sem borrar: amplia 8 vezes arredondando os cantos, gira e volta ao tamanho."""
    largura, altura = imagem.get_size()
    grande = imagem
    for _ in range(3):
        grande = pygame.transform.scale2x(grande)
    girada = pygame.transform.rotate(grande, angulo)
    folha = tela(largura * 8, altura * 8)
    folha.blit(girada, girada.get_rect(center=(largura * 4, altura * 4)))
    return pygame.transform.scale(folha, (largura, altura))


def lixos_vivos():
    """O lixo parado na rua dá um pulinho, bambeia para os lados e assenta."""
    for nome in ("garrafa", "lata", "copo"):
        linhas = LIXOS[nome]
        q = tela(18, 18)
        carimbar(q, linhas, (18 - max(len(l) for l in linhas)) // 2, 17 - len(linhas))
        quadros = []
        for angulo, alto in ((0, 0), (0, 0), (0, 0), (0, -1), (12, -2), (6, 0), (-10, 0), (-4, 0), (4, 0), (0, 0)):
            torto = tela(18, 18)
            torto.blit(girar(q, angulo) if angulo else q, (0, alto))
            quadros.append(contornar(torto))
        salvar(nome + "_vivo", quadros)
    quadros = []                            # o papel picado se mexe com o vento
    for i in range(10):
        q = tela(18, 18)
        for j, letras in enumerate(LIXOS["confete"]):
            for k, letra in enumerate(letras):
                if letra != ".":
                    solto = (k * 3 + j * 5) % 7 == 0 and j < 3
                    dx = round(1.4 * math.sin(2 * math.pi * i / 10 + k)) if solto else 0
                    dy = -round(1.5 + 1.5 * math.sin(2 * math.pi * i / 10 + k * 2)) if solto else 0
                    cor = letra if not solto or (i + k) % 5 else "W"
                    q.set_at((max(1, min(16, 1 + k + dx)), 11 + j + dy), CORES[cor])
        quadros.append(contornar(q))
    salvar("confete_vivo", quadros)


def latinha():
    """A lata vem rolando e quicando de leve."""
    q = tela(16, 16)
    carimbar(q, LIXOS["lata"], 4, 3)
    quadros = []
    for i in range(8):
        torto = tela(16, 16)
        torto.blit(girar(q, 45 * i), (0, (0, 1, 0, -1)[i % 4]))
        quadros.append(contornar(torto))
    salvar("latinha", quadros)


def linha(q, cor, a, b, grossura=2):
    pygame.draw.line(q, CORES[cor], a, b, grossura)


def mancha():
    """Óleo na rua: o brilho corre e uma bolha cresce e estoura."""
    quadros = []
    for i in range(6):
        q = tela(48, 6)
        pygame.draw.ellipse(q, (92, 60, 120), (0, 1, 48, 5))
        pygame.draw.ellipse(q, (150, 104, 190), (3, 1, 40, 3))
        for x, largura in ((7 + i * 2, 9), (28 + i, 4)):
            pygame.draw.line(q, (230, 210, 255), (x, 2 + x % 2 * 0), (x + largura, 2))
        pygame.draw.line(q, (86, 220, 226), (18 + i * 2, 3), (22 + i * 2, 3))
        for n, x in enumerate((13, 36)):
            fase = (i + n * 3) % 6
            if fase in (1, 2, 3):
                pygame.draw.circle(q, (190, 150, 226), (x, 3), (1, 2, 2)[fase - 1])
                q.set_at((x - 1, 2 if fase < 2 else 1), (255, 255, 255))
            elif fase == 4:
                for dx in (-3, 0, 3):
                    q.set_at((x + dx, abs(dx) // 3), (230, 210, 255))
        quadros.append(q)
    salvar("mancha", quadros)


# ---------------------------------------------------------------- ponte
def blocos():
    # piso da ponte: calçada em ondas, meio-fio e viga de concreto
    piso = tela(16, 46)
    piso.fill((150, 140, 152))
    for x in range(16):
        onda = round(1.5 * math.sin(x * math.pi / 8))
        for y in range(1, 9):
            preto = (y + onda) % 8 in (3, 4, 5)
            piso.set_at((x, y), (74, 66, 92) if preto else (226, 214, 204))
    pygame.draw.rect(piso, (250, 240, 226), (0, 0, 16, 1))
    pygame.draw.rect(piso, CONTORNO, (0, 9, 16, 1))
    pygame.draw.rect(piso, (178, 166, 172), (0, 10, 16, 3))
    pygame.draw.rect(piso, (112, 102, 126), (0, 22, 16, 3))
    pygame.draw.rect(piso, (0, 0, 0, 0), (0, 25, 16, 21))
    pygame.draw.rect(piso, CONTORNO, (0, 25, 16, 1))
    pygame.draw.rect(piso, (112, 102, 126), (7, 14, 2, 6))

    # ponta quebrada, com o ferro aparecendo; o jogo espelha para o outro lado
    ponta = piso.copy()
    for y in range(26):
        falta = (0, 0, 0, 1, 2, 1, 0, 2, 3, 2, 3, 5, 4, 3, 5, 6, 5, 4, 6, 7, 6, 8, 9, 8, 9, 10)[y]
        pygame.draw.rect(ponta, (0, 0, 0, 0), (16 - falta, y, falta, 1))
        if falta:
            ponta.set_at((15 - falta, y), CONTORNO)
    for y in (12, 18):
        pygame.draw.line(ponta, CORES["o"], (10, y), (15, y + 1))
    salvar("piso_ponte", [piso, ponta])

    pilar = tela(26, 24)
    pygame.draw.rect(pilar, (112, 102, 126), (3, 0, 20, 24))
    pygame.draw.rect(pilar, (150, 140, 152), (0, 0, 26, 4))
    pygame.draw.rect(pilar, (150, 140, 152), (4, 4, 5, 20))
    pygame.draw.rect(pilar, (80, 72, 98), (18, 4, 5, 20))
    salvar("pilar", [pilar])

    caixa = tela(16, 16)            # caixa de som
    caixa.fill(CONTORNO)
    pygame.draw.rect(caixa, CORES["D"], (1, 1, 14, 14))
    pygame.draw.rect(caixa, CORES["E"], (1, 1, 14, 1))
    pygame.draw.circle(caixa, CORES["d"], (8, 9), 5)
    pygame.draw.circle(caixa, CORES["P"], (8, 9), 4, 1)
    pygame.draw.circle(caixa, CORES["E"], (8, 9), 1)
    pygame.draw.rect(caixa, CORES["Y"], (3, 3, 3, 1))
    pygame.draw.rect(caixa, CORES["C"], (10, 3, 3, 1))
    salvar("caixa", [caixa])

    tabua = tela(16, 16)            # passarela de madeira com franja de carnaval
    pygame.draw.rect(tabua, CORES["O"], (0, 0, 16, 2))
    pygame.draw.rect(tabua, CORES["o"], (0, 2, 16, 2))
    pygame.draw.rect(tabua, CONTORNO, (0, 4, 16, 1))
    pygame.draw.line(tabua, CORES["m"], (7, 0), (7, 3))
    for i, cor in enumerate("RYGB"):
        pygame.draw.polygon(tabua, CORES[cor], [(i * 4, 5), (i * 4 + 3, 5), (i * 4 + 1, 8)])
    salvar("tabua", [tabua])

    grade = tela(32, 22)            # guarda-corpo da ponte
    pygame.draw.rect(grade, (206, 196, 200), (0, 0, 32, 3))
    pygame.draw.rect(grade, (130, 120, 142), (0, 3, 32, 1))
    pygame.draw.rect(grade, (170, 160, 172), (0, 18, 32, 4))
    for x in range(2, 32, 8):
        pygame.draw.rect(grade, (190, 180, 188), (x, 4, 3, 14))
        pygame.draw.rect(grade, (130, 120, 142), (x + 3, 4, 1, 14))
    salvar("grade", [grade])

    poste = tela(28, 112)
    pygame.draw.rect(poste, (54, 60, 84), (12, 12, 3, 100))
    pygame.draw.rect(poste, (92, 100, 128), (12, 12, 1, 100))
    pygame.draw.rect(poste, (54, 60, 84), (9, 102, 9, 10))
    pygame.draw.rect(poste, (54, 60, 84), (4, 14, 19, 2))
    for x in (4, 22):
        pygame.draw.circle(poste, (255, 240, 190), (x, 9), 4)
        pygame.draw.circle(poste, (255, 255, 240), (x - 1, 8), 2)
        pygame.draw.rect(poste, (54, 60, 84), (x - 2, 13, 5, 2))
    salvar("poste", [poste])


def trio():
    """Trio elétrico: a banda pula e toca, as caixas batem, as luzes correm e as rodas giram."""
    quadros = []
    for n in range(8):
        f = 2 * math.pi * n / 8
        batida = (2, 1, 0, 0)[n % 4]
        q = tela(112, 58)
        pygame.draw.rect(q, CORES["V"], (6, 26, 80, 22))
        pygame.draw.rect(q, CORES["v"], (6, 43, 80, 1))
        pygame.draw.rect(q, CORES["P"], (6, 26, 80, 3))
        pygame.draw.rect(q, CORES["Y"], (6, 44, 80, 4))
        for i in range(4):
            x = 10 + i * 19
            pygame.draw.rect(q, CORES["d"], (x, 30, 15, 13))
            for cx, raio in ((x + 4, 2 + batida), (x + 11, 4 - batida)):
                pygame.draw.circle(q, CORES["E"], (cx, 36), raio)
                pygame.draw.circle(q, CORES["d"], (cx, 36), 1)
        pygame.draw.rect(q, CORES["B"], (88, 28, 18, 20))       # cabine
        pygame.draw.rect(q, CORES["b"], (88, 44, 18, 4))
        pygame.draw.rect(q, CORES["C"], (95, 31, 9, 8))
        linha(q, "W", (97 + n % 4, 38), (99 + n % 4, 32), 1)
        pygame.draw.rect(q, CORES["Y" if n % 4 else "W"], (103, 43, 4, 3))
        for x in (18, 32, 74, 96):
            pygame.draw.circle(q, CORES["d"], (x, 50), 6)
            pygame.draw.circle(q, CORES["E"], (x, 50), 3)
            for k in range(2):
                a = f / 2 + k * math.pi / 2
                dx, dy = 3 * math.cos(a), 3 * math.sin(a)
                linha(q, "w", (x - dx, 50 - dy), (x + dx, 50 + dy), 1)
        pygame.draw.rect(q, CORES["R"], (4, 4, 84, 4))          # toldo com luzes que correm
        for i in range(12):
            pygame.draw.rect(q, CORES["WYO"[(i - n) % 3]], (6 + i * 7, 5, 3, 2))
        for i in range(21):                                     # franja no vento
            pygame.draw.rect(q, CORES["YPC"[i % 3]], (4 + i * 4, 8, 3, 2 + ((i + n) % 4 == 0)))
        for x in (6, 45, 84):
            pygame.draw.rect(q, CORES["w"], (x, 8, 2, 18))
        for i, (x, cor) in enumerate(((16, "Y"), (30, "G"), (54, "O"), (70, "C"))):
            pele = "S" if i % 2 else "s"
            y = 13 - round(3 * abs(math.sin(f + i * .8)))
            linha(q, "b", (x + 1, y + 12), (x, 25), 2)
            linha(q, "b", (x + 4, y + 12), (x + 4, 25), 2)
            pygame.draw.rect(q, CORES[cor], (x - 1, y + 5, 7, 8))
            pygame.draw.rect(q, CORES[pele], (x, y, 5, 5))
            pygame.draw.rect(q, CORES["K" if i != 2 else "R"], (x - 1, y - 1, 7, 2))
            q.set_at((x + 3, y + 3), CONTORNO)
            mexe = math.sin(2 * f + i)
            if i == 0:                      # trombone, com a vara indo e vindo
                linha(q, "Y", (x + 4, y + 5), (x + 10 + round(2 * mexe), y + 4), 1)
                pygame.draw.polygon(q, CORES["y"], [(x + 8, y + 1), (x + 12, y - 2), (x + 12, y + 4)])
            elif i == 1:                    # tambor
                pygame.draw.rect(q, CORES["R"], (x - 2, y + 9, 9, 4))
                pygame.draw.rect(q, CORES["W"], (x - 2, y + 8, 9, 1))
                linha(q, "M", (x + 6, y + 6), (x + 4, y + 7 - round(3 * max(0, mexe))), 1)
                linha(q, "M", (x - 2, y + 6), (x, y + 7 - round(3 * max(0, -mexe))), 1)
            elif i == 2:                    # guitarra baiana
                linha(q, "M", (x - 1, y + 11), (x + 9, y + 6), 2)
                pygame.draw.circle(q, CORES["R"], (x, y + 10), 3)
                linha(q, pele, (x + 5, y + 6), (x + 2, y + 9 + round(mexe)), 1)
            else:                           # cantora com o braço para cima
                linha(q, pele, (x, y + 6), (x + 2, y + 4), 2)
                linha(q, pele, (x + 5, y + 6), (x + 8 + round(mexe), y + 1), 2)
        for x in range(6, 86, 6):
            pygame.draw.rect(q, CORES["w"], (x, 21, 1, 5))
        pygame.draw.rect(q, CORES["w"], (6, 20, 80, 1))
        quadros.append(contornar(q))
    salvar("trio", quadros)


def predios():
    """Duas silhuetas brancas (o jogo pinta conforme a hora) e as janelas acesas."""
    sorteio = random.Random(1537)       # ano de fundação do Recife
    longe, perto = tela(640, 110), tela(640, 70)
    janelas_longe, janelas_perto = tela(640, 110), tela(640, 70)
    amarelos = [(255, 226, 130), (255, 196, 96), (190, 230, 255)]
    x = 0
    while x < 640:
        largura = sorteio.choice((22, 28, 34, 40))
        altura = sorteio.randint(38, 100)
        largura = min(largura, 640 - x)
        topo = 110 - altura
        pygame.draw.rect(longe, (255, 255, 255), (x, topo, largura, altura))
        if altura > 76:
            pygame.draw.rect(longe, (255, 255, 255), (x + 5, topo - 5, max(1, largura - 10), 5))
            pygame.draw.rect(longe, (255, 255, 255), (x + largura // 2, max(0, topo - 14), 1, 12))
        for jx in range(x + 3, x + largura - 3, 5):
            for jy in range(topo + 5, 104, 6):
                if sorteio.random() < 0.33:
                    pygame.draw.rect(janelas_longe, sorteio.choice(amarelos), (jx, jy, 2, 3))
        x += largura + sorteio.choice((0, 0, 0, 6))
    x = 0
    while x < 640:                      # sobrados na beira do rio
        largura = min(sorteio.choice((24, 28, 32)), 640 - x)
        altura = sorteio.randint(30, 44)
        topo = 70 - altura
        pygame.draw.rect(perto, (255, 255, 255), (x, topo, largura - 1, altura))
        meio, tipo = x + largura // 2, sorteio.randint(0, 2)
        if tipo == 0:                   # telhado de duas águas
            pygame.draw.polygon(perto, (255, 255, 255),
                                [(x, topo), (meio, topo - 10), (x + largura - 2, topo)])
        elif tipo == 1:                 # fachada em degraus
            pygame.draw.rect(perto, (255, 255, 255), (x + 5, topo - 5, largura - 11, 5))
            pygame.draw.rect(perto, (255, 255, 255), (meio - 4, topo - 9, 7, 5))
        else:                           # duas pontas
            pygame.draw.rect(perto, (255, 255, 255), (x + 1, topo - 6, 3, 6))
            pygame.draw.rect(perto, (255, 255, 255), (x + largura - 6, topo - 6, 3, 6))
        for jx in range(x + 4, x + largura - 6, 7):
            for jy in range(topo + 6, 60, 12):
                if sorteio.random() < 0.6:
                    pygame.draw.rect(janelas_perto, sorteio.choice(amarelos), (jx, jy, 3, 6))
        x += largura
    for nome, img in (("predios_longe", longe), ("predios_perto", perto),
                      ("janelas_longe", janelas_longe), ("janelas_perto", janelas_perto)):
        salvar(nome, [img])


# ---------------------------------------------------------------- Galo
def pena(q, inicio, angulo, tamanho, largura, cor, olho="Y"):
    """Pena comprida, com um 'olho' colorido na ponta."""
    a = math.radians(angulo)
    ux, uy = math.cos(a), -math.sin(a)
    px, py = -uy, ux
    pontos = []
    for t, l in ((0, .35), (.35, .8), (.75, 1), (.95, .6), (1.05, 0), (.95, -.6),
                 (.75, -1), (.35, -.8), (0, -.35)):
        pontos.append((inicio[0] + ux * tamanho * t + px * largura * l,
                       inicio[1] + uy * tamanho * t + py * largura * l))
    pygame.draw.polygon(q, CORES[cor], pontos)
    pygame.draw.polygon(q, CONTORNO, pontos, 1)
    ponta = (inicio[0] + ux * tamanho * .76, inicio[1] + uy * tamanho * .76)
    pygame.draw.line(q, CORES[cor.lower()], inicio, ponta)
    pygame.draw.circle(q, CORES[olho], ponta, max(1, largura // 2))


def asa(direita, bate=0):
    """bate vai de -1 (asa fechada, para baixo) a 1 (aberta, para cima); 0 é a asa parada."""
    q = tela(160, 170)
    ombro = (58, 92)
    for i, cor in enumerate("BGYRPBG"):
        pena(q, ombro, 232 - i * (17 + 1.5 * bate) - 13 * bate, 50 + 7 * math.sin(i / 6 * math.pi) - 2 * abs(bate), 6, cor,
             "Y" if cor != "Y" else "R")
    for i, cor in enumerate("YRBGY"):
        pena(q, ombro, 226 - i * (20 + 1.5 * bate) - 9 * bate, 31, 5, cor, "W")
    for i, cor in enumerate("OPC"):
        pygame.draw.circle(q, CORES[cor], (52 + i * 4, 88 + i * 4), 5)
        pygame.draw.circle(q, CONTORNO, (52 + i * 4, 88 + i * 4), 5, 1)
    return pygame.transform.flip(q, True, False) if direita else q


def cabeca_do_galo(bico):
    """bico: 0 fechado, 1 entreaberto e 2 cantando."""
    cabeca = tela(160, 170)
    for x, y, r in ((66, 20, 7), (76, 13, 8), (88, 14, 7), (97, 21, 5)):    # crista
        pygame.draw.circle(cabeca, CORES["R"], (x, y), r)
        pygame.draw.circle(cabeca, CORES["r"], (x - 1, y + 2), r - 4)
    pygame.draw.rect(cabeca, CORES["R"], (66, 16, 30, 12))
    pygame.draw.ellipse(cabeca, CORES["O"], (62, 22, 36, 32))
    pygame.draw.ellipse(cabeca, CORES["Y"], (66, 24, 24, 16))
    if bico:                                # aberto, cantando
        pygame.draw.polygon(cabeca, CORES["r"], [(92, 36), (108, 37), (105, 43 + bico * 2), (92, 45)])
    pygame.draw.polygon(cabeca, CORES["y"], [(94, 40 + bico), (112 - bico * 2, 41 + bico * 4), (94, 46 + bico * 2)])
    pygame.draw.polygon(cabeca, CORES["Y"], [(94, 30 - bico), (116, 40 - bico * 5), (94, 45 - bico * 4)])
    pygame.draw.ellipse(cabeca, CORES["R"], (90, 45 + bico, 10, 17))            # barbela
    pygame.draw.circle(cabeca, CORES["W"], (86, 34), 5)
    for i in range(8):                  # gola de penas
        cor = "BGPYRCBG"[i]
        pygame.draw.polygon(cabeca, CORES[cor], [(60 + i * 5, 48), (66 + i * 5, 48),
                                                 (62 + i * 5, 60)])
    cabeca = contornar(cabeca)
    pygame.draw.circle(cabeca, CONTORNO, (87, 34), 2)
    cabeca.set_at((86, 33), CORES["W"])
    return cabeca


def galo():
    base = tela(160, 170)
    for lado in (-1, 1):
        x = 80 + lado * 13
        pygame.draw.rect(base, CORES["O"], (x - 3, 118, 7, 28))
        pygame.draw.rect(base, CORES["o"], (x + 2, 118, 2, 28))
        for y in range(122, 144, 5):
            pygame.draw.line(base, CORES["o"], (x - 3, y), (x + 3, y))
        pygame.draw.polygon(base, CORES["O"], [(x - 11, 149), (x - 3, 142), (x + 4, 142),
                                               (x + 11, 149)])
    pygame.draw.rect(base, CORES["b"], (38, 149, 84, 20))
    for i in range(14):                 # losangos em volta do pedestal
        x = 38 + i * 6
        pygame.draw.polygon(base, CORES["YRG"[i % 3]], [(x, 159), (x + 3, 153), (x + 6, 159),
                                                       (x + 3, 165)])
    pygame.draw.rect(base, CORES["R"], (34, 148, 92, 4))
    pygame.draw.rect(base, CORES["Y"], (34, 166, 92, 3))
    base = contornar(base)

    corpo = tela(160, 170)
    forma = tela(160, 170)
    pygame.draw.ellipse(forma, (255, 255, 255), (48, 66, 64, 62))
    pygame.draw.polygon(forma, (255, 255, 255), [(66, 46), (94, 46), (106, 84), (54, 84)])
    # escamas de tecido: fileiras de meias-luas, de baixo para cima
    escamas = tela(160, 170)
    for j, y in enumerate(range(126, 38, -7)):
        for i in range(11):
            x = 44 + i * 8 + (j % 2) * 4
            cor = "BRYGPOC"[(i + j * 2) % 7]
            pygame.draw.circle(escamas, CORES[cor], (x, y), 6)
            pygame.draw.circle(escamas, CONTORNO, (x, y), 6, 1)
    escamas.blit(forma, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    corpo.blit(escamas, (0, 0))
    pygame.draw.circle(corpo, CORES["Y"], (80, 98), 12)     # sol no peito
    pygame.draw.circle(corpo, CONTORNO, (80, 98), 12, 1)
    for i in range(8):
        a = i * math.pi / 4
        pygame.draw.line(corpo, CORES["R"], (80 + 5 * math.cos(a), 98 + 5 * math.sin(a)),
                         (80 + 10 * math.cos(a), 98 + 10 * math.sin(a)), 2)
    pygame.draw.circle(corpo, CORES["B"], (80, 98), 4)
    corpo = contornar(corpo)

    cabecas = [cabeca_do_galo(bico) for bico in (0, 1, 2)]
    salvar("galo_cabeca_canta", cabecas)
    cabeca = cabecas[0]

    acessorio = tela(160, 170)          # coroa de carnaval e colar
    pygame.draw.polygon(acessorio, CORES["Y"], [(64, 18), (60, 0), (71, 9), (80, 0), (89, 9),
                                                (100, 0), (96, 18)])
    pygame.draw.rect(acessorio, CORES["y"], (64, 15, 33, 4))
    for x, cor in ((69, "R"), (80, "B"), (91, "G")):
        pygame.draw.rect(acessorio, CORES[cor], (x - 1, 11, 3, 3))
    for i in range(9):
        a = math.pi * (0.12 + 0.76 * i / 8)
        pygame.draw.circle(acessorio, CORES["PCY"[i % 3]],
                           (round(80 + 24 * math.cos(a)), round(60 + 20 * math.sin(a))), 3)
    acessorio = contornar(acessorio)

    for nome, img in (("base", base), ("corpo", corpo), ("asa_esquerda", asa(False)),
                      ("asa_direita", asa(True)), ("cabeca", cabeca),
                      ("acessorio", acessorio)):
        salvar("galo_" + nome, [img])
    for lado, direita in (("esquerda", False), ("direita", True)):
        salvar(f"galo_asa_{lado}_bate", [asa(direita, bate) for bate in (-1, -.5, 0, .5, 1)])


if __name__ == "__main__":
    os.makedirs(PASTA, exist_ok=True)
    lixos()
    lixos_vivos()
    latinha()
    mancha()
    blocos()
    trio()
    predios()
    galo()
    print("Sprites prontos em assets/sprites/")
