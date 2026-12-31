"""A sombrinha de frevo: bate de perto e também pode ser arremessada.

Bater não gasta nada. Para arremessar, são cinco por fase, com um descanso entre uma e outra.
"""
import pygame

import sons
from config import DESCANSO_SOMBRINHA, SOMBRINHAS
from imagens import cortar

DURACAO_GOLPE, DURACAO_ARREMESSO = 18, 16       # quanto dura cada animação do personagem
COMECO_DO_GOLPE, FIM_DO_GOLPE = 4, 14           # quando a sombrinha acerta
SOLTAR = 4                                      # quando ela sai da mão, no quadro 1 do arremesso
QUADRO = 32


class Golpe:
    """A área na frente do personagem enquanto a sombrinha passa."""
    some_ao_acertar = False         # o mesmo golpe pode acertar mais de um

    def __init__(self, jogador):
        x = jogador.meio - (38 if jogador.para_esquerda else -2)
        self.area = pygame.Rect(round(x), round(jogador.y) - 6, 36, jogador.altura + 4)


class Voando:
    """A sombrinha arremessada: vai girando em linha reta e some no primeiro que acertar."""
    VELOCIDADE, DURACAO = 4.6, 50
    some_ao_acertar = True

    def __init__(self, x, y, sentido):
        self.x, self.y, self.vx = x, y, sentido * self.VELOCIDADE
        self.contador = 0
        self.vivo = True

    @property
    def area(self):
        return pygame.Rect(round(self.x) - 9, round(self.y) - 9, 18, 18)

    def atualizar(self, mapa):
        self.contador += 1
        self.x += self.vx
        if self.contador > self.DURACAO:        # perde a força e cai
            self.y += (self.contador - self.DURACAO) * 0.3
        if any(b.solido and self.area.colliderect(b.area) for b in mapa.blocos_perto(self.area)):
            self.vivo = False

    def desenhar(self, tela, camera=0):
        normais, espelhados = cortar("sombrinha", QUADRO)
        quadros = normais if self.vx > 0 else espelhados
        tela.blit(quadros[self.contador // 3 % len(quadros)],
                  (round(self.x - camera) - QUADRO // 2, round(self.y) - QUADRO // 2))


class Sombrinha:
    """O que o personagem faz com a sombrinha. As fases e a luta final usam a mesma."""

    def __init__(self):
        self.restantes = SOMBRINHAS
        self.descanso = 0
        self.voando = []

    def atualizar(self, jogador, mapa, pode_bater=True):
        self.descanso = max(0, self.descanso - 1)
        livre = not jogador.acao and not jogador.tonto
        if livre and jogador.pediu_arremesso and self.restantes and not self.descanso:
            jogador.agir("jogar", DURACAO_ARREMESSO)
            self.restantes -= 1
            self.descanso = DESCANSO_SOMBRINHA
        elif livre and jogador.pediu_golpe and pode_bater:
            jogador.agir("bater", DURACAO_GOLPE)
            sons.tocar("tiro")
        if jogador.acao == "jogar" and jogador.tempo_da_acao == SOLTAR:
            sentido = -1 if jogador.para_esquerda else 1
            self.voando.append(Voando(jogador.meio + 12 * sentido, jogador.y + 10, sentido))
            sons.tocar("tiro")
        for sombrinha in self.voando:
            sombrinha.atualizar(mapa)
        self.voando = [s for s in self.voando if s.vivo and s.y < 300]

    def ataques(self, jogador):
        """Tudo o que pode acertar alguém neste quadro."""
        batendo = jogador.acao == "bater" and COMECO_DO_GOLPE <= jogador.tempo_da_acao <= FIM_DO_GOLPE
        return ([Golpe(jogador)] if batendo else []) + self.voando
