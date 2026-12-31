"""Desenha o ícone e a tela de abertura do aplicativo. Rode: python android/desenhar_icone.py"""
import math
import os

os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

AQUI = os.path.dirname(os.path.abspath(__file__))
PERSONAGENS = os.path.join(AQUI, "..", "assets", "personagens")
CORES = [(226, 58, 66), (255, 218, 64), (74, 190, 90), (72, 138, 246)]     # as da sombrinha de frevo
ROXO = (33, 24, 48)


def personagem(quem, tamanho):
    """O primeiro quadro parado, recortado e ampliado sem borrar."""
    tira = pygame.image.load(os.path.join(PERSONAGENS, quem, "parado.png")).convert_alpha()
    quadro = tira.subsurface((0, 0, 64, 64))
    corpo = quadro.subsurface(quadro.get_bounding_rect())
    vezes = max(1, min(tamanho // corpo.get_width(), tamanho // corpo.get_height()))
    return pygame.transform.scale(corpo, (corpo.get_width() * vezes, corpo.get_height() * vezes))


def icone():
    """Raios coloridos em 64 x 64, ampliados 8 vezes, com a personagem na frente."""
    fundo = pygame.Surface((64, 64))
    for y in range(64):
        for x in range(64):
            angulo = math.atan2(y - 34, x - 32) + math.pi
            fundo.set_at((x, y), CORES[int(angulo / (2 * math.pi) * 12) % 4])
    pygame.draw.circle(fundo, ROXO, (32, 34), 25)
    imagem = pygame.transform.scale(fundo, (512, 512))
    corpo = personagem("feminino", 400)
    imagem.blit(corpo, corpo.get_rect(center=(256, 266)))
    return imagem


def abertura():
    imagem = pygame.Surface((960, 540))
    imagem.fill(ROXO)
    for i, quem in enumerate(("feminino", "masculino")):
        corpo = personagem(quem, 300)
        imagem.blit(corpo, corpo.get_rect(midbottom=(330 + i * 300, 420)))
    return imagem


# O ícone do aplicativo agora é a capa com o Galo; icone() é o antigo e não é mais gravado
if __name__ == "__main__":
    pygame.display.set_mode((1, 1))
    pygame.image.save(abertura(), os.path.join(AQUI, "abertura.png"))
