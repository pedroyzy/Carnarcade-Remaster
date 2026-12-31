"""O Rei do Lixo e a luta final na Ponte Duarte Coelho."""
import random

import pygame

import sons
from armas import ARMAS, atirar
from cenario import Cenario
from config import (AMARELO, BRANCO, CHAO, DANO_SOMBRINHA, LARGURA, PONTOS_LIXO, PONTOS_VIDA, VIDA_CHEFE,
                    VIDAS_NA_LUTA, VERMELHO)
from corpo import Corpo
from efeitos import Efeitos
from enemy import Capanga
from fonte import escrever
from imagens import cortar
from item import Lixo
from level import FoliaoParado, Mapa
from player import Jogador
from sombrinha import Sombrinha

QUADRO, PES_DO_QUADRO = 144, 123
# quantas voltas do jogo cada quadro dura
RITMO = {"parado": 7, "costas": 7, "andar": 7, "arremesso": 5, "salto": 1, "dano": 7, "risada": 7, "derrota": 9}
SOLTAR_SACO, FIM_ARREMESSO = 25, 45      # o saco sai no quadro 5, quando a mão chega na frente
ATACAR = (pygame.K_x, pygame.K_k, pygame.K_LCTRL, pygame.K_RCTRL)

ARENA = [["", "", "", "", "   =====              =====", "", "  n                          n",
          "G" * 30]]
SO_O_CHAO = [[""] * 7 + ["G" * 30]]     # o chefão é pesado demais para as tábuas


