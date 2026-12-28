"""As armas da luta final e o que cada uma atira.

A primeira é de graça, para ninguém ficar sem lutar. As outras custam moedas.
"""
import math

import pygame

from config import AMARELO, CHAO, GRAVIDADE, LARGURA, ROSA
from imagens import abrir, cortar

# espera: quadros entre um tiro e outro
ARMAS = {
    "reciclavel": {"nome": "Lixo reciclável", "preco": 0, "dano": 1, "espera": 24,
                   "frase": "De graça. Voa em arco."},
    "serpentina": {"nome": "Serpentina", "preco": 15, "dano": 2, "espera": 32,
                   "frase": "Rápida e vai longe."},
    "confete": {"nome": "Lança-confete", "preco": 30, "dano": 1, "espera": 27,
                "frase": "Três tiros. Só de perto."},
    "trombone": {"nome": "Trombone de frevo", "preco": 50, "dano": 6, "espera": 40,
                 "frase": "Onda de som gigante."},
}


class Tiro:
    # arma: (largura do quadro, velocidade, tamanho da área que acerta, duração)
    FORMAS = {"serpentina": (18, 5.0, (14, 14), 110), "confete": (10, 5.2, (9, 9), 30),
              "trombone": (26, 3.6, (20, 36), 130), "reciclavel": (18, 4.0, (12, 12), 120)}

    def __init__(self, arma, x, y, sentido, subida=0.0):
        self.arma = arma
        self.quadro, velocidade, tamanho, self.duracao = self.FORMAS[arma]
        self.dano = ARMAS[arma]["dano"]
        self.x, self.y = x, y
        self.vx, self.vy = sentido * velocidade, subida
        self.area = pygame.Rect((0, 0), tamanho)
        self.area.center = (x, y)
        self.vivo = True
        self.contador = 0
        self.tipo_lixo = ("lata", "garrafa", "copo")[int(x) % 3]

    def atualizar(self):
        self.contador += 1
        self.x += self.vx
        self.y += self.vy
        if self.arma == "reciclavel":
            self.vy += GRAVIDADE / 2
        elif self.arma == "serpentina":
            self.y += 1.6 * math.sin(self.contador / 3)
        self.area.center = (round(self.x), round(self.y))
        if (self.contador > self.duracao or self.y > CHAO
                or not -20 < self.x < LARGURA + 20):
            self.vivo = False

    def desenhar(self, tela):
        if self.arma == "reciclavel":
            imagem = pygame.transform.rotate(abrir(self.tipo_lixo), 90 * (self.contador // 4 % 4))
        else:
            normais, espelhados = cortar("tiro_" + self.arma, self.quadro)
            quadros = normais if self.vx > 0 else espelhados
            imagem = quadros[self.contador // 3 % len(quadros)]
            if self.arma == "serpentina":
                self.desenhar_fita(tela)
        tela.blit(imagem, imagem.get_rect(center=self.area.center))

    def desenhar_fita(self, tela):
        """A fita que se desenrola atrás do rolo."""
        sentido = 1 if self.vx > 0 else -1
        comprida = min(14, self.contador)
        for cor, desvio in ((ROSA, 0), (AMARELO, 2)):
            for i in range(2, comprida):
                y = self.y + (1 + i * .28) * math.sin(self.contador / 3 - i * .7 + desvio)
                tela.fill(cor, (round(self.x - sentido * i * 3), round(y), 3, 2))


def atirar(arma, x, y, sentido):
    if arma == "confete":
        return [Tiro(arma, x, y, sentido, subida) for subida in (-1.3, 0, 1.0)]
    if arma == "reciclavel":
        return [Tiro(arma, x, y, sentido, -2.6)]
    return [Tiro(arma, x, y, sentido)]
