"""Painel do jogo (vidas, poluição, moedas, pontos) e botões dos menus."""
import pygame

import sons
from config import (AMARELO, AZUL, BRANCO, CINZA, DESCANSO_SOMBRINHA, ESCURO, LARGURA, ROXO, SOMBRINHAS,
                    VERDE, VERMELHO)
from fonte import escrever
from imagens import abrir, cortar

CORACAO = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]


def desenhar_coracao(tela, x, y, cheio=True):
    cor = VERMELHO if cheio else (70, 60, 90)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)):
        for j, linha in enumerate(CORACAO):
            for i, letra in enumerate(linha):
                if letra == "X":
                    tela.set_at((x + i + dx, y + j + dy), cor if (dx, dy) == (0, 0) else ESCURO)
    if cheio:
        tela.fill((255, 170, 180), (x + 1, y + 1, 1, 1))


def painel_vidas(tela, vidas, total):
    for i in range(total):
        desenhar_coracao(tela, 9 + i * 11, 8, i < vidas)


DESENHO_SOMBRINHA = ["...Y...", ".RYBGR.", "RRYBGGR", "R.Y.G.R", "...M...", "...M...", "..MM..."]
CORES_SOMBRINHA = {"R": VERMELHO, "Y": AMARELO, "B": (72, 138, 246), "G": VERDE, "M": (190, 130, 90)}


def painel_sombrinhas(tela, sombrinha, y):
    """Uma por arremesso que falta. A faixa embaixo enche durante o descanso."""
    for n in range(SOMBRINHAS):
        x, tem = 9 + n * 11, n < sombrinha.restantes
        for cor_do_contorno in (True, False):
            for j, linha in enumerate(DESENHO_SOMBRINHA):
                for i, letra in enumerate(linha):
                    if letra != "." and cor_do_contorno:
                        tela.fill(ESCURO, (x + i - 1, y + j - 1, 3, 3))
                    elif letra != ".":
                        tela.set_at((x + i, y + j), CORES_SOMBRINHA[letra] if tem else (70, 60, 90))
    if sombrinha.descanso and sombrinha.restantes:
        largura = SOMBRINHAS * 11 - 4
        tela.fill(ESCURO, (8, y + 9, largura + 2, 4))
        tela.fill(AMARELO, (9, y + 10, round(largura * (1 - sombrinha.descanso / DESCANSO_SOMBRINHA)), 2))


def painel_pontos(tela, pontos):
    escrever(tela, f"{pontos:06d}", (LARGURA - 8, 11), 1, AMARELO, "direita")


def painel_moedas(tela, moedas, x=7, y=18):
    tela.blit(cortar("moeda", 14)[0][0], (x, y))
    escrever(tela, str(moedas), (x + 16, y + 7), 1, BRANCO, "esquerda")


def painel_da_fase(tela, fase):
    painel_vidas(tela, fase.jogador.vidas, 3)
    painel_moedas(tela, fase.moedas_ganhas)
    painel_sombrinhas(tela, fase.sombrinha, 36)
    painel_pontos(tela, fase.pontos)
    tela.blit(abrir("lata"), (LARGURA - 64, 17))
    escrever(tela, f"{fase.coletados}/{fase.total_lixos}", (LARGURA - 8, 26), 1, BRANCO, "direita")
    desenhar_poluicao(tela, fase)


def desenhar_poluicao(tela, fase):
    x, y, largura = LARGURA // 2 - 62, 16, 124
    piscando = fase.cheio and fase.tempo // 10 % 2
    escrever(tela, "Poluição", (LARGURA // 2, 9), 1, VERMELHO if piscando else BRANCO)
    pygame.draw.rect(tela, ESCURO, (x - 2, y - 1, largura + 4, 10))
    pygame.draw.rect(tela, (70, 60, 90), (x, y + 1, largura, 6))
    if fase.poluicao < 45:
        cor = VERDE
    elif fase.poluicao < 75:
        cor = AMARELO
    else:
        cor = VERMELHO
    cheia = round(largura * fase.poluicao / 100)
    pygame.draw.rect(tela, cor, (x, y + 1, cheia, 6))
    pygame.draw.rect(tela, BRANCO, (x, y + 1, cheia, 1))
    for i in range(1, 10):
        tela.fill(ESCURO, (x + i * largura // 10, y + 1, 1, 6))


def caixa(tela, area, cor=ROXO, borda=AMARELO):
    pygame.draw.rect(tela, ESCURO, area.inflate(6, 6))
    pygame.draw.rect(tela, borda, area.inflate(4, 4))
    pygame.draw.rect(tela, ESCURO, area.inflate(0, 0))
    pygame.draw.rect(tela, cor, area.inflate(-2, -2))


class ListaDeBotoes:
    """Botões em coluna, para tocar com o dedo."""

    def __init__(self, textos, centro, largura=150, altura=22, espaco=5):
        self.textos = dict(textos)          # nome interno: o que aparece escrito
        self.areas = {}
        for i, nome in enumerate(self.textos):
            self.areas[nome] = pygame.Rect(0, 0, largura, altura)
            self.areas[nome].center = (centro[0], centro[1] + i * (altura + espaco))
        self.marcado = next(iter(self.textos))

    def tratar_evento(self, evento):
        """Devolve o nome do botão escolhido, ou None."""
        nomes = list(self.areas)
        if evento.type == pygame.KEYDOWN:
            passo = {pygame.K_UP: -1, pygame.K_w: -1, pygame.K_DOWN: 1, pygame.K_s: 1}.get(evento.key)
            if passo:
                self.marcado = nomes[(nomes.index(self.marcado) + passo) % len(nomes)]
                sons.tocar("passo")
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                return self.marcado
        elif evento.type == pygame.MOUSEMOTION:
            for nome, area in self.areas.items():
                if area.collidepoint(evento.pos):
                    self.marcado = nome
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for nome, area in self.areas.items():
                if area.inflate(20, 4).collidepoint(evento.pos):      # folga para o dedo
                    self.marcado = nome
                    return nome
        return None

    def desenhar(self, tela):
        for nome, area in self.areas.items():
            marcado = nome == self.marcado
            caixa(tela, area, VERMELHO if marcado else AZUL, AMARELO if marcado else CINZA)
            escrever(tela, self.textos[nome], area.center, 1, AMARELO if marcado else BRANCO)
