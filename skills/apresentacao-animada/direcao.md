# Direção: como o vídeo se move e conta a história

Leia ao dirigir cenas (regras 8 a 10 do `SKILL.md`) ou ao escrever o pedido de direção. A lista curta de conferência está na regra 8; aqui ficam o porquê e como fazer em HTML. O que o `STYLE` e a lista "evitar" proíbem (explosão, elástico em tudo, `câmera: parada`) vale mais que qualquer item daqui.

## 1. Princípios

Contraste é o que dá efeito: uma pausa antes do impacto, o vazio antes do caos. Se tudo se move ao mesmo tempo, nada chama atenção.

**Atuação: primeiro o pensamento, depois o movimento.**
- Olhar antes do corpo: o foco ou o cursor chega primeiro e o resto vem depois (o guia usa 4 quadros; ponto de partida, ajuste na prévia).
- Preparação: um recuo curto no sentido contrário antes do movimento grande.
- Amassa e estica: `scaleX` e `scaleY` em sentidos opostos, só em coisa com peso (pulo, batida).
- Sobra e acomoda: passa do ponto, volta e para, como mola. A curva com sobra entra nomeada no `STYLE`.
- Pausa: depois da explosão, quase parado; a pausa dá força ao impacto.

**Composição: uma ideia por quadro.**
- Um destaque forte por cena; cor de destaque em um elemento só.
- Silhueta clara: o elemento principal se reconhece pelo contorno, também na miniatura da folha de contato.
- Espaço vazio no começo faz o acúmulo parecer grande.
- Três camadas (frente, meio, fundo); a câmera as move em velocidades diferentes para dar profundidade.

**Câmera: cada movimento tem um motivo.** Em HTML a câmera é uma transformação (`translate`, `scale`) no contêiner da cena.

| Movimento | Motivo |
|---|---|
| Começar colado e recuar | curiosidade |
| Girar devagar em volta | profundidade |
| Aproximar aos poucos | pressão |
| Avançar rápido | impacto |
| Chicote na troca de cena | energia |
| Abrir o quadro | revelação |

Movimento sem motivo sai (regra 8). O render grava quadros nítidos, sem borrão de movimento: no chicote, um `filter: blur` curto proporcional à velocidade imita o borrão; confira o quadro.

**Foco guia o olho.** O que está longe do ponto de interesse desfoca de leve; texto para ler fica sempre nítido.

**Ritmo e cor.** Calma, acúmulo, caos, silêncio, impacto, respiro. A cor acompanha (exemplo do guia: fundo claro, branco na virada, quase preto no fim).

**Som.**
- O pico da música cai no impacto da tela e a trilha termina numa batida junto do último elemento (conta e `ffmpeg` na regra 10).
- Um som curto por ação (cartão, pulo, texto). Volume final -14 LUFS.
- A IA não ouve. Confira com medidor (`-af ebur128`) e espectrograma; quem decide o gosto é você.
- Efeito sonoro sem conta: síntese (`ffmpeg -f lavfi`, NumPy). Com conta: API de efeitos da ElevenLabs (`POST /v1/sound-generation`, `duration_seconds` de 0,5 a 30, prompt curto em inglês, ex. "single soft cute bubble pop UI notification, short, clean, dry"); plano gratuito é só uso pessoal. Epidemic Sound é assinatura. Os dois entram no `CREDITS.md` (regra 6).

## 2. Fluxo em sete passos

| Passo | Faça | Onde |
|---|---|---|
| 1. Referência | Mande um vídeo ou print e peça a análise; "premium" sem exemplo não vale. Ainda não crie nada. | seção 1 e folha de contato (seção 5) |
| 2. Quadro de teste | Um quadro parado da cena-chave, comparado com a referência; só depois anime. | seção 6, Rodadas |
| 3. Roteiro com tempo | Tabela: tempo, emoção (uma por cena), câmera, texto, som. Só material real (regra 2); comentário inventado o público percebe. | regra 9 |
| 4. Prévia | Anime com as regras do passo 1; renderize só um quadro por momento-chave, lado a lado. | seção 5, `--quadros` |
| 5. Render final | Só depois de conferir a prévia; se algo mudar, refaça só o trecho (`--de`, `--ate`). | seção 5 |
| 6. Som | Regras acima e regra 10. | regra 10 |
| 7. Revisão com print | A IA abre os quadros e se corrige antes de mostrar; depois você manda correção com print. | seção 6 e `pedido.md` |

