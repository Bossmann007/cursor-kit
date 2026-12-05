# Direção: como o vídeo se move e conta a história

Referência da skill `apresentacao-animada` (`skills/apresentacao-animada/`), fora do kit de skills para não pesar no orçamento de texto. Leia ao dirigir cenas (regras 8 a 10 do `SKILL.md`), ao escrever o prompt de direção ou ao receber uma cena 3D. A lista curta de conferência está na regra 8; aqui ficam o porquê e como fazer em HTML. O que o `STYLE` e a lista "evitar" proíbem (explosão, elástico em tudo, sobra, `câmera: parada`) vale mais que qualquer item daqui. "O guia" é o texto de origem, descrito em Fontes; os números dele são dele, não regras.

## 1. Princípios

Contraste é o que dá efeito: uma pausa antes do impacto, o vazio antes do caos. Se tudo se move ao mesmo tempo, nada chama atenção.

**Atuação: primeiro o pensamento, depois o movimento.**
- Olhar antes do corpo: o foco ou o cursor chega primeiro, o resto vem depois (o guia usa 4 quadros; ponto de partida, ajuste na prévia).
- Preparação: um recuo curto no sentido contrário antes do movimento grande.
- Amassa e estica: `scaleX` e `scaleY` em sentidos opostos, só em coisa com peso (pulo, batida).
- Sobra e acomoda: passa do ponto, volta e para, como mola; só onde o `STYLE` permite, com a curva nomeada nele.
- Velocidade nunca constante: o movimento acelera e freia.
- Pausa: depois da explosão, quase parado; a pausa dá força ao impacto.

**Composição: uma ideia por quadro.**
- Um destaque forte por cena; a cor de destaque em um elemento só.
- Silhueta clara: o elemento principal se reconhece pelo contorno, também na miniatura da folha de contato.
- Espaço vazio no começo faz o acúmulo parecer grande.
- Três camadas (frente, meio, fundo), movidas em velocidades diferentes, dão profundidade.
- Luz principal grande e macia de um lado, preenchimento fraco do outro (a sombra não fica preta), contorno por trás (separa do fundo).

**Câmera: cada movimento tem um motivo.** Em HTML a câmera é uma transformação (`translate`, `scale`) no contêiner da cena, e ela nunca fica totalmente parada (salvo `câmera: parada` do `STYLE` e a parada final).

| Movimento | Motivo |
|---|---|
| Começar colado e recuar | curiosidade |
| Girar devagar em volta (só 3D; em HTML, camadas em velocidades diferentes) | profundidade |
| Aproximar aos poucos | pressão |
| Avançar rápido | impacto |
| Chicote na troca de cena | energia |
| Abrir o quadro | revelação |

O render grava quadros nítidos, sem borrão de movimento: no chicote, um `filter: blur` curto proporcional à velocidade imita o borrão; confira o quadro.

**Foco guia o olho.** O que está longe do ponto de interesse desfoca de leve; texto para ler fica sempre nítido.

**Ritmo e cor.** Calma, acúmulo, caos, silêncio, impacto, respiro. A cor acompanha (exemplo do guia: fundo claro, branco na virada, quase preto no fim).

**Som.**
- O pico da música cai no impacto da tela e a trilha termina numa batida junto do último elemento (conta e `ffmpeg` na regra 10). Um som curto por ação; volume final -14 LUFS.
- A IA não ouve: confira com medidor (`-af ebur128`) e espectrograma; o gosto é seu.
- Efeito sem conta: síntese (`ffmpeg -f lavfi`, NumPy). Com conta: API de efeitos da ElevenLabs (`POST /v1/sound-generation`, `duration_seconds` de 0,5 a 30, prompt curto em inglês, ex. "single soft cute bubble pop UI notification, short, clean, dry"); o plano gratuito vale só para uso pessoal (página lida em 2026-12-05; confira antes de usar). Epidemic Sound é por assinatura. Ambos entram no `CREDITS.md` (regra 6).

## 2. Fluxo em sete passos

Seções citadas na tabela são do `SKILL.md`.

