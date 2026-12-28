# Carnarcade (jogo de plataforma)

**Para jogar:** instale o Pygame 2 (`pip install pygame`) e rode `python main.py` nesta pasta.

| Tecla | O que faz |
|---|---|
| Setas ou A e D | andar |
| Espaço ou seta para cima | pular |
| X | atacar, só na luta final |
| Esc | pausar |

## Arquivos

| Arquivo | O que tem |
|---|---|
| `main.py` | Abre a janela, troca de tela e roda o laço principal |
| `player.py` | O protagonista |
| `level.py` | O mapa e as regras da fase (lixo, poluição, festa) |
| `fases.py` | As seis fases, desenhadas com letras |
| `enemy.py` | Capanga, mancha, latinha e folião |
| `chefe.py` e `armas.py` | O Rei do Lixo, a luta final e as armas |
| `item.py` | Lixos, moedas, peça do Galo e barraca |
| `galo.py` | A montagem do Galo |
| `cenario.py` | Céu, prédios, rio, bandeirinhas e chão |
| `ui.py` e `telas.py` | Painel, botões e todas as telas |
| `corpo.py` | Gravidade e colisão, usadas por tudo o que anda |
| `partida.py` e `sons.py` | Progresso salvo, sons e opções |
| `config.py` | Velocidade, pulo, vidas, pontos e poluição |
| `assets/` | Imagens e sons |

Para mudar a dificuldade, altere `config.py`. Preços e força das armas estão em `armas.py`.
Para começar do zero, apague `progresso.json`, que o próprio jogo cria.

## Origem dos desenhos e dos sons

- O Rei do Lixo e o capanga foram animados a partir das imagens enviadas pelo Pedro.
- Os lugares foram desenhados olhando fotos da internet. Nenhuma foto está no jogo.
- As músicas são originais: frevo de rua nas fases, maracatu na luta final e frevo de bloco nos menus. Nenhuma gravação foi usada, tudo sai de `ferramentas/gerar_musicas.py`.
- O resto dos desenhos, os efeitos e as músicas foram criados pelo Claude (IA) para este projeto.

Os programas em `ferramentas/` geram os arquivos de `assets/`. Só são precisos para mudar
desenhos ou sons (`pip install numpy`); o jogo funciona sem eles.
