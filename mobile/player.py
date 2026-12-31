"""O protagonista: controles, pulo, dano e animação."""
import pygame

import sons
from config import FORCA_PULO, VELOCIDADE, VELOCIDADE_LENTA, VIDAS
from corpo import Corpo
from imagens import cortar

LADO = 64                   # tamanho de cada quadro da tira
MEIO, PES = 28, 56          # onde ficam o meio do corpo e os pés no quadro
# quantas voltas do jogo cada quadro da animação dura
ANIMACOES = {"parado": 7, "andar": 4, "pular": 1, "pousar": 4, "danca": 4, "dano": 5, "triste": 9,
             "bater": 3, "jogar": 4}

ESQUERDA = (pygame.K_LEFT, pygame.K_a)
DIREITA = (pygame.K_RIGHT, pygame.K_d)
PULO = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)
BATER = (pygame.K_x, pygame.K_k, pygame.K_LCTRL, pygame.K_RCTRL)
ARREMESSAR = (pygame.K_c, pygame.K_l)


def desenhar_personagem(tela, quem, animacao, contador, x, pes, para_esquerda=False, escala=1):
    """Desenha um quadro da animação. Os menus também usam."""
    normais, espelhados = cortar(animacao, LADO, "personagens/" + quem)
    quadros = espelhados if para_esquerda else normais
    imagem = quadros[contador // ANIMACOES[animacao] % len(quadros)]
    meio = LADO - MEIO if para_esquerda else MEIO
    if escala > 1:
        imagem = pygame.transform.scale(imagem, (LADO * escala, LADO * escala))
    tela.blit(imagem, (round(x) - meio * escala, round(pes) - PES * escala))


class Jogador(Corpo):
    def __init__(self, x, chao):
        super().__init__(x, chao, 12, 28)
        self.vidas = VIDAS
        self.para_esquerda = False
        self.escorregando = False   # quem liga é a mancha
        self.protegido = 0          # tempo sem poder levar outro dano
        self.tonto = 0              # tempo sem controle depois do dano
        self.pediu_pulo = 0         # apertou pulo um pouquinho antes de pisar
        self.fora_do_chao = 0       # tempo desde que saiu do chão
        self.segurando_pulo = False
        self.animacao = "parado"
        self.contador = 0
        self.pousando = 0           # tempo com os joelhos dobrados, depois de cair
        self.lugar_seguro = (x, chao)
        self.pediu_golpe = self.pediu_arremesso = 0
        self.acao, self.tempo_da_acao, self.fim_da_acao = "", 0, 0      # "bater" ou "jogar"

    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key in PULO:
            self.pediu_pulo = 7
        elif evento.type == pygame.KEYDOWN and evento.key in BATER:
            self.pediu_golpe = 7
        elif evento.type == pygame.KEYDOWN and evento.key in ARREMESSAR:
            self.pediu_arremesso = 7

    def agir(self, acao, duracao):
        """Começa a bater ou a arremessar a sombrinha."""
        self.acao, self.tempo_da_acao, self.fim_da_acao = acao, 0, duracao
        self.pediu_golpe = self.pediu_arremesso = 0

    def atualizar(self, mapa, lento, teclas=None):
        teclas = teclas or pygame.key.get_pressed()
        direcao = any(teclas[t] for t in DIREITA) - any(teclas[t] for t in ESQUERDA)
        self.segurando_pulo = any(teclas[t] for t in PULO)
        self.protegido = max(0, self.protegido - 1)
        self.tonto = max(0, self.tonto - 1)
        self.pediu_golpe = max(0, self.pediu_golpe - 1)
        self.pediu_arremesso = max(0, self.pediu_arremesso - 1)
        self.tempo_da_acao += 1
        if self.tonto or self.tempo_da_acao >= self.fim_da_acao:
            self.acao = ""
        if self.tonto:
            direcao = 0

        self.acelerar(direcao, VELOCIDADE_LENTA if lento else VELOCIDADE)
        self.pular()
        caindo_antes = not self.no_chao
        self.mover(mapa)
        if self.no_chao:
            self.fora_do_chao = 0
            self.pousando = max(0, self.pousando - 1)
            if caindo_antes and self.contador > 6:
                sons.tocar("passo")
                self.pousando = 8
            if (not self.tonto and self.chao_a_frente(mapa, 20)
                    and self.chao_a_frente(mapa, -20)):
                self.lugar_seguro = (self.meio, self.pes)
        else:
            self.fora_do_chao += 1
            self.pousando = 0
        self.animar(direcao)

    def acelerar(self, direcao, maxima):
        if self.escorregando and self.no_chao:
            forca, freio = 0.05, 0.0        # quase sem controle em cima da mancha
            maxima += 0.7
        else:
            forca, freio = 0.25, 0.3
        if direcao:
            self.vx += direcao * forca
            if not self.acao:               # não vira no meio do golpe
                self.para_esquerda = direcao < 0
        elif not self.tonto:
            self.vx = max(0, abs(self.vx) - freio) * (1 if self.vx > 0 else -1)
        if not self.tonto:
            self.vx = max(-maxima, min(maxima, self.vx))

    def pular(self):
        """Aceita o pulo um pouco antes de pisar e um pouco depois de sair da beira."""
        if self.pediu_pulo and self.fora_do_chao < 6 and not self.tonto:
            self.vy = -FORCA_PULO
            self.pediu_pulo = 0
            self.fora_do_chao = 99
            sons.tocar("pulo")
        elif self.vy < -2.4 and not self.segurando_pulo and not self.tonto:
            self.vy = -2.4                  # soltou cedo: pulo baixo
        self.pediu_pulo = max(0, self.pediu_pulo - 1)

    def quicar(self):
        """Pulinho depois de pisar em um capanga."""
        self.vy = -4.6
        self.fora_do_chao = 99
        self.segurando_pulo = True

    def levar_dano(self, de_onde):
        """Perde uma vida e é empurrado. Devolve False se estava protegido."""
        if self.protegido:
            return False
        self.vidas -= 1
        self.protegido = 100
        self.tonto = 22
        self.vx = 2.0 if self.meio > de_onde else -2.0
        self.vy = -2.8
        sons.tocar("dano")
        return True

    def voltar_ao_seguro(self):
        """Caiu no buraco: volta para o último lugar firme em que pisou."""
        x, pes = self.lugar_seguro
        self.x, self.y = x - self.largura / 2, pes - self.altura
        self.vx = self.vy = 0
        self.tonto = 30
        self.protegido = 110

    def animar(self, direcao):
        if self.tonto:
            nova = "dano"
        elif self.acao:
            nova = self.acao
        elif self.fora_do_chao > 4:
            nova = "pular"
        elif direcao or abs(self.vx) > 0.6:
            nova = "andar"
        elif self.pousando:
            nova = "pousar"
        else:
            nova = "parado"
        self.contador = self.contador + 1 if nova == self.animacao else 0
        self.animacao = nova

    def desenhar(self, tela, camera):
        if self.protegido and not self.tonto and self.protegido // 4 % 2:
            return                          # pisca enquanto está protegido
        contador = self.tempo_da_acao if self.acao else self.contador
        if self.animacao == "pular":
            contador = sum(self.vy > v for v in (-4.2, -1.4, 1, 3))      # do impulso até a queda
        desenhar_personagem(tela, sons.opcoes["personagem"], self.animacao, contador,
                            self.meio - camera, self.pes, self.para_esquerda)
