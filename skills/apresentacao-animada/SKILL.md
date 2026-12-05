---
name: apresentacao-animada
description: Motion graphics em HTML para MP4. Entrega - apresentação acadêmica (notas, folhas, roteiro, voz do aluno). Redes - vídeo vertical curto, só legenda, música NCS opcional. Use em "monta a apresentação", "apresentação animada", "motion graphics", "vídeo da entrega", "roteiro do vídeo", "folhas para apresentar", "vídeo para as redes", "vídeo para postar", "motion da extensão", "prompt de vídeo", "storyboard", "vídeo de terminal", ou se um enunciado exigir vídeo/demonstração. NÃO use para vídeo em React (remotion-best-practices), editar mídia existente (ffmpeg-skill) ou 3D (blender-*).
---

# Apresentação animada e motion

Arquivos de apoio nesta pasta: `estilos.md` (bloco STYLE, lista "evitar", 5 estilos prontos, UI viva, loop), `pedido.md` (modelo de pedido por tipo de vídeo, mensagens de correção), `docs/video/direcao-animacao.md` do repo estack (leia quando dirigir cenas, câmera, ritmo e som, escrever o prompt de direção ou receber cena 3D; guia completo com ferramentas e links; a pasta da skill pode ser um link, então abra pelo caminho real: `cat "$(dirname "$(dirname "$(realpath <pasta desta skill>)")")/docs/video/direcao-animacao.md"`; se faltar, a instalação não trouxe o doc), `exemplo.html` (página 9:16 mínima com `renderAt` e `TEXTS`), `scripts/`, `terminal.md` (leia quando o vídeo mostra um terminal digitando em sincronia com a fala).

## Pré-requisitos

- **Node** 20 ou mais novo, com `playwright-core@1.65.1` instalado na pasta do vídeo (seção 5).
- **ffmpeg** e **ffprobe** no `PATH` (render, mixagem e conferência).
- **`rsvg-convert`** (pacote `librsvg`; macOS `brew install librsvg`, Debian/Ubuntu `apt install librsvg2-bin`), só no modo Entrega: desenha a legenda de cada cena como PNG, porque muitos builds do ffmpeg vêm sem o filtro `drawtext`. Se `ffmpeg -filters | grep drawtext` achar o filtro, pode usar `drawtext` no lugar.
- **Navegador Chromium** (Chrome, Brave ou Chromium); o render não baixa navegador. No macOS ele acha o app em `/Applications`; em outro caso, aponte o executável com `--navegador <caminho>` ou `NAVEGADOR=<caminho>` (ex.: `NAVEGADOR=$(command -v chromium) node render.mjs ...`).
- **Python 3**, só para a música (`scripts/ncs.py`).

## 1. Modo e briefing

| Pedido | Modo | Entrega |
|---|---|---|
| Trabalho acadêmico, apresentação, vídeo da entrega com voz | **Entrega** (seção 3) | HTML com teclas + notas, `FOLHAS.md`, `APRESENTACAO.md`, roteiro, `montar.sh`, MP4 final |
| Vídeo para postar (Reels, TikTok, Shorts, LinkedIn) de um projeto ou produto | **Redes** (seção 4) | um MP4 vertical (padrão `~/Downloads`), mais a versão com música se pedir |

Sem pedido de formato: Entrega para trabalho acadêmico, Redes para produto. Não pergunte o modo.