| Passo | Faça | Onde |
|---|---|---|
| 1. Referência | Peça a análise de um vídeo ou print antes de criar; "premium" sem exemplo não vale. | seção 1; folha de contato, seção 5 |
| 2. Quadro de teste | Um quadro parado da cena-chave, comparado com a referência; só depois anime. | seção 6, Rodadas |
| 3. Roteiro com tempo | Tabela: tempo, emoção (uma por cena), câmera, texto, som. Só material real; comentário inventado o público percebe. | regras 2 e 9 |
| 4. Prévia | Anime com os princípios do §1 e renderize um quadro por momento-chave, lado a lado. | seção 5, `--quadros` |
| 5. Render final | Só depois de conferir a prévia; se algo mudar, refaça só o trecho. | seção 5, `--de` e `--ate` |
| 6. Som | Princípios do §1 e a conta da regra 10. | regra 10 |
| 7. Revisão com print | A IA abre os quadros e se corrige antes de mostrar; depois vêm as correções com print. | seção 6; `pedido.md` da skill |

## 3. Prompts

Análise de referência (passo 1):

```text
Segue a referência: <arquivo de vídeo ou print>. Gere a folha de contato, olhe quadro a quadro e diga o que o faz parecer caro: material, luz, câmera, movimento, ritmo e texto. Depois diga o que mudaria no STYLE do meu vídeo. Não gere nada ainda.
```

Direção (passo 4):

```text
Antes de animar, escreva por cena: o que a coisa na tela "pensa", para onde o público olha, por que a câmera se move, o que está em foco e que contraste muda em relação à cena anterior. Use preparação, amassa e estica, sobra e pausa onde o STYLE permitir, e três camadas de profundidade. Movimento sem motivo, tire.
```

Autorrevisão (passo 7), antes de mostrar qualquer quadro:

```text
Renderize os quadros (--quadros), monte a folha de contato e procure: objeto atravessando outro, texto cortado, letras encostando, card sobre a legenda, quadro vazio, tremor, branco estourado e cor diferente da marca ou do STYLE, movimento em velocidade constante. Rode --leitura. Corrija e só depois me mostre.
```

A mensagem de correção (uma por linha, com o que não muda) está no `pedido.md` da skill.

Funciona: vídeo de referência e print com seta; um pedido por linha; dizer o que não muda; prévia barata antes do render; material real. Não funciona: "não gostei", "refaz", dez ideias numa frase; "premium" ou "mais bonito" sem exemplo; aceitar a primeira versão; deixar a IA decidir o gosto (ela executa, o olho é seu).

## 4. 3D (Blender)

Esta skill não faz 3D. Estes fatos valem se o vídeo vier de uma cena 3D; a execução fica com as skills `blender-*`. "Lido" nos links abaixo quer dizer que a página abriu; o que sai dela está marcado.

- **Borrão de movimento:** calculado no Cycles. `Shutter` é o tempo em quadros: 1,0 borra o comprimento de um quadro. O guia usa 0,55 a 30 quadros por segundo (escolha do autor). Não vale para câmera ortográfica e as luzes não borram. Borrão sozinho não dá peso: o movimento precisa acelerar e frear.
- **Lente:** 50 mm do começo ao fim (escolha do guia); a câmera chega perto andando, sem zoom. Mudar a distância focal com a câmera andando dá o efeito dolly zoom.
- **Foco:** objeto ou distância de foco na câmera; `F-Stop` menor dá mais desfoque. Foco no rosto, menos desfoque onde há texto.
- **Pelo:** fio fino, denso e penteado na mesma direção; fio grosso e bagunçado vira grama. Dá para criar fios por Python (`bpy.types.Curves`) e, pela sugestão do guia, animar o balanço com Geometry Nodes.
- **Logo de vidro:** use os números exatos do SVG; fundo escuro, borda grossa e luz que aparece só no reflexo. Em fundo liso e claro o vidro parece plástico.
- **Cartões e texto:** dentro da cena 3D, na frente e atrás do personagem; colados por cima do vídeo pronto, o 2D sobre 3D entrega a mistura.
- **Render:** prévia barata antes do Full HD; se algo mudar, refaça só os quadros afetados. No Modal, um quadro por chamada (`starmap`) em GPUs L40S; o exemplo oficial (lido em 2026-12-05) leva uns 3 minutos para 4 s de 1080p a 60 quadros em 10 GPUs. Custo: quadros x segundos por quadro x preço por segundo (lista de 2026-12-05: US$ 0,000553/s na L40S; os 750 quadros a 9 s do guia dão uns US$ 3,7). Render com fundo transparente deixa trocar o fundo sem refazer o 3D.
- **Números do guia (do autor, não conferidos como regra):** 30 quadros por segundo, `Shutter` 0,55, lente de 50 mm, 2,17 milhões de fios, 750 quadros em Full HD, uns 9 s por quadro numa L40S, 128 a 256 amostras com redução de ruído, -14 LUFS, olhos 4 quadros à frente do corpo.

