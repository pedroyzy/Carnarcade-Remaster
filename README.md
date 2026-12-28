# 🎭 Carnarcade

Jogo de plataforma em pixel art que se passa no carnaval do Recife, feito em Python com Pygame.

![A luta final contra o Rei do Lixo](previa/luta.gif)

## 📖 A história

O Rei do Lixo desmontou o Galo da Madrugada e espalhou as peças pelo Recife. Você tem até o amanhecer para atravessar a cidade, recolher o lixo e montar o Galo na ponte.

## 🎮 Como jogar

| Tecla | O que faz |
|---|---|
| Setas ou `A` e `D` | andar |
| `Espaço`, `W` ou seta para cima | pular |
| `X` | atacar, só na luta final |
| `Esc` | pausar |

- **Recolha o lixo.** Cada lixo vale 100 pontos e baixa a poluição. O que fica para trás suja a cidade.
- **Cuidado com a barra de poluição.** Se ela encher, você fica mais lento e a cidade perde a cor.
- **Mantenha a rua limpa.** Os foliões começam a dançar e o lixo vale o dobro.
- **Junte moedas** para comprar uma arma de carnaval antes da luta final.
- **Pule em cima do capanga** e desvie da latinha, do folião com pressa e da mancha escorregadia.

![A primeira fase, no Shopping Recife](previa/fase.gif)

## 🗺️ As fases

1. Shopping Recife
2. Marco Zero
3. Rua do Bom Jesus
4. Fafire
5. Arena Pernambuco
6. Ponte Duarte Coelho, com a luta final

Cada uma das cinco primeiras fases dá uma peça do Galo. A última está com o Rei do Lixo.

## 🎺 As armas

| Arma | Preço | Como é |
|---|---|---|
| Lixo reciclável | grátis | voa em arco |
| Serpentina | 15 moedas | rápida e vai longe |
| Lança-confete | 30 moedas | três tiros, só de perto |
| Trombone de frevo | 50 moedas | onda de som gigante |

## 🚀 Como rodar

Você precisa do [Python 3](https://www.python.org/downloads/). O jogo foi testado no Windows, com Python 3.13 e Pygame 2.6.1.

1. Baixe o projeto em **Code > Download ZIP** e extraia a pasta.
2. Abra o terminal dentro da pasta e instale o Pygame:

   ```bash
   pip install pygame
   ```

3. Rode o jogo:

   ```bash
   python main.py
   ```

## 📁 O que tem em cada arquivo

| Arquivo | O que tem |
|---|---|
| `main.py` | abre a janela e troca de tela |
| `player.py` | personagem do jogador |
| `level.py` e `fases.py` | regras e mapas das fases |
| `enemy.py` | capanga e obstáculos |
| `chefe.py` e `armas.py` | Rei do Lixo, luta final e armas |
| `item.py` e `galo.py` | lixos, moedas e peças do Galo |
| `cenario.py` e `efeitos.py` | fundo, poeira, faíscas e confete |
| `telas.py` e `ui.py` | menus, botões e painéis |
| `config.py` | velocidade, pulo, vidas e pontos |
| `assets/` | imagens e sons |
| `ferramentas/` | programas que geram os desenhos e os sons |

Para mudar a dificuldade, altere o `config.py`. Para criar ou mudar um mapa, abra o `fases.py`: as fases são desenhadas com letras.

## 👏 Créditos

- **Ideia e direção:** Pedro Rocha
- **Programação, desenhos e sons:** feitos com o Claude (IA)
- **Rei do Lixo e capanga:** criados a partir de imagens do Pedro
- **Lugares:** desenhados olhando fotos do Recife e da Arena Pernambuco
- **Músicas:** originais, com pegada de frevo e maracatu
