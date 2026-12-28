"""Carnarcade: rode este arquivo para jogar."""
import pygame

import sons
from config import ALTURA, FPS, LARGURA
from partida import Partida
from telas import (Ajuda, Creditos, Derrota, Escolha, Final, FundoDeMenu, Historia, Jogo, Loja, Luta,
                   Menu, Opcoes, Resultado)


def aplicar_tela():
    """SCALED amplia o desenho de 480 x 270 para caber no monitor, sem borrar."""
    modo = pygame.SCALED | (pygame.FULLSCREEN if sons.opcoes["tela_cheia"] else pygame.RESIZABLE)
    try:
        pygame.display.set_mode((LARGURA, ALTURA), modo)
    except pygame.error as erro:
        print("Este modo de tela não funcionou aqui:", erro)
        sons.opcoes["tela_cheia"] = False
        pygame.display.set_mode((LARGURA, ALTURA))


class Carnarcade:
    def __init__(self):
        pygame.init()
        sons.carregar()
        aplicar_tela()
        pygame.display.set_caption("Carnarcade")
        self.relogio = pygame.time.Clock()
        self.partida = Partida()
        self.partida.carregar()

        fundo = FundoDeMenu()
        self.telas = {
            "menu": Menu(self.partida, fundo),
            "escolha": Escolha(self.partida, fundo),
            "historia": Historia(self.partida, FundoDeMenu(2)),
            "opcoes": Opcoes(self.partida, fundo, aplicar_tela),
            "ajuda": Ajuda(self.partida, fundo),
            "creditos": Creditos(self.partida, fundo),
            "jogo": Jogo(self.partida),
            "resultado": Resultado(self.partida),
            "loja": Loja(self.partida, FundoDeMenu(2.4)),
            "luta": Luta(self.partida),
            "derrota": Derrota(self.partida, FundoDeMenu(2)),
            "final": Final(self.partida),
        }
        self.rodando = True
        self.trocar_tela("menu")

    def trocar_tela(self, nome):
        if nome == "sair":
            self.rodando = False
            return
        self.nome = nome
        self.tela = self.telas[nome]
        if self.tela.musica == "fase":
            sons.tocar_fase()
        elif self.tela.musica:
            sons.tocar_musica(self.tela.musica)
        else:
            sons.parar_musica()
        self.tela.entrar()

    def tratar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False
                continue
            esc = evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE
            if esc and self.nome not in ("menu", "jogo", "luta"):
                proxima = "menu"
            else:
                proxima = self.tela.tratar_evento(evento)
            if proxima:
                sons.tocar("clique")
                self.trocar_tela(proxima)

    def quadro(self):
        """Uma volta do jogo: eventos, regras e desenho."""
        self.tratar_eventos()
        proxima = self.tela.atualizar()
        if proxima:
            self.trocar_tela(proxima)
        sons.atualizar()
        self.tela.desenhar(pygame.display.get_surface())
        pygame.display.flip()

    def rodar(self):
        while self.rodando:
            self.quadro()
            self.relogio.tick(FPS)
        pygame.quit()


if __name__ == "__main__":
    Carnarcade().rodar()
