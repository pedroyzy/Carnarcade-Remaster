"""Tira fotos de um lugar dentro do jogo, sem abrir janela e sem mexer no progresso.

Uso:  python ferramentas/ver_lugar.py <lugar> <pasta das fotos>
Saem: jogo_1 a jogo_5 (a fase na hora certa, ampliada 2 vezes), horas (tarde, pôr do sol, noite
e amanhecer) e fundo (a paisagem inteira de dia, à noite e com a emenda da repetição no meio).
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pygame

pygame.init()
pygame.display.set_mode((480, 270))

from cenario import Cenario
from fases import FASES
from level import Fase
from partida import Partida

lugar, pasta = sys.argv[1], sys.argv[2]
os.makedirs(pasta, exist_ok=True)
numero = [f["lugar"] for f in FASES].index(lugar)


def foto(imagem, nome, vezes=2):
    grande = pygame.transform.scale(imagem, (imagem.get_width() * vezes, imagem.get_height() * vezes))
    pygame.image.save(grande, os.path.join(pasta, nome + ".png"))


tela = pygame.Surface((480, 270))
fase = Fase(numero, Partida())
for i in range(5):
    fase.camera = (fase.mapa.largura - 480) * i / 4
    fase.jogador.x = fase.camera + 180
    fase.desenhar(tela)
    foto(tela, f"jogo_{i + 1}")

cenario = Cenario(lugar, 4000)
folha = pygame.Surface((960, 540))
for i, hora in enumerate((0, 1, 2, 3)):
    cenario.desenhar_fundo(tela, 300, hora)
    folha.blit(tela, (i % 2 * 480, i // 2 * 270))
foto(folha, "horas", 1)

folha = pygame.Surface((1280, 600))
for i, (hora, comeco) in enumerate(((0, 0), (2, 0), (0, 640))):
    x = 0
    while x < 1280:             # junta pedaços da tela, andando junto com a paisagem de perto
        cenario.desenhar_fundo(tela, (x + comeco) / 0.35, hora)
        folha.blit(tela, (x, i * 200), (0, 26, 160, 200))
        x += 160
foto(folha, "fundo", 1)
print("Fotos em", pasta)