"""Botões na tela do celular e a tela mais larga em volta do jogo.

O jogo continua com 480 x 270. Celular costuma ser mais comprido que isso, então a tela
inteira ganha a largura que faltar, o jogo fica no meio e os polegares ficam nas laterais.
"""
import pygame

from config import ALTURA, AMARELO, AZUL, BRANCO, ESCURO, LARGURA, ROSA, ROXO, VERDE, VERMELHO

TECLAS = {"esquerda": pygame.K_LEFT, "direita": pygame.K_RIGHT,
          "pular": pygame.K_SPACE, "atacar": pygame.K_x, "jogar": pygame.K_c}
TOPO_DOS_CONTROLES = 100        # acima disto, tocar não anda nem pula
LARGURA_MAXIMA = 660


def largura_da_tela(tamanho):
    """Largura da tela inteira, em pontos do jogo, para um aparelho deste tamanho."""
    comprida, baixa = max(tamanho), max(1, min(tamanho))
    largura = round(ALTURA * comprida / baixa)
    return max(LARGURA, min(LARGURA_MAXIMA, largura)) // 2 * 2


class Teclas:
    """Finge ser o teclado: vale o botão na tela e também a tecla de verdade."""

    def __init__(self, apertadas):
        self.apertadas = apertadas
        self.teclado = pygame.key.get_pressed()

    def __getitem__(self, tecla):
        return tecla in self.apertadas or bool(self.teclado[tecla])


