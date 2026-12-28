"""Inimigo (o capanga do Rei do Lixo) e obstáculos (mancha, latinha e folião correndo)."""
import pygame

import sons
from config import PONTOS_PISAR_CAPANGA
from corpo import Corpo
from imagens import cortar


class Capanga(Corpo):
    """Passeia pela rua; quando vê o jogador por perto, corre atrás."""
    PASSEIO, CORRIDA, FUGA = 0.5, 1.45, 2.4
    VISAO = 120

    def __init__(self, x, chao):
        super().__init__(x, chao, 15, 14)
        self.pisado = 0         # tempo achatado, logo depois do pulo do jogador
        self.para_esquerda = True
        self.fuga = 0
        self.contador = 0
        self.viu = 0            # tempo mostrando o "!" de quem viu o jogador
        self.vivo = True

    def atualizar(self, mapa, jogador):
        self.contador += 1
        self.viu = max(0, self.viu - 1)
        distancia = jogador.meio - self.meio
        perto = abs(distancia) < self.VISAO and abs(jogador.pes - self.pes) < 56
        self.pisado = max(0, self.pisado - 1)
        if self.fuga:
            self.fuga -= 1
            velocidade = 0 if self.pisado else self.FUGA
            self.para_esquerda = distancia > 0
        elif perto:
            if self.viu == 0 and abs(self.vx) <= self.PASSEIO:
                self.viu = 30
            velocidade = self.CORRIDA
            if abs(distancia) > 6:
                self.para_esquerda = distancia < 0
        else:
            velocidade = self.PASSEIO

        sentido = -1 if self.para_esquerda else 1
        if self.no_chao and not self.chao_a_frente(mapa, sentido * 14):
            if velocidade == self.PASSEIO:
                self.para_esquerda = not self.para_esquerda
                sentido = -sentido
            else:
                velocidade = 0          # não se joga no buraco
        self.vx = sentido * velocidade
        self.mover(mapa)
        if self.bateu and not perto:
            self.para_esquerda = not self.para_esquerda

    def encostar(self, jogador):
        """Devolve os pontos ganhos, se o jogador pisou nele."""
        if self.fuga or not self.area.colliderect(jogador.area):
            return 0
        if jogador.vy > 0.5 and jogador.pes < self.y + 10:
            self.fuga = 150             # pisado, fica achatado e foge assustado
            self.pisado = 16
            jogador.quicar()
            sons.tocar("pisada")
            return PONTOS_PISAR_CAPANGA
        if jogador.levar_dano(self.meio):
            self.fuga = 90
        return 0

    def desenhar(self, tela, camera):
        if self.pisado:
            nome, ritmo = "capanga_pisado", 4
        elif self.fuga and self.vx:
            nome, ritmo = "capanga_fuga", 3
        elif abs(self.vx) > self.PASSEIO:
            nome, ritmo = "capanga_correr", 3
        else:
            nome, ritmo = ("capanga_correr", 6) if self.vx else ("capanga_parado", 8)
        normais, espelhados = cortar(nome, 32)      # desenhado virado para a esquerda
        quadros = normais if self.para_esquerda else espelhados
        # o corpo fica um pouco à esquerda do meio do quadro
        meio = 15 if self.para_esquerda else 17
        tempo = 15 - self.pisado if self.pisado else self.contador      # amassa e desamassa uma vez só
        tela.blit(quadros[max(0, tempo) // ritmo % len(quadros)],
                  (round(self.meio - camera) - meio, round(self.pes) - 31))
        if self.viu:
            aviso(tela, round(self.meio - camera), round(self.y) - 14 - (max(0, self.viu - 22) if self.viu < 27 else 30 - self.viu))


def aviso(tela, x, y):
    """Um '!' vermelho."""
    pygame.draw.rect(tela, (30, 22, 42), (x - 3, y - 1, 6, 13))
    pygame.draw.rect(tela, (255, 218, 64), (x - 2, y, 4, 6))
    pygame.draw.rect(tela, (255, 218, 64), (x - 2, y + 8, 4, 3))


class Mancha:
    """Não machuca, mas faz escorregar."""
    vivo = True

    def __init__(self, x, chao):
        self.contador = x
        self.area = pygame.Rect(0, 0, 44, 4)
        self.area.midbottom = (x, chao)

    def atualizar(self, mapa, jogador):
        pass

    def encostar(self, jogador):
        pisando = (jogador.no_chao and abs(jogador.pes - self.area.bottom) < 2
                   and self.area.left < jogador.meio < self.area.right)
        if pisando:
            if not jogador.escorregando:
                sons.tocar("escorregar")
            jogador.escorregando = True
        return 0

    def desenhar(self, tela, camera):
        self.contador += 1
        quadros, _ = cortar("mancha", 48)
        tela.blit(quadros[self.contador // 12 % len(quadros)], (self.area.x - 2 - camera, self.area.bottom - 4))


class Corredor(Corpo):
    """Base de quem vem da direita, em linha reta: latinha e folião."""
    velocidade = 2.0
    tira, largura_quadro, ritmo, pe_do_quadro = "", 0, 4, 0

    def __init__(self, x, chao, largura, altura):
        super().__init__(x, chao, largura, altura)
        self.vivo = True
        self.contador = 0

    def atualizar(self, mapa, jogador):
        self.contador += 1
        self.vx = -self.velocidade
        self.mover(mapa)
        if self.bateu or self.y > 300 or self.meio < jogador.meio - 400:
            self.vivo = False

    def encostar(self, jogador):
        if self.area.colliderect(jogador.area):
            jogador.levar_dano(self.meio)
        return 0

    def desenhar(self, tela, camera):
        quadros, _ = cortar(self.tira, self.largura_quadro)
        imagem = quadros[self.contador // self.ritmo % len(quadros)]
        tela.blit(imagem, (round(self.meio - camera) - self.largura_quadro // 2,
                           round(self.pes) - self.pe_do_quadro))


class Latinha(Corredor):
    velocidade = 2.1
    tira, largura_quadro, ritmo, pe_do_quadro = "latinha", 16, 3, 14

    def __init__(self, x, chao):
        super().__init__(x, chao, 10, 10)


class Foliao(Corredor):
    velocidade = 1.5
    tira, largura_quadro, ritmo, pe_do_quadro = "corredor", 32, 4, 38

    def __init__(self, x, chao):
        super().__init__(x, chao, 12, 27)

    def atualizar(self, mapa, jogador):
        # pula os buracos, para não cair no rio
        if self.no_chao and not self.chao_a_frente(mapa, -14):
            self.vy = -5.2
        super().atualizar(mapa, jogador)
