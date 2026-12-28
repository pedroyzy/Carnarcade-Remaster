"""Física usada por tudo o que anda e cai: gravidade e colisão com o mapa."""
import math

import pygame

from config import BLOCO, GRAVIDADE


class Corpo:
    def __init__(self, x, chao, largura, altura):
        """x é o meio do corpo e chao é a altura dos pés."""
        self.largura, self.altura = largura, altura
        self.x = x - largura / 2        # canto esquerdo, com casas decimais
        self.y = chao - altura
        self.vx = self.vy = 0
        self.no_chao = False
        self.bateu = False              # encostou em uma parede neste quadro

    @property
    def area(self):
        return pygame.Rect(round(self.x), round(self.y), self.largura, self.altura)

    @property
    def meio(self):
        return self.x + self.largura / 2

    @property
    def pes(self):
        return self.y + self.altura

    def mover(self, mapa):
        """Primeiro anda para o lado, depois para cima ou para baixo."""
        self.bateu = False
        self.x += self.vx
        for bloco in mapa.blocos_perto(self.area):
            if bloco.solido and self.area.colliderect(bloco.area):
                if self.vx > 0:
                    self.x = bloco.area.left - self.largura
                elif self.vx < 0:
                    self.x = bloco.area.right
                self.vx = 0
                self.bateu = True

        self.vy = min(self.vy + GRAVIDADE, 7)
        pes_antes = self.pes
        self.y += self.vy
        self.no_chao = False
        area = self.area
        if self.vy > 0:         # arredonda os pés para baixo, senão o corpo treme no chão
            area.y, area.height = math.floor(self.y), math.ceil(self.pes) - math.floor(self.y)
        for bloco in mapa.blocos_perto(area):
            if not area.colliderect(bloco.area):
                continue
            # a tábua só segura quem vem de cima; por baixo dá para atravessar
            if self.vy > 0 and (bloco.solido or pes_antes <= bloco.area.top + 1):
                self.y = bloco.area.top - self.altura
                self.vy = 0
                self.no_chao = True
            elif self.vy < 0 and bloco.solido:
                self.y = bloco.area.bottom
                self.vy = 0

    def chao_a_frente(self, mapa, distancia):
        """True se há onde pisar 'distancia' pontos adiante (negativo: para trás)."""
        x = self.meio + distancia
        return mapa.tem_apoio(x, self.pes, BLOCO // 2)