class Controles:
    def __init__(self, largura):
        self.largura = largura
        self.margem = (largura - LARGURA) // 2      # onde o jogo começa
        self.dedos = {}                             # cada dedo na tela: o botão que ele aperta
        self.com_ataque = False                     # na luta final, o botão vermelho usa a arma
        self.botoes = {"esquerda": ((34, 232), 27), "direita": ((98, 232), 27),
                       "pular": ((largura - 36, 230), 29), "atacar": ((largura - 102, 236), 25),
                       "jogar": ((largura - 48, 168), 23),
                       "pausa": ((largura - 20, 52), 14)}
        self.desenhos = {}
        self.laterais = self.criar_laterais()

    # ------------------------------------------------------------ toques
    def botao_em(self, x, y):
        """A área de toque é bem maior que o desenho, para não precisar olhar o dedo."""
        px, py = self.botoes["pausa"][0]
        if abs(x - px) < 28 and abs(y - py) < 26:
            return "pausa"
        if y < TOPO_DOS_CONTROLES:
            return None
        if x < self.largura * 0.42:
            return "esquerda" if x < 66 else "direita"
        if x > self.largura * 0.58:
            if y < 196:
                return "jogar" if x > self.largura - 110 else None
            return "atacar" if x < self.largura - 69 else "pular"
        return None

    def tratar_evento(self, evento):
        """Devolve o botão que acabou de ser apertado, ou None."""
        if evento.type in (pygame.FINGERDOWN, pygame.FINGERMOTION):
            dedo, x, y = evento.finger_id, evento.x * self.largura, evento.y * ALTURA
            comecou = evento.type == pygame.FINGERDOWN
        elif evento.type == pygame.FINGERUP:
            self.dedos.pop(evento.finger_id, None)
            return None
        elif evento.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
            if getattr(evento, "touch", False):
                return None             # o mesmo toque já chegou como dedo
            if evento.type == pygame.MOUSEBUTTONUP:
                self.dedos.pop("mouse", None)
                return None
            comecou = evento.type == pygame.MOUSEBUTTONDOWN
            if not comecou and "mouse" not in self.dedos:
                return None
            dedo, (x, y) = "mouse", evento.pos
        else:
            return None

        antes, botao = self.dedos.get(dedo), self.botao_em(x, y)
        if not comecou and (botao == "pausa" or antes == "pausa"):
            return None                 # arrastar o dedo não pausa
        self.dedos[dedo] = botao
        return botao if botao != antes or comecou else None

    def soltar(self):
        self.dedos.clear()

    def teclas(self):
        return Teclas({TECLAS[b] for b in self.dedos.values() if b in TECLAS})

    # ------------------------------------------------------------ desenho
    def criar_laterais(self):
        """Faixa escura com papel picado, dos dois lados do jogo."""
        if not self.margem:
            return None
        faixa = pygame.Surface((self.margem, ALTURA))
        faixa.fill(ESCURO)
        cores = (ROSA, AMARELO, VERDE, AZUL, VERMELHO)
        for i in range(self.margem * ALTURA // 260):
            x, y = i * 37 % self.margem, i * 83 % ALTURA
            r, g, b = cores[i % 5]
            faixa.fill((r // 3 + 15, g // 3 + 10, b // 3 + 20), (x, y, 2 + i % 2, 2))
        return faixa

    def desenhar_laterais(self, tela):
        if self.laterais:
            tela.blit(self.laterais, (0, 0))
            tela.blit(self.laterais, (self.largura - self.margem, 0))
            tela.fill(AMARELO, (self.margem - 1, 0, 1, ALTURA))
            tela.fill(AMARELO, (self.largura - self.margem, 0, 1, ALTURA))

    def criar_botao(self, nome, apertado):
        raio = self.botoes[nome][1]
        imagem = pygame.Surface((raio * 2 + 2, raio * 2 + 2), pygame.SRCALPHA)
        c = raio + 1
        cor = {"pular": VERDE, "atacar": VERMELHO, "jogar": ROXO}.get(nome, AZUL)
        pygame.draw.circle(imagem, (*ESCURO, 190), (c, c), raio)
        pygame.draw.circle(imagem, (*cor, 230 if apertado else 120), (c, c), raio - 2)
        pygame.draw.circle(imagem, (*(AMARELO if apertado else BRANCO), 220), (c, c), raio - 1, 2)
        branco = (*BRANCO, 240)
        if nome in ("esquerda", "direita"):
            s = -1 if nome == "esquerda" else 1
            pygame.draw.polygon(imagem, branco, [(c + 11 * s, c), (c - 6 * s, c - 11), (c - 6 * s, c + 11)])
        elif nome == "pular":
            pygame.draw.polygon(imagem, branco, [(c, c - 13), (c - 12, c + 1), (c + 12, c + 1)])
            imagem.fill(branco, (c - 4, c + 1, 9, 10))
        elif nome == "jogar" or nome == "atacar" and not self.com_ataque:       # a sombrinha
            y = c - 1
            pygame.draw.circle(imagem, branco, (c, y), 11, draw_top_left=True, draw_top_right=True)
            imagem.fill(branco, (c - 1, y, 2, 11))
            imagem.fill(branco, (c - 5, y + 9, 5, 2))
            for x in (c - 4, c + 3):
                pygame.draw.line(imagem, (*cor, 255), (x, y), (c, y - 10))
            if nome == "jogar":             # riscos de quem vai voando
                for i in range(3):
                    imagem.fill(branco, (c - 18 + i, y - 8 + i * 5, 5, 2))
        elif nome == "atacar":              # estrela de estouro
            pygame.draw.polygon(imagem, branco, [
                (c, c - 13), (c + 3, c - 4), (c + 12, c - 5), (c + 5, c + 2), (c + 8, c + 11),
                (c, c + 5), (c - 8, c + 11), (c - 5, c + 2), (c - 12, c - 5), (c - 3, c - 4)])
        else:
            imagem.fill(branco, (c - 5, c - 5, 4, 11))
            imagem.fill(branco, (c + 2, c - 5, 4, 11))
        return imagem

    def desenhar(self, tela):
        apertados = set(self.dedos.values())
        for nome, ((x, y), raio) in self.botoes.items():
            chave = (nome, nome in apertados, self.com_ataque)
            if chave not in self.desenhos:
                self.desenhos[chave] = self.criar_botao(nome, nome in apertados)
            tela.blit(self.desenhos[chave], (x - raio - 1, y - raio - 1))