**Briefing numa mensagem só.** Antes de começar, leia o que já existe (pedido, enunciado, README, código) e pergunte **uma vez**, numa só mensagem, só o que faltar destes cinco: (1) o que o espectador precisa entender ao fim, em uma frase; (2) duração e proporção; (3) fatos reais que podem aparecer (números, nomes, telas) e onde conferi-los; (4) áudio: mudo, NCS, trilha própria (BPM), voz do aluno ou narração por voz (não gere narração antes da resposta); (5) estilo e referência: peça um vídeo ou print de referência além do estilo (um de `estilos.md`, a identidade do projeto ou "você escolhe"); "premium" sem exemplo não vale, e sem referência o estilo vale. O que o usuário não responder vira padrão declarado (ex.: "30 s, 9:16, mudo, estilo do projeto"). Não pergunte de novo depois. Se o pedido já cobre os cinco, não pergunte nada. Confira a referência quadro a quadro (material, luz, câmera, olhos, ritmo, texto) antes de gerar e passe o que achou para o bloco STYLE (regra 4). Para o usuário montar o pedido, aponte `pedido.md`.

## 2. Regras dos dois modos

1. **Verdade:** toda frase na tela bate com o código, o README ou o enunciado (valores, nomes, botões, resultados de teste). Recurso que não existe ou ainda não foi lançado não entra. Afirmação sobre o mundo real só com fonte; sem fonte, sai. Confira cada frase com `grep` (seção 6, item 6). Todo número na tela tem fonte e data; não atribua a uma causa o que a fonte não isola, e diga quando o dado é nacional e não local. Conteúdo de saúde: afirmação clínica só com fonte e revisão do profissional responsável, sem promessa nem antes e depois. Não cite estabelecimento pelo nome sem autorização.
2. **Dados:** dados reais do projeto (log, saída de comando) quando forem do projeto; dados de pessoa (notas, nomes, RA, e-mail) sempre inventados; exceção: comentário real citado sem mudar uma palavra, refeito em HTML sem nome, foto, @handle nem avatar de quem escreveu (trecho com nome ou dado pessoal: outro trecho, ou fica de fora). Números de exemplo seguem as regras do produto (arredondamento, pesos): calcule e confira com `python3 -c`.
3. **Determinístico:** `window.renderAt(t)` desenha cada quadro como função pura do tempo; nada de contador de quadros, `Date.now()` ou aleatório sem semente; `window.TOTAL` em segundos; `window.pronto = true` depois de `document.fonts.ready`. Confira com `grep -n "Date.now\|Math.random" x.html` e leia os achados: só conta o que `renderAt` chama (o tocador pode usar `performance.now`). Aberto no navegador, a página toca sozinha (Espaço pausa, ← → 1 s). Modelo: `exemplo.html`.
4. **Estilo em números:** escreva o bloco `STYLE` de `estilos.md` (paleta hex, escala de tipo, curvas nomeadas, fps (30 se o estilo não disser), câmera, margens, transição, "evitar") no topo do `<style>` como comentário e em `:root`, e confira os quadros contra ele. Se o projeto tem identidade (site, extensão), copie os tokens, as fontes (`@font-face` com caminho relativo ao `.woff2` do repositório) e o logo (`<symbol>` SVG); não invente outro estilo. Todo `font-family` termina num fallback genérico, para a fonte reserva não mudar o layout. A lista "evitar" padrão vale sempre.
5. **Tempo de leitura:** cada texto fica na tela pelo menos `letras/15 + 1,5 s`; título pelo menos 4 s, legenda pelo menos 1,8 s. Declare `window.TEXTS` (todo texto visível, com `kind` = `title`, `subtitle` ou `text`, contando só o tempo em que está inteiro na tela, sem as transições) e confira com `--leitura` (seção 5). Texto que não cabe no tempo: corte o texto ou alongue a cena, nunca aceite a violação.
6. **Créditos:** todo ativo de terceiros (fonte, trilha, imagem, mapa, ícone, biblioteca embutida) entra num `CREDITS.md` ao lado do HTML: nome, autor, licença, link, onde aparece. Sem licença que permita o uso, não entra. Referência de estilo ensina, não se copia (personagem, logo, melodia); personagem é desenho próprio, nunca pessoa real sem autorização. Confira que cada ativo do HTML tem sua linha no `CREDITS.md`.
7. **Disciplina:** em coursework, siga o `AGENTS.md` da pasta do curso, se existir (o que é do aluno e o que pode ser feito por IA); confira com `ls` que ele existe.
8. **Direção por cena:** uma emoção por cena. Antes de animar, escreva a direção: o que o personagem pensa, para onde o público olha, por que a câmera se move, o que está em foco e que contraste muda em relação à cena anterior; movimento sem motivo sai. Confira cada cena com a lista (12 princípios da animação, Lasseter 1987): olho antes do corpo, preparação, amassa e estica, passa do ponto e acomoda, pausa antes do impacto, uma ideia por quadro, três camadas de profundidade, luz principal + preenchimento + contorno, câmera nunca totalmente parada (salvo `câmera: parada` do estilo e a parada final), velocidade nunca constante. Contraste é a regra: se tudo se move, nada chama atenção. Onde o estilo de `estilos.md` manda `câmera: parada` ou proíbe tremida, elástico e overshoot, o estilo vale mais que a lista.
9. **Roteiro em tabela:** antes de gerar, uma linha por cena com tempo, emoção (uma só), câmera, texto na tela e som; no modo Redes é o storyboard (seção 4), na Entrega a base do `roteiro.md`. Material real só onde a regra 2 permite (dados do projeto, comentário real sem nome); dado de pessoa continua inventado. Confira que nenhuma coluna está vazia (gravação de tela: `n/a` em câmera).
10. **Som:** o momento mais forte da música cai no impacto da tela (`-ss` = segundo do trecho forte − segundo do impacto, seção 4; se der negativo, `-ss 0` e `adelay=<(impacto − trecho forte) em ms>:all=1` antes dos `afade`, e o fade-in vira `afade=t=in:st=<atraso em s>:d=0.3`); trilha própria termina numa batida junto do último elemento (impacto e último elemento em múltiplos de 60/BPM s, troque o `afade=t=out` do comando por `st=<duração-0.1>:d=0.1`); um som curto por ação. NCS não traz BPM e você não ouve a faixa: diga que a batida final não foi conferida. Confira com `ffprobe` que áudio e vídeo têm a mesma duração e refaça a conta do `-ss`.

