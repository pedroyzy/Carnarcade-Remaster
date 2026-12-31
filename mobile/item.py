"""O que se recolhe: os quatro tipos de lixo e a peça do Galo."""
import math

import pygame

import galo
from config import AMARELO, BRANCO
from fonte import escrever
from imagens import cortar

# letra usada nos mapas de fases.py
TIPOS = {"g": "garrafa", "l": "lata", "c": "copo", "f": "confete"}


class Lixo:
    def __init__(self, tipo, x, pes):
        self.tipo = tipo
        self.area = pygame.Rect(0, 0, 18, 18)
        self.area.midbottom = (x, pes)
        self.ignorado = False       # ficou para trás e já sujou a cidade
        self.contador = x

    def ficou_para_tras(self, camera):
        return not self.ignorado and self.area.right < camera

    def desenhar(self, tela, camera):
        self.contador += 1
        quadros, _ = cortar(self.tipo + "_vivo", 18)
        x, y = self.area.x - camera, self.area.y
        tela.blit(quadros[self.contador // 7 % len(quadros)], (x, y))
        # um brilho de vez em quando, para chamar atenção
        fase = self.contador // 3 % 40
        if fase < 5:
            tamanho = 2 - abs(2 - fase)
            cx, cy = x + 13, y + 4
            pygame.draw.line(tela, BRANCO, (cx - tamanho, cy), (cx + tamanho, cy))
            pygame.draw.line(tela, BRANCO, (cx, cy - tamanho), (cx, cy + tamanho))


class PecaDoGalo:
    """Espera o jogador no fim da fase, flutuando em um facho de luz."""

    def __init__(self, peca, x, pes):
        self.imagem = galo.miniatura(peca, 44)
        self.x, self.pes = x, pes
        self.area = pygame.Rect(x - 16, pes - 90, 32, 90)
        self.contador = 0

    def desenhar(self, tela, camera):
        self.contador += 1
        x = self.x - camera
        luz = pygame.Surface((60, self.pes), pygame.SRCALPHA)
        for i, forca in ((0, 34), (10, 46), (20, 60)):
            pygame.draw.polygon(luz, (255, 240, 170, forca),
                                [(20 + i // 3, 0), (40 - i // 3, 0), (60 - i, self.pes), (i, self.pes)])
        tela.blit(luz, (x - 30, 0))
        y = self.pes - 44 + round(4 * math.sin(self.contador / 20))
        tela.blit(self.imagem, self.imagem.get_rect(center=(x, y)))


class Moeda:
    def __init__(self, x, pes):
        self.area = pygame.Rect(0, 0, 14, 14)
        self.area.midbottom = (x, pes)
        self.contador = x // 4

    def desenhar(self, tela, camera):
        self.contador += 1
        quadros, _ = cortar("moeda", 14)
        tela.blit(quadros[self.contador // 5 % len(quadros)], (self.area.x - camera, self.area.y))


class Barraca:
    """A barraca de armas, no fim da última fase: a porta da luta final."""

    def __init__(self, x, pes):
        self.x, self.pes = x, pes
        self.area = pygame.Rect(x - 14, pes - 90, 40, 90)
        self.contador = 0

    def desenhar(self, tela, camera):
        self.contador += 1
        quadros, _ = cortar("barraca", 62)
        tela.blit(quadros[self.contador // 8 % len(quadros)], (self.x - 31 - camera, self.pes - 57))
        if self.contador // 20 % 2:
            escrever(tela, "Armas!", (self.x - camera, self.pes - 68), 1, AMARELO)
