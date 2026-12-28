"""Carnarcade para celular. No computador, o mouse faz o papel do dedo."""
import pygame

import sons
from config import ALTURA, FPS, LARGURA, NO_ANDROID
from partida import Partida
from telas import (Ajuda, Creditos, Derrota, Escolha, Final, FundoDeMenu, Historia, Jogo, Loja, Luta,
                   Menu, Opcoes, Resultado)
from toque import TECLAS, Controles, largura_da_tela

DO_MOUSE = (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION)
DO_DEDO = (pygame.FINGERDOWN, pygame.FINGERUP, pygame.FINGERMOTION)
VOLTAR = (pygame.K_ESCAPE, pygame.K_AC_BACK)       # K_AC_BACK é o "voltar" do Android
# Avisos do SDL. O Pygame do Android é antigo e não tem os nomes APP_..., só os números
SAIU_DA_FRENTE = (0x103, pygame.WINDOWMINIMIZED)
VOLTOU_PARA_A_FRENTE = (0x106, pygame.WINDOWRESTORED)


def abrir_tela():
    """Devolve a largura da tela inteira. SCALED amplia o desenho sem borrar."""
    if NO_ANDROID:
        aparelho = pygame.display.Info()
        largura = largura_da_tela((aparelho.current_w, aparelho.current_h))
        modo = pygame.SCALED | pygame.FULLSCREEN
    else:
        largura = largura_da_tela((2400, 1080))     # no computador, imita um celular comum
        modo = pygame.SCALED | pygame.RESIZABLE
    pygame.display.set_mode((largura, ALTURA), modo)
    return largura


class Carnarcade:
    def __init__(self):
        pygame.init()
        sons.carregar()
        self.controles = Controles(abrir_tela())
        pygame.display.set_caption("Carnarcade")
        self.relogio = pygame.time.Clock()
        self.partida = Partida()
        self.partida.carregar()

        fundo = FundoDeMenu()
        self.telas = {
            "menu": Menu(self.partida, fundo),
            "escolha": Escolha(self.partida, fundo),
            "historia": Historia(self.partida, FundoDeMenu(2)),
            "opcoes": Opcoes(self.partida, fundo),
            "ajuda": Ajuda(self.partida, fundo),
            "creditos": Creditos(self.partida, fundo),
            "jogo": Jogo(self.partida, self.controles),
            "resultado": Resultado(self.partida),
            "loja": Loja(self.partida, FundoDeMenu(2.4)),
            "luta": Luta(self.partida, self.controles),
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
        self.controles.soltar()
        self.controles.com_ataque = nome == "luta"
        if self.tela.musica == "fase":
            sons.tocar_fase()
        elif self.tela.musica:
            sons.tocar_musica(self.tela.musica)
        else:
            sons.parar_musica()
        self.tela.entrar()

    def jogando(self):
        """True quando os botões na tela valem: na fase ou na luta, sem pausa."""
        return self.nome in ("jogo", "luta") and not self.tela.pausado

    # ------------------------------------------------------------ eventos
    def tratar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False
            elif evento.type in SAIU_DA_FRENTE:
                self.sair_da_frente()
            elif evento.type in VOLTOU_PARA_A_FRENTE:
                if self.nome not in ("jogo", "luta"):
                    sons.pausar(False)
            elif evento.type == pygame.KEYDOWN and evento.key in VOLTAR:
                self.voltar()
            elif self.jogando() and evento.type in DO_MOUSE + DO_DEDO:
                self.apertar(self.controles.tratar_evento(evento))
            elif evento.type not in DO_DEDO:        # nos menus, o toque já vem como mouse
                self.passar_para_a_tela(evento)

    def sair_da_frente(self):
        """Ligação, outro aplicativo ou tela apagada: pausa e cala a música."""
        if self.jogando():
            self.pausar()
        else:
            sons.pausar(True)

    def pausar(self):
        self.controles.soltar()
        self.tela.pausar(True)

    def voltar(self):
        if self.nome in ("jogo", "luta"):
            if self.tela.pausado:
                self.tela.pausar(False)
            else:
                self.pausar()
        else:
            sons.tocar("clique")
            self.trocar_tela("sair" if self.nome == "menu" else "menu")

    def apertar(self, botao):
        if botao == "pausa":
            self.pausar()
        elif botao:
            self.tela.tratar_evento(pygame.event.Event(pygame.KEYDOWN, key=TECLAS[botao]))

    def passar_para_a_tela(self, evento):
        if evento.type in DO_MOUSE:                 # as telas contam a partir do canto do jogo
            dados = dict(evento.dict)
            dados["pos"] = (evento.pos[0] - self.controles.margem, evento.pos[1])
            evento = pygame.event.Event(evento.type, dados)
        proxima = self.tela.tratar_evento(evento)
        if proxima:
            sons.tocar("clique")
            self.trocar_tela(proxima)

    # ------------------------------------------------------------ laço
    def quadro(self, passos=1):
        """Uma volta: eventos, regras e desenho. Aparelho lento faz mais regras por desenho."""
        self.tratar_eventos()
        for _ in range(passos):
            proxima = self.tela.atualizar()
            if proxima:
                self.trocar_tela(proxima)
                break
        sons.atualizar()
        inteira = pygame.display.get_surface()
        self.tela.desenhar(inteira.subsurface((self.controles.margem, 0, LARGURA, ALTURA)))
        self.controles.desenhar_laterais(inteira)
        if self.jogando():
            self.controles.desenhar(inteira)
        pygame.display.flip()

    def rodar(self):
        passos = 1
        while self.rodando:
            self.quadro(passos)
            passou = self.relogio.tick(FPS)
            passos = max(1, min(3, round(passou * FPS / 1000)))
        pygame.quit()


if __name__ == "__main__":
    Carnarcade().rodar()