## Ferramentas

O guia monta tudo com código. Para vídeo em HTML, só Playwright e FFmpeg já estão nesta skill (`render.mjs`); o resto vale para 3D e som.

| Ferramenta | Papel no fluxo | Link |
|---|---|---|
| Claude Code (Opus 5.5 no guia) | escreve o código, anima e revisa | https://code.claude.com/docs |
| T3 Code | o app onde se conversa com o agente (código aberto, licença MIT) | https://github.com/pingdotgg/t3code |
| Blender + Cycles | 3D controlado por Python; Cycles é o renderizador | https://docs.blender.org/manual/en/latest/render/cycles/index.html |
| Modal | placas de vídeo na nuvem, pagas por segundo | https://modal.com/docs/examples/blender_video |
| ElevenLabs | efeitos sonoros a partir de texto | https://elevenlabs.io/sound-effects |
| Epidemic Sound | trilha licenciada, por assinatura | https://epidemicsound.com |
| Playwright | HTML vira imagem (cartões e textos) | https://playwright.dev/python |
| FFmpeg | junta quadros e som | https://ffmpeg.org |
| Funnel Display | fonte do guia; licença não lida, confira antes (regra 6) | https://fonts.google.com/specimen/Funnel+Display |

## Links

Todos os links do guia, com o que aconteceu ao abrir (2026-12-05). "(não lido)" = não abriu ou só o título abriu; nada foi tirado dele.

- Exemplo de curta 3D feito só com código, lido; nada copiado, e o repositório não declara licença (só a ideia de a IA medir o que não ouve): https://github.com/awesomeguy2323/keep-warm
- Post de referência visual do guia, no X: https://x.com/ChatGPT/status/2128207254822519192 (não lido), erro 402
- T3 Code, lido: https://github.com/pingdotgg/t3code
- Documentação do Claude Code, só a visão geral: https://code.claude.com/docs
- Baixar o Blender: https://blender.org/download (não lido), erro 403
- Manual do Cycles, lido: https://docs.blender.org/manual/en/latest/render/cycles/index.html
- Fios por Python, lido: https://docs.blender.org/api/current/bpy.types.Curves.html
- Geometry Nodes, só o índice: https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/index.html
- Borrão de movimento no Cycles, lido: https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html
- Câmera e foco no Blender, lido: https://docs.blender.org/manual/en/latest/render/cameras.html
- Blender no Modal, lido: https://modal.com/docs/examples/blender_video
- Preços do Modal, lido: https://modal.com/pricing
- Efeitos sonoros (planos e licença), lido: https://elevenlabs.io/sound-effects
- API de efeitos sonoros, lido: https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert
- Epidemic Sound, lido (só a página inicial): https://epidemicsound.com
- Pixar in a Box, curso grátis segundo o guia; a página não informa preço: https://pixar.com/pixar-in-a-box
- Artigo de Lasseter, 1987, só o resumo: https://history.siggraph.org/learning/principles-of-traditional-animation-applied-to-3d-computer-animation-by-lasseter/ (texto completo não lido)
- Os 12 princípios, lido: https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
- Fonte Funnel Display: https://fonts.google.com/specimen/Funnel+Display (não lido), só o título abriu
- Playwright, só a página inicial: https://playwright.dev/python
- FFmpeg, só a página inicial: https://ffmpeg.org
- Promoção no fim do guia: https://dougbot.app (não lido), só o título abriu

## Fontes

Guia público em português sobre um curta 3D feito com código, colado em 2026-12-05, sem URL; provavelmente o artigo já citado no `SKILL.md`, mas não verifiquei. Os fatos da §4 vêm das páginas "lido" acima; os princípios, do guia e da página dos 12 princípios.