class Saco:
    """Saco de lixo arremessado: cai onde o jogador estava e se abre."""

    def __init__(self, x, y, alvo, tempo=52):
        self.x, self.y = x, y
        self.vx = (alvo - x) / tempo
        self.vy = (CHAO - 8 - y) / tempo - 0.5 * 0.2 * tempo
        self.area = pygame.Rect(0, 0, 15, 15)
        self.contador = 0
        self.abriu = False

    def atualizar(self):
        self.contador += 1
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2
        self.area.center = (round(self.x), round(self.y))
        self.abriu = self.y >= CHAO - 8

    def desenhar(self, tela):
        normais, espelhados = cortar("saco", 24)
        quadros = normais if self.vx < 0 else espelhados       # gira para o lado em que voa
        imagem = quadros[self.contador // 4 % len(quadros)]
        tela.blit(imagem, imagem.get_rect(center=self.area.center))


class Onda:
    """Onda no chão, quando o chefão cai: é só pular."""

    def __init__(self, x, sentido):
        self.x, self.vx = x, 2.7 * sentido
        self.area = pygame.Rect(0, 0, 12, 10)
        self.contador = 0
        self.vivo = True

    def atualizar(self):
        self.contador += 1
        self.x += self.vx
        self.area.midbottom = (round(self.x), CHAO)
        self.vivo = self.contador < 80 and -20 < self.x < LARGURA + 20

    def desenhar(self, tela):
        normais, espelhados = cortar("onda", 20)
        quadros = normais if self.vx > 0 else espelhados
        imagem = quadros[self.contador // 4 % len(quadros)]
        tela.blit(imagem, imagem.get_rect(midbottom=(self.area.centerx, CHAO + 1)))


class ReiDoLixo(Corpo):
    """Cada estado dura um tempo; quando acaba, ele escolhe o próximo."""

    def __init__(self):
        super().__init__(380, -20, 40, 92)
        self.vida = VIDA_CHEFE
        self.estado, self.tempo = "entrada", 0
        self.para_direita = False       # a referência olha para a frente; o braço fica à esquerda
        self.brilho = 0                 # fica branco quando é acertado
        self.ultimo = ""
        self.proximo_tombo = VIDA_CHEFE * 3 // 4
        self.quadro_salto = 0
        self.pousou = 0                 # tempo desde que caiu do salto

    @property
    def bravo(self):
        return self.vida <= VIDA_CHEFE // 2

    def mudar(self, estado):
        self.estado, self.tempo = estado, 0
        if estado == "risada":
            sons.tocar("risada")

    def levar(self, dano):
        if self.estado in ("entrada", "derrota"):
            return
        self.vida = max(0, self.vida - dano)
        self.brilho = 6
        sons.tocar("acerto")
        if self.vida == 0:
            self.mudar("derrota")
            self.vx = 0
            sons.tocar("queda")
        elif self.vida <= self.proximo_tombo:       # a cada quarto de vida, fica tonto
            self.proximo_tombo -= VIDA_CHEFE // 4
            if self.no_chao:
                self.vx = 0
                self.mudar("dano")

    def atualizar(self, luta):
        self.tempo += 1
        self.brilho = max(0, self.brilho - 1)
        estava_no_ar = not self.no_chao
        getattr(self, "fazer_" + self.estado)(luta)
        self.mover(luta.mapa_do_chefe)
        if self.no_chao and estava_no_ar:
            luta.tremor = 14
            luta.efeitos.poeira(self.meio, CHAO, 14, 2.6)
            sons.tocar("queda")
            if self.estado == "salto":
                luta.ondas += [Onda(self.meio - 20, -1), Onda(self.meio + 20, 1)]

    def olhar(self, jogador):
        self.para_direita = jogador.meio > self.meio

    # ------------------------------------------------ um método por estado
    def fazer_entrada(self, luta):
        if self.no_chao and self.tempo > 110:
            self.mudar("risada")

    def fazer_parado(self, luta):
        self.vx = 0
        self.olhar(luta.jogador)
        if self.tempo > (40 if self.bravo else 66):
            opcoes = ["arremesso", "salto", "andar"]
            if len(luta.capangas) < 2:
                opcoes.append("risada")
            if self.ultimo in opcoes:
                opcoes.remove(self.ultimo)
            self.ultimo = random.choice(opcoes)
            self.mudar(self.ultimo)

    def fazer_andar(self, luta):
        self.olhar(luta.jogador)
        self.vx = (1.1 if self.bravo else 0.8) * (1 if self.para_direita else -1)
        if self.tempo % (4 * RITMO["andar"]) == 1:       # o calcanhar bate no chão
            luta.efeitos.poeira(self.meio + 14 * (1 if self.para_direita else -1), CHAO, 3)
        if self.tempo > 80 or abs(luta.jogador.meio - self.meio) < 30:
            self.mudar("parado")

    def fazer_arremesso(self, luta):
        self.vx = 0
        if self.tempo == 1:
            self.olhar(luta.jogador)
        if self.tempo == SOLTAR_SACO:
            lado = 1 if self.para_direita else -1
            alvos = [0, -70 * lado] if self.bravo else [0]
            for desvio in alvos:
                alvo = max(10, min(LARGURA - 10, luta.jogador.meio + desvio))
                luta.sacos.append(Saco(self.meio + 26 * lado, self.y - 4, alvo))
            sons.tocar("tiro")
        if self.tempo >= FIM_ARREMESSO:
            self.mudar("parado")

    def fazer_salto(self, luta):
        """Agacha, pula por cima até o jogador e cai fazendo onda."""
        if self.tempo == 1:
            self.olhar(luta.jogador)
        if self.tempo < 26:
            self.vx, self.quadro_salto = 0, 0 if self.tempo < 8 else 1
        elif self.tempo == 26:
            alvo = max(40, min(LARGURA - 40, luta.jogador.meio))
            self.vy = -8.6                  # fica uns 54 quadros no ar
            self.vx = max(-6, min(6, (alvo - self.meio) / 54))
        elif not self.no_chao:
            self.pousou = 0             # sobe esticado, encolhe no alto e cai de braços abertos
            self.quadro_salto = 2 if self.vy < -4 else 3 if self.vy < 2.5 else 4
        else:
            self.pousou += 1
            self.vx, self.quadro_salto = 0, 5 if self.pousou < 11 else 6
            if self.tempo > 100:
                self.mudar("parado")

    def fazer_risada(self, luta):
        """Dá risada e chama os capangas."""
        self.vx = 0
        if self.tempo == 30 and self.ultimo:
            for x in (14, LARGURA - 14):
                if len(luta.capangas) < 2 and abs(x - luta.jogador.meio) > 80:
                    luta.capangas.append(Capanga(x, CHAO))
        if self.tempo > 60:
            self.mudar("parado")

    def fazer_dano(self, luta):
        self.vx = 0
        if self.tempo > 75:
            self.mudar("salto")

    def fazer_derrota(self, luta):
        self.vx = 0

    def desenhar(self, tela):
        # chega de costas e só depois se vira para o jogador
        animacao = "costas" if self.estado == "entrada" else self.estado
        normais, espelhados = cortar("chefe_" + animacao, QUADRO)
        quadros = espelhados if self.para_direita else normais
        if animacao == "salto":
            n = self.quadro_salto
        elif animacao == "derrota":
            n = min(len(quadros) - 1, self.tempo // RITMO["derrota"])
        elif animacao == "dano":            # dois quadros do tranco, depois fica rodando de tonto
            n = self.tempo // RITMO["dano"]
            n = n if n < 2 else 2 + (n - 2) % (len(quadros) - 2)
        else:
            n = self.tempo // RITMO[animacao] % len(quadros)
        imagem = quadros[n]
        if self.brilho > 2:
            imagem = pygame.mask.from_surface(imagem).to_surface(setcolor=BRANCO,
                                                                unsetcolor=(0, 0, 0, 0))
        tela.blit(imagem, (round(self.meio) - QUADRO // 2, round(self.pes) - PES_DO_QUADRO))
        if self.estado == "dano":
            for i in range(3):              # estrelinhas de tonto
                x = self.meio - 18 + (self.tempo * 2 + i * 14) % 42
                tela.fill(AMARELO, (int(x), int(self.y) - 26 + i % 2 * 3, 3, 3))


class LutaFinal:
    """Uma tela só, sem câmera. Usa o mesmo mapa e o mesmo jogador das fases."""

    def __init__(self, partida):
        self.mapa = Mapa(ARENA)
        self.mapa_do_chefe = Mapa(SO_O_CHAO)
        self.cenario = Cenario("ponte", LARGURA)
        self.jogador = Jogador(70, CHAO)
        self.jogador.vidas = VIDAS_NA_LUTA
        self.arma = partida.arma
        self.sombrinha = Sombrinha()
        self.pontos = partida.pontos
        self.chefe = ReiDoLixo()
        self.tiros, self.sacos, self.ondas, self.capangas, self.lixos = [], [], [], [], []
        self.folioes = [FoliaoParado(x, tipo) for x, tipo in
                        ((26, "caboclo"), (150, "bailarina"), (250, "palhaco"), (452, "ursa"))]
        self.efeitos = Efeitos()
        self.tempo, self.espera, self.tremor = 0, 0, 0
        self.fim = 0                    # conta o tempo depois da vitória
        self.terminou = False

    def atualizar(self, teclas=None):
        teclas = teclas or pygame.key.get_pressed()
        self.tempo += 1
        self.tremor = max(0, self.tremor - 1)
        self.jogador.atualizar(self.mapa, False, teclas)
        self.efeitos.passos(self.jogador)
        self.usar_arma(teclas)
        self.sombrinha.atualizar(self.jogador, self.mapa, pode_bater=False)     # aqui o X é a arma
        self.chefe.atualizar(self)
        for coisa in self.tiros + self.sacos + self.ondas:
            coisa.atualizar()
        for capanga in self.capangas:
            capanga.atualizar(self.mapa, self.jogador)
        self.conferir_acertos()
        self.efeitos.atualizar()
        if self.chefe.vida == 0:
            self.comemorar()

    def usar_arma(self, teclas):
        self.espera = max(0, self.espera - 1)
        if any(teclas[t] for t in ATACAR) and not self.espera and not self.jogador.tonto:
            self.espera = ARMAS[self.arma]["espera"]
            sentido = -1 if self.jogador.para_esquerda else 1
            self.tiros += atirar(self.arma, self.jogador.meio + 12 * sentido,
                                 self.jogador.y + 12, sentido)
            sons.tocar("tiro")

    def conferir_acertos(self):
        jogador, chefe = self.jogador, self.chefe
        vivo = chefe.vida > 0 and chefe.estado != "entrada"
        for tiro in self.tiros:
            if vivo and tiro.vivo and tiro.area.colliderect(chefe.area):
                tiro.vivo = False
                chefe.levar(tiro.dano)
                self.efeitos.estouro(tiro.area.center, quantas=6 + tiro.dano * 2)
                self.efeitos.texto(str(tiro.dano), (chefe.meio, chefe.y), AMARELO)
            for capanga in self.capangas:
                if tiro.vivo and not capanga.fuga and tiro.area.colliderect(capanga.area):
                    tiro.vivo = tiro.arma == "trombone"     # a onda de som atravessa os capangas
                    capanga.fuga = 150
                    sons.tocar("rato")
        for sombrinha in self.sombrinha.voando:
            if vivo and sombrinha.vivo and sombrinha.area.colliderect(chefe.area):
                sombrinha.vivo = False
                chefe.levar(DANO_SOMBRINHA)
                self.efeitos.estouro(sombrinha.area.center, quantas=12)
                self.efeitos.texto(str(DANO_SOMBRINHA), (chefe.meio, chefe.y), AMARELO)
            for capanga in self.capangas:
                if sombrinha.vivo and sombrinha.area.colliderect(capanga.area) and capanga.apanhar():
                    sombrinha.vivo = False
                    sons.tocar("rato")
        for saco in self.sacos:
            if saco.area.colliderect(jogador.area) and not saco.abriu:
                jogador.levar_dano(saco.x)
            if saco.abriu:
                self.efeitos.estouro(saco.area.center, quantas=12)
                sons.tocar("lixo")
                self.lixos.append(Lixo(random.choice(("garrafa", "lata", "copo")), saco.area.centerx, CHAO))
        for onda in self.ondas:
            if onda.area.colliderect(jogador.area):
                jogador.levar_dano(onda.x)
        for capanga in self.capangas:
            self.pontos += capanga.encostar(jogador)
        if vivo and chefe.area.inflate(-8, -8).colliderect(jogador.area):
            jogador.levar_dano(chefe.meio)
        for lixo in self.lixos[:]:
            if lixo.area.colliderect(jogador.area):
                self.lixos.remove(lixo)
                self.pontos += PONTOS_LIXO
                self.efeitos.texto("+" + str(PONTOS_LIXO), lixo.area.center)
                sons.tocar("moeda")
        self.tiros = [t for t in self.tiros if t.vivo]
        self.sacos = [s for s in self.sacos if not s.abriu]
        self.ondas = [o for o in self.ondas if o.vivo]
        # capanga que fugiu até a borda vai embora
        self.capangas = [r for r in self.capangas if not (r.fuga and (r.meio < 16 or r.meio > LARGURA - 16))]

    def comemorar(self):
        """O chefão caiu: some tudo o que machuca e a festa começa."""
        if self.fim == 0:
            self.sacos, self.ondas, self.capangas = [], [], []
            self.pontos += 1000 + PONTOS_VIDA * max(0, self.jogador.vidas)
            self.jogador.vidas = max(1, self.jogador.vidas)
        self.fim += 1
        if self.fim % 12 == 0 and self.fim < 130:
            self.efeitos.estouro((self.chefe.meio + random.randint(-40, 40),
                                  CHAO - random.randint(5, 60)), quantas=14, forca=2.6)
        self.terminou = self.fim > 210

    def desenhar(self, tela):
        self.cenario.desenhar_fundo(tela, 700, 2.72)
        self.cenario.desenhar_chao(tela, 0, self.mapa)
        for foliao in self.folioes:
            foliao.desenhar(tela, 0, "festa" if self.fim else "triste" if self.chefe.bravo else "normal")
        self.mapa.desenhar_blocos(tela, 0)
        for lixo in self.lixos:
            lixo.desenhar(tela, 0)
        self.chefe.desenhar(tela)
        for coisa in self.capangas:
            coisa.desenhar(tela, 0)
        for coisa in self.tiros + self.sacos + self.ondas + self.sombrinha.voando:
            coisa.desenhar(tela)
        self.jogador.desenhar(tela, 0)
        self.efeitos.desenhar(tela)
        if self.fim:
            self.efeitos.confete(tela, self.tempo)
        if self.tremor:
            copia = tela.copy()
            tela.blit(copia, (0, self.tremor // 3 * (1 if self.tremor % 2 else -1)))
        self.desenhar_vida(tela)
        if self.chefe.estado == "entrada" or self.tempo < 150:
            escrever(tela, "Rei do Lixo", (LARGURA // 2, 76), 3, VERMELHO)
            escrever(tela, "Botão vermelho ataca. Roxo joga a sombrinha", (LARGURA // 2, 104), 1, BRANCO)

    def desenhar_vida(self, tela):
        escrever(tela, "Rei do Lixo", (LARGURA // 2, 246), 1, AMARELO)
        pygame.draw.rect(tela, (30, 22, 42), (138, 253, 204, 9))
        pygame.draw.rect(tela, (92, 40, 60), (140, 255, 200, 5))
        largura = round(200 * self.chefe.vida / VIDA_CHEFE)
        cor = (250, 146, 50) if self.chefe.bravo else VERMELHO
        pygame.draw.rect(tela, cor, (140, 255, largura, 5))