Método de direção adaptado de Gabriel Zim, DougBot, artigo no X de 02/12/2026.

## 3. Modo Entrega

Se o usuário tiver uma apresentação anterior neste formato, leia antes e copie a estrutura, não o conteúdo. Sem modelo, siga as peças abaixo. O formato: guia com cola rápida, cena por cena, glossário e perguntas; folhas Na tela / Falar / Mais para falar / Se perguntarem; teclas na peça 2.

Antes: leia o enunciado inteiro e faça a tabela "exigência → cena" (cada item que o vídeo precisa mostrar e cada pergunta que a equipe deve saber responder vira uma cena).

Peças:
1. **`docs/apresentacao/folhas.json`**: uma parte por cena, com `titulo`, duração, `tela`, `falar`, `mais` e `pergunta` [pergunta, resposta]. Confira: `python3 -m json.tool` sem erro e uma parte por linha da tabela.
2. **`template.html` + `build.py`**: geram `apresentacao-animada.html` (um arquivo, abre offline: fontes e bibliotecas embutidas) e regeneram `docs/FOLHAS.md`; confira que `python3 build.py` sai 0 e que o HTML abre sem rede. Teclas: Espaço, ←, →, R (reinicia), N (notas em outra janela).
3. **Motion** (método https://awesomeclaude.ai/claude-motion-graphics): abertura com o lugar real quando fizer sentido (prédios do OpenStreetMap via Overpass, uma consulta salva em JSON, crédito "© OpenStreetMap contributors" na tela, extrudados em Three.js); dados reais do projeto mostrados como saíram (estilo "história de dados" de `estilos.md`); demo de tela no estilo "UI viva"; confira que todo dado mostrado tem fonte e que o crédito OpenStreetMap está na tela.
4. **Render:** `scripts/render.mjs` desta skill com `--w 1920 --h 1080` (seção 5); confira o MP4 pela seção 6.
5. **`video/roteiro.md`**: por cena, o que deixar na tela, ações em ordem, duração e a **fala exata** (`falaNN`), com os nomes reais dos botões; confira cada `falaNN` com o `cenaNN` dela e os nomes com `grep`.
6. **`video/montar.sh`**: junta `video/gravacoes/cenaNN.mov` + `falaNN.m4a` (o usuário grava tela e voz) com o MP4 animado; normaliza para 1920x1080 30 fps; legenda com o título da cena via `rsvg-convert` (ver Pré-requisitos); concatena em `video/<projeto>-final.mp4`. Teste com arquivos falsos (`testsrc2` + `sine`) antes de o usuário gravar; confira com `ffprobe` 1920x1080 e 30 fps no final.
7. **`docs/APRESENTACAO.md`**: cola rápida, como usar, cenas, glossário, perguntas do enunciado com resposta pronta; confira que nenhuma ficou sem resposta.

## 4. Modo Redes (só motion)

Sem folhas, roteiro, `montar.sh` nem gravações. Se o usuário tiver um vídeo anterior neste formato, copie dele o motor de animação do `<script>` e os estilos de legenda, e troque cenas e tokens; sem modelo, escreva o motor descrito abaixo.

- **Storyboard antes do código.** Mostre uma tabela com tempos e **espere o OK** antes de escrever HTML. Uma linha por cena: `início–fim (s)`, o que aparece, emoção, câmera, som (regra 9), **leituras** (cada coisa que o espectador precisa ler ou notar, com o tempo de cada uma pela regra 5), texto exato na tela (com a fonte do `grep`), transição de saída. Some as leituras: se passam do tempo da cena, corte leitura ou alongue a cena. Corrigir uma linha da tabela custa uma mensagem; corrigir cena pronta, um render.
- **Formato:** 1080x1920, 30 fps, 30 a 40 s, 6 a 8 cenas de 4 a 6 s (cena com título: pelo menos 4,8 s, porque o título fica 4 s inteiro na tela e as trocas comem o resto). Cena 1 é o gancho (a dúvida do público em serifa grande, 150 a 170px, que se entende sem som no primeiro segundo); a última é a marca, a promessa em 3 linhas curtas e o link num botão, parada de 0,8 a 1,2 s no fim. Algo se move em toda cena; um conceito novo por vez. Termine num quadro que funciona em loop (loop perfeito: `estilos.md`).
- **Zonas seguras:** nada importante acima de 160px nem abaixo de 1590px (botões e legenda do app); marca pequena no topo a partir de 170px; título da cena a partir de 300px; cards entre 640 e 1460px.
- **Legenda queimada:** uma frase por cena que se entende sem som e cabe no tempo da regra 5 (40 letras pedem 4,2 s na tela, então cena de 5 s); faixa da cor do texto com letra clara, 44px, `box-decoration-break:clone`, `bottom:330px`. Card nunca encosta na legenda.
- **Conteúdo:** um recurso por cena, com o texto real da interface (copie a string do código com `grep`). Mostre a ação (digitar, clicar com cursor, marcar ✓, data riscada) e o resultado, não uma lista de recursos. Tela de produto: regras de "UI viva" em `estilos.md` (UI refeita em HTML, nunca screenshot).
- **Motor:** `data-in` (segundo de entrada), `data-a` (`up`, `left`, `drop`, `pop`, `fade`, `sx` para marca-texto e risco), `data-d` (duração); cenas com `data-ini`/`data-fim` e troca cruzada de 0,4 s; interações escritas em `renderAt(t)`; `window.TEXTS` lido das mesmas cenas (como em `exemplo.html`).
- **Saída:** `~/Downloads/<nome>-video.mp4` (ou `--saida`). No repositório, só o HTML, o `CREDITS.md` e o `package.json`; `node_modules/` e `frames/` no `.gitignore` (confira com `git status --short`).
- **Música (se pedir; padrão NCS):** `python3 -I scripts/ncs.py` lista as faixas da home do ncs.io (título, artista, gênero, segundo do trecho forte, slug); `python3 -I scripts/ncs.py get "<título>" <arquivo>.mp3` baixa. Prefira House, Deep House ou Future Bass para produto. Mixe (áudio nunca gravado do navegador):

  ```sh
  ffmpeg -i video.mp4 -ss <trecho forte − impacto> -t <duração> -i faixa.mp3 \
    -filter_complex "[1:a]afade=t=in:d=0.3,afade=t=out:st=<duração-2.5>:d=2.5,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart <nome>-video-ncs.mp4
  ```

  Mantenha a versão muda. Você não ouve a faixa: diga qual escolheu e por quê (gênero, trecho marcado) e ofereça trocar. **Uso e crédito ([política NCS](https://ncs.io/usage-policy)):** livre para criadores independentes no YouTube e na Twitch, inclusive monetizado, com o crédito do artista e da faixa na descrição. Copie o crédito da página da faixa (`ncs.io/<slug>`; se o slug saiu vazio, procure a faixa no ncs.io) ou da descrição do vídeo dela no canal oficial; não monte de memória. A política também pede o link do upload da NCS (o vídeo da faixa no canal oficial) na descrição; em live na Twitch ou no YouTube, use a linha que ela dá: "Music provided by http://spoti.fi/NCS". A política não cita TikTok, Reels, Shorts nem LinkedIn, e marca ou serviço promovendo um produto deve falar com o time de parcerias da NCS: nesses casos, diga ao usuário para conferir a política (ou pedir licença) antes de publicar.

## 5. Ferramentas desta skill

- **`scripts/render.mjs`**: copie para a pasta do vídeo, `npm i playwright-core@1.65.1` ali (sem baixar navegador; usa `--navegador`/`NAVEGADOR`, senão Brave, Chrome ou Chromium).
  - `node render.mjs --html x.html` → `~/Downloads/x-video.mp4` (1080x1920, H.264 com cor marcada BT.709: primárias, transferência, matriz, faixa tv); `--w` e `--h` para outra proporção (16:9: `--w 1920 --h 1080`; tamanhos na tabela de `pedido.md`); `--de 7 --ate 13` para um trecho; `--saida` muda o arquivo. Se o MP4 de saída já existe, o render para com erro; use outra `--saida` ou `--sobrescrever`. Confira o código de saída com `echo $?` depois de cada render.
  - `--quadros 2.5,9,15 --pasta frames` só grava PNGs para revisão.
  - `--leitura` só confere o tempo de leitura de `window.TEXTS` (função `t => [{text, kind}]` ou lista `[{text, kind, from, to}]`): imprime cada texto curto com o tempo que teve e o que precisa, e sai com código 3.
  - `--relogio` para página animada por GSAP, CSS ou `requestAnimationFrame` sem `renderAt`: relógio virtual (`performance.now`, `Date.now` e rAF falsos; animações CSS/Web Animations pausadas no tempo de cada quadro). Duração de `window.TOTAL` ou `--duracao <s>`. Não cobre `setTimeout`/`setInterval`, iframes, animação ligada ao scroll, nem os eventos de fim (`finished`, `animationend`): encadeie cenas pelo tempo. Setup assíncrono (fetch, imagem): comece com `window.pronto = false` e marque `true` sem depender de rAF ou animação (o relógio só anda depois). `new Date()` continua no tempo real. Tempos de `--quadros`/`--de` caem no quadro mais próximo. Também: `playbackRate`, `reverse()`, `animation-play-state` e seek próprio da página são sobrescritos (a animação anda para a frente a 1x desde que apareceu); laço de espera em `Date.now` durante o carregamento trava; animação criada dentro de promise começa um quadro depois. Com GSAP, prefira o modo padrão: timeline pausada e `window.renderAt = t => tl.seek(t)`.
- **Folha de contato:** `ffmpeg -pattern_type glob -i 'frames/t*.png' -vf "scale=432:768,tile=5x2:padding=8:color=gray" frames/sheet.png` e leia a imagem (10 quadros num print só; 16:9: `scale=768:432,tile=3x3`, 9 quadros). Vídeo de referência: `ffmpeg -v error -y -i ref.mp4 -vf "fps=1/N,scale=768:432,tile=3x4:padding=8:color=gray" -frames:v 1 sheet.png`, com N = duração ÷ 12; use a folha como especificação visual (traço, proporções, expressões, cores, fontes, cenário, fim) e refaça tudo em desenho próprio (regra 6).
- **Prévia leve:** `ffmpeg -i x.mp4 -vf "scale=540:960,fps=24" -c:v libx264 -crf 30 -an previa.mp4` (16:9: `scale=854:480`).

## 6. Rodadas e conferência

**Rodadas.** Storyboard (OK do usuário) → quadro parado da cena-chave (personagem ou cena, `--quadros`), conferido contra o STYLE e a referência (se houver), com silhueta legível no tamanho de celular; mostre ao usuário e espere o OK (aprovação de rodada, não pergunta de briefing) → só então animar → prévia barata de todos os momentos lado a lado (`--quadros` com um tempo por cena na folha de contato, seção 5) → render completo → conferência abaixo → **uma rodada de correção** feita por você antes de mostrar. Depois da prévia, refaça só os quadros afetados (`--quadros`, `--de`/`--ate`). Pedido de mudança do usuário: uma por linha, mantendo o resto (modelo e frases em `pedido.md`).

1. Confira os quadros do meio de cada cena na folha de contato (seção 5) e dois quadros vizinhos (`--quadros 5,5.1`) por cena: texto cortado, letras encostando, card sobre a legenda, fonte errada, palavra órfã numa linha, item pequeno demais para celular, objeto atravessando outro, quadro vazio, tempo morto, personagem diferente da referência, tremor, branco estourado, cor fora da paleta do STYLE, algo da lista "evitar". Corrija e só então mostre qualquer quadro ao usuário.
2. Confira os quadros das trocas, tirados do MP4 final (`ffmpeg -ss <t> -i x.mp4 -frames:v 1`): nenhuma cena fantasma fora da sua janela.
3. Confira que `node render.mjs --html x.html --leitura` sai 0.
4. Confira com `ffprobe -v error -show_streams -show_entries format=duration x.mp4` o tamanho, `r_frame_rate=30/1`, `color_space`, `color_transfer` e `color_primaries` = `bt709`, `color_range=tv`, duração; versão muda sem stream de áudio; versão com música em torno de -14 LUFS (`-af ebur128`).
5. Confira quadro preto: `ffmpeg -i x.mp4 -vf blackdetect=d=0.1:pix_th=0.10 -an -f null - 2>&1 | grep black_start` sem saída. Em estilo escuro, um fundo quase preto com pouco texto também acusa: abra o quadro do tempo indicado antes de mudar algo.
6. Verdade: confira cada frase da tela com `grep` no código ou no README. Na Entrega, uma review em contexto limpo: "toda afirmação da apresentação e do roteiro bate com o código e com a pesquisa?". Corrija e renderize de novo.
7. Confira com `git status --short` que arquivos acima de ~50 MB e os quadros de revisão ficam fora do git. Commit, push e publicação só quando o usuário pedir.

**Relatório final:** caminho do MP4, duração, formato e fps, storyboard como ficou, o bloco STYLE usado, `CREDITS.md`, o que foi conferido e o que não (áudio, reprodução do arquivo inteiro) e os dois momentos mais fracos com como melhorar.

## Falhas

- `render.mjs` sai 2 (erro na página ou `@font-face` sem carregar) → corrija o erro do console ou o caminho do `.woff2` e renderize de novo (a fonte reserva entra calada sem esse aviso).