## 3. Prompts

Análise de referência (passo 1):

```text
Baixe este vídeo: <link>. Veja quadro a quadro e me diga o que faz ele parecer caro: material, luz, câmera, movimento, ritmo e texto. Depois diga como fazer isso no meu vídeo. Ainda não crie nada.
```

Direção por cena (passo 4):

```text
Dirija esta cena como um curta de animação. Para cada cena diga: o que o personagem pensa, para onde o público olha, por que a câmera se move, o que está em foco e qual contraste muda em relação à cena anterior. Use preparação, amassa e estica, sobra e pausa onde o STYLE permitir. Três camadas de profundidade. Se um movimento não tiver motivo, tire.
```

Autorrevisão da IA (passo 7):

```text
Antes de me entregar, abra os quadros e procure: objeto atravessando outro, texto cortado, letras encostando, quadro vazio, tremor, branco estourado e cor diferente da marca. Corrija e só depois me mostre.
```

A mensagem de correção (uma por linha, com o que não muda) está em `pedido.md`.

## 4. 3D (Blender)

Esta skill não faz 3D. Estes são os fatos que valem se o vídeo vier de uma cena 3D; a execução fica com as skills `blender-*`.

- **Borrão de movimento:** calculado no Cycles. `Shutter` é o tempo em quadros: 1,0 borra o comprimento de um quadro. O guia usa 0,55 a 30 quadros por segundo (escolha do autor). Não vale para câmera ortográfica e as luzes não borram. Borrão sozinho não dá peso: o movimento precisa acelerar e frear.
- **Lente:** 50 mm do começo ao fim (escolha do guia); a câmera chega perto andando, sem zoom. Mudar a distância focal com a câmera andando dá o efeito dolly zoom.
- **Foco:** objeto ou distância de foco na câmera; `F-Stop` menor dá mais desfoque. Foco no rosto, desfoque menor onde há texto.
- **Pelo:** fio fino, denso e penteado na mesma direção; fio grosso e bagunçado vira grama. Dá para criar fios por Python (`bpy.types.Curves`) e, pela sugestão do guia, animar o balanço com Geometry Nodes.
- **Logo de vidro:** use os números exatos do SVG; fundo escuro, borda grossa e luz que aparece só no reflexo. Em fundo liso e claro o vidro parece plástico.
- **Cartões e texto:** dentro da cena 3D, na frente e atrás do personagem; colados por cima do vídeo pronto, o 2D sobre 3D entrega a mistura.
- **Render:** prévia barata antes do Full HD. No Modal, um quadro por chamada (`starmap`) em GPUs L40S; o exemplo oficial leva uns 3 minutos para 4 s de 1080p a 60 quadros em 10 GPUs. Custo: quadros x segundos por quadro x preço por segundo (lista de 2026-12-05: US$ 0,000553/s na L40S; os 750 quadros a 9 s do guia dão uns US$ 3,7). Render com fundo transparente deixa trocar o fundo sem refazer o 3D.
- **Números do guia (do autor, não conferidos):** 2,17 milhões de fios, 128 a 256 amostras com redução de ruído.

## Fontes

- Guia público em português sobre um curta 3D feito com código, colado em 2026-12-05, sem URL (provavelmente o artigo já citado no `SKILL.md`; não verifiquei). O post de referência dele, no X, não abriu (402); seu conteúdo não foi usado.
- Os 12 princípios: https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation. Artigo de Lasseter, 1987: só o resumo abriu (https://history.siggraph.org/learning/principles-of-traditional-animation-applied-to-3d-computer-animation-by-lasseter/); o texto completo não foi lido.
- Cycles, borrão de movimento: https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html
- Câmeras e foco: https://docs.blender.org/manual/en/latest/render/cameras.html
- Fios por Python: https://docs.blender.org/api/current/bpy.types.Curves.html
- Blender no Modal: https://modal.com/docs/examples/blender_video e preços: https://modal.com/pricing
- API de efeitos sonoros: https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert
- Exemplo de curta feito só com código (lido, nada copiado; o repositório não declara licença): https://github.com/awesomeguy2323/keep-warm
