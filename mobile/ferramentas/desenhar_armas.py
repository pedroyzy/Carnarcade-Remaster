"""Desenha as moedas, as armas da luta final e o que cada uma atira.

Uso:  python ferramentas/desenhar_armas.py
"""
import math

import pygame

from desenhar_sprites import CONTORNO, CORES, LIXOS, carimbar, contornar, girar, salvar, tela


def moeda():
    """Uma volta inteira, com a espessura aparecendo de lado e um brilho que passa."""
    quadros = []
    for i in range(8):
        volta = math.cos(2 * math.pi * i / 8)
        largura = max(2, round(10 * abs(volta)))
        q = tela(14, 14)
        area = pygame.Rect(0, 0, largura, 10)
        area.center = (7, 7)
        borda = 0 if i in (0, 4) else 1 if i < 4 else -1
        pygame.draw.ellipse(q, CORES["o"], area.move(borda, 0))
        pygame.draw.ellipse(q, CORES["y"], area)
        if largura > 4:
            pygame.draw.ellipse(q, CORES["Y"], area.inflate(-2, -2))
            pygame.draw.rect(q, CORES["y"], (7 - largura // 8, 5, max(1, largura // 4), 5))
            brilho = area.left + 1 + i % 4 * 2
            q.set_at((min(area.right - 2, brilho), 4), CORES["W"])
            q.set_at((min(area.right - 2, brilho), 5), CORES["W"])
        else:
            pygame.draw.rect(q, CORES["W"], (7, 4, 1, 4))
        quadros.append(contornar(q))
    salvar("moeda", quadros)


def espiral(q, cx, cy, raio, cor, voltas=2.2, grossura=2):
    pontos = [(cx + raio * t * math.cos(t * voltas * 6.28), cy + raio * t * math.sin(t * voltas * 6.28))
              for t in [i / 30 for i in range(31)]]
    pygame.draw.lines(q, CORES[cor], False, pontos, grossura)


def icones():
    """As armas na loja: seis quadros cada, que se mexem quando a arma está marcada."""
    reciclavel, serpentina, confete, trombone = [], [], [], []
    for i in range(6):
        f = 2 * math.pi * i / 6
        s = math.sin(f)
        q = tela(40, 32)                    # lixo reciclável, fazendo malabarismo
        for n, (nome, x, y) in enumerate((("lata", 6, 14), ("garrafa", 17, 11), ("copo", 26, 14))):
            carimbar(q, LIXOS[nome], x, y - round(5 * max(0, math.sin(f + n * 2.1))))
        reciclavel.append(contornar(q))

        q = tela(40, 32)                    # serpentina: rolo que gira com a fita ondulando
        pygame.draw.circle(q, CORES["P"], (13, 15), 10)
        rolo = tela(40, 32)
        pontos = [(13 + 9 * t * math.cos(t * 13.8 - f), 15 + 9 * t * math.sin(t * 13.8 - f))
                  for t in [k / 30 for k in range(31)]]
        pygame.draw.lines(rolo, CORES["Y"], False, pontos, 2)
        q.blit(rolo, (0, 0))
        for x0, y0, alto, cor, muda in ((22, 12, 5, "P", 0), (20, 21, 4, "C", 1)):
            fita = [(x0 + k, y0 + alto * math.sin(k / 2.2 + muda - f)) for k in range(17)]
            pygame.draw.lines(q, CORES[cor], False, fita, 3)
        serpentina.append(contornar(q))

        q = tela(40, 32)                    # lança-confete: dá o coice e espalha papel
        coice = (3, 1, 0, 0, 0, 1)[i]
        for n, cor in enumerate("RYRYRY"):
            x = 5 + n * 4 - coice
            pygame.draw.polygon(q, CORES[cor], [(x, 21 - n), (x + 4, 20 - n), (x + 4, 27), (x, 27)])
        pygame.draw.rect(q, CORES["B"], (28 - coice, 14, 3, 14))
        for n, (x, y) in enumerate(((36, 6), (38, 13), (35, 17), (38, 21), (34, 26), (31, 4), (37, 10))):
            t = ((i + n * .7) % 6) / 5
            pygame.draw.rect(q, CORES["PCYGR"[n % 5]], (29 + (x - 29) * t, 19 + (y - 19) * t + 3 * t * t, 2, 1 + (n + i) % 2))
        confete.append(contornar(q))

        q = tela(40, 32)                    # trombone de frevo: a vara vai e volta
        vara = round(3 * s)
        pygame.draw.rect(q, CORES["Y"], (4, 10, 24, 2))
        pygame.draw.rect(q, CORES["y"], (4, 18, 24, 2))
        pygame.draw.arc(q, CORES["Y"], (0, 10, 10, 10), math.pi / 2, 3 * math.pi / 2, 2)
        pygame.draw.polygon(q, CORES["Y"], [(26, 10), (38, 3), (38, 19), (26, 12)])
        pygame.draw.polygon(q, CORES["O"], [(34, 7), (37, 5), (37, 17), (34, 15)])
        q.fill(CORES["W"], (29 + i % 3 * 2, 8 - i % 3, 2, 1))
        pygame.draw.rect(q, CORES["y"], (12 + vara, 20, 2, 8))
        pygame.draw.rect(q, CORES["y"], (20 + vara, 20, 2, 8))
        pygame.draw.rect(q, CORES["Y"], (12 + vara, 27, 14, 2))
        nota = 24 - i * 1.5                 # uma nota sobe da campana
        pygame.draw.rect(q, CORES["P"], (32 + i % 2, nota, 3, 2))
        pygame.draw.rect(q, CORES["P"], (34 + i % 2, nota - 4, 1, 5))
        trombone.append(contornar(q))
    for nome, quadros in (("reciclavel", reciclavel), ("serpentina", serpentina), ("confete", confete),
                          ("trombone", trombone)):
        salvar("arma_" + nome, quadros)


def tiros():
    q = tela(18, 18)
    espiral(q, 9, 9, 7, "P", 1.8)
    espiral(q, 9, 9, 7, "Y", 1.8, 1)
    salvar("tiro_serpentina", [contornar(girar(q, -45 * i)) for i in range(8)])

    quadros = []
    for i in range(6):                      # papéis que viram no ar: ora largos, ora finos
        q = tela(10, 10)
        for j, (x, y) in enumerate(((2, 2), (6, 3), (3, 6), (7, 7))):
            largo = (2, 2, 1)[(i + j) % 3]
            pygame.draw.rect(q, CORES["PCYGR"[j]], (1 + (x + i) % 7, y + (i + j) % 2, largo, 3 - largo))
        quadros.append(contornar(q))
    salvar("tiro_confete", quadros)

    quadros = []
    for i in range(4):                      # onda de som que pulsa, com uma nota no meio
        q = tela(26, 40)
        for j, cor in enumerate("YOR"):
            r = 18 - j * 5 - (0, 1, 2, 1)[(i + j) % 4]
            pygame.draw.arc(q, CORES[cor], (20 - r - 8 + j, 20 - r, r + 6, 2 * r), -math.pi / 2, math.pi / 2, 3)
        y = 20 + (0, -1, 0, 1)[i]
        pygame.draw.rect(q, CORES["P"], (3, y + 2, 4, 3))
        pygame.draw.rect(q, CORES["P"], (6, y - 5, 1, 8))
        pygame.draw.rect(q, CORES["P"], (6, y - 5, 3, 2))
        quadros.append(contornar(q))
    salvar("tiro_trombone", quadros)

    q = tela(24, 24)                        # saco de lixo do chefão, girando no ar
    pygame.draw.circle(q, CORES["D"], (12, 14), 7)
    pygame.draw.circle(q, CORES["d"], (14, 16), 5)
    pygame.draw.circle(q, CORES["D"], (12, 13), 5)
    pygame.draw.ellipse(q, CORES["E"], (7, 9, 3, 5))
    pygame.draw.line(q, CORES["d"], (12, 9), (10, 12))
    pygame.draw.polygon(q, CORES["R"], [(10, 7), (14, 7), (17, 3), (12, 5), (7, 3)])
    salvar("saco", [contornar(girar(q, 45 * i)) for i in range(8)])

    quadros = []
    for i in range(6):                      # onda do pulo: levanta poeira e lixo
        f = 2 * math.pi * i / 6
        alto = 12 + 2 * math.sin(f)
        q = tela(20, 18)
        pygame.draw.polygon(q, CORES["w"], [(1, 17), (5, 17 - alto * .5), (9, 17 - alto), (14, 16 - alto),
                                            (17, 18 - alto * .8), (13, 17 - alto * .6), (15, 12), (18, 17)])
        pygame.draw.polygon(q, CORES["O"], [(5, 17), (9, 17 - alto * .6), (12, 17 - alto * .45), (15, 17)])
        pygame.draw.polygon(q, CORES["Y"], [(8, 17), (10, 17 - alto * .3), (13, 17)])
        for n in range(3):
            t = (i / 6 + n / 3) % 1
            q.fill(CORES["qGR"[n]], (round(2 + 6 * n * (1 - t * .4)), round(15 - 13 * math.sin(t * math.pi)), 2, 2))
        quadros.append(contornar(q))
    salvar("onda", quadros)


def barraca():
    """A barraca de armas, na entrada da luta: toldo no vento, máscaras que dançam e luzes."""
    quadros = []
    for n in range(6):
        f = 2 * math.pi * n / 6
        q = tela(62, 58)
        for i in range(7):
            cor = CORES["RY"[i % 2]]
            solto = round(math.sin(f - i * .9))
            pygame.draw.rect(q, cor, (3 + i * 8, 6, 8, 11 + solto))
            pygame.draw.circle(q, cor, (7 + i * 8, 17 + solto), 3)
            pygame.draw.rect(q, CORES["W" if (i + n) % 3 == 0 else "O"], (6 + i * 8, 4, 2, 2))
        for x in (5, 53):
            pygame.draw.rect(q, CORES["M"], (x, 20, 3, 37))
        pygame.draw.rect(q, CORES["V"], (4, 38, 54, 19))
        pygame.draw.rect(q, CORES["v"], (4, 54, 54, 3))
        pygame.draw.rect(q, CORES["Y"], (4, 38, 54, 3))
        for i, cor in enumerate("PCGB"):
            y = 30 + round(1.4 * math.sin(f + i * 1.6))
            pygame.draw.circle(q, CORES[cor], (13 + i * 12, y), 4)
            pygame.draw.rect(q, CONTORNO, (11 + i * 12, y - 1, 1, 1))
            pygame.draw.rect(q, CONTORNO, (14 + i * 12, y - 1, 1, 1))
            pygame.draw.rect(q, CONTORNO, (12 + i * 12, y + 1, 2, 1))
        pygame.draw.polygon(q, CORES["Y"], [(31, 43), (37, 49), (31, 55), (25, 49)])
        pygame.draw.line(q, CORES["W"], (28 + n, 47), (30 + n // 2, 45))
        quadros.append(contornar(q))
    salvar("barraca", quadros)


if __name__ == "__main__":
    moeda()
    icones()
    tiros()
    barraca()
    print("Armas prontas em assets/sprites/")
