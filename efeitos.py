"""Enfeites rápidos: pontos que sobem, faíscas, poeira e confete."""
import math
import random

import pygame

from config import ALTURA, BRANCO, LARGURA
from fonte import escrever

CORES = [(226, 58, 66), (255, 218, 64), (74, 190, 90), (72, 138, 246), (244, 104, 176),
         (86, 220, 226)]


class Efeitos:
    def __init__(self):
        self.textos, self.faiscas, self.nuvens = [], [], []

    def texto(self, frase, onde, cor=BRANCO):
        self.textos.append([frase, onde[0], onde[1] - 12, 45, cor])

    def estouro(self, onde, cores=CORES, quantas=9, forca=1.8):
        for i in range(quantas):
            angulo = 2 * math.pi * i / quantas + random.random()
            self.faiscas.append([onde[0], onde[1], forca * math.cos(angulo) * random.uniform(.6, 1.2),
                                 forca * math.sin(angulo) - 0.6, random.randint(14, 26),
                                 random.choice(cores)])

    def poeira(self, x, y, quantas=4, forca=0.9):
        """Nuvenzinhas rentes ao chão: passo, pouso e tombo."""
        for i in range(quantas):
            lado = 1 if i % 2 else -1
            self.nuvens.append([x + lado * random.uniform(0, 4), y - random.uniform(0, 3),
                                lado * forca * random.uniform(.3, 1), -random.uniform(.1, .35) * forca,
                                random.randint(12, 20)])

    def passos(self, jogador):
        """Poeira de quem corre e de quem acabou de pousar."""
        if jogador.no_chao and jogador.pousando == 8:
            self.poeira(jogador.meio, jogador.pes, 6, 1.2)
        elif jogador.animacao == "andar" and jogador.no_chao and abs(jogador.vx) > 1 and jogador.contador % 16 == 8:
            self.poeira(jogador.meio, jogador.pes, 2, .5)

    def atualizar(self):
        for n in self.nuvens:
            n[0] += n[2]
            n[1] += n[3]
            n[2] *= .92
            n[4] -= 1
        self.nuvens = [n for n in self.nuvens if n[4] > 0]
        for texto in self.textos:
            texto[2] -= 0.5
            texto[3] -= 1
        for f in self.faiscas:
            f[0] += f[2]
            f[1] += f[3]
            f[3] += 0.09
            f[4] -= 1
        self.textos = [t for t in self.textos if t[3] > 0]
        self.faiscas = [f for f in self.faiscas if f[4] > 0]

    def desenhar(self, tela, camera=0):
        for x, y, _, _, vida in self.nuvens:
            raio = 3 if vida > 12 else 2 if vida > 6 else 1
            cor = (226, 214, 210) if vida > 8 else (170, 158, 172)
            pygame.draw.circle(tela, cor, (int(x - camera), int(y) - raio), raio)
        for x, y, _, _, vida, cor in self.faiscas:
            px, py = int(x - camera), int(y)
            if vida > 16:                   # começa como estrela, vira papel que gira e some
                tela.fill(cor, (px - 1, py, 3, 1))
                tela.fill(cor, (px, py - 1, 1, 3))
            elif vida > 6:
                tela.fill(cor, (px, py, 3, 1) if vida // 3 % 2 else (px, py, 1, 3))
            else:
                tela.fill(cor, (px, py, 1, 1))
        for frase, x, y, _, cor in self.textos:
            escrever(tela, frase, (int(x - camera), int(y)), 1, cor)

    @staticmethod
    def confete(tela, tempo, quantos=36):
        """Papel picado caindo pela tela toda."""
        for i in range(quantos):
            x = (i * 97 + 14 * math.sin(tempo / 25 + i)) % LARGURA
            y = (i * 53 + tempo * (0.6 + i % 4 * 0.2)) % ALTURA
            largo, alto = ((3, 2), (3, 1), (2, 3), (1, 3))[(tempo // 6 + i) % 4]     # vira no ar
            tela.fill(CORES[i % 6], (int(x), int(y), largo, alto))
