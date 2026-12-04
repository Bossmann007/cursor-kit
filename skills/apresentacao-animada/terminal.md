# Vídeo de terminal sincronizado com a fala

Para vídeo de execução de programa (trabalho, PBL) em que cada entrada digitada aparece junto da frase que a narra. A tela é HTML com `renderAt(t)` (regra 3 do `SKILL.md`); render e conferência pelas seções 5 e 6.

1. Transcreva a narração com `whisper-cli` (modelo large-v3-turbo, idioma pt, JSON com tokens: `-ojf`; demais opções em `whisper-cli --help`). O tempo por palavra vem dos tokens; ignore os que começam com `[_`. Confira a transcrição contra o texto da fala.
2. Liste as entradas que o narrador anuncia (opção, número, categoria) e ache no JSON a palavra que cada uma cita (a palavra-chave). A digitação começa de 0,7 a 1,5 s depois dela, para o espectador ver a tela esperar, e o Enter cai no fim da entrada.
3. Digite letra a letra com intervalo aleatório de semente fixa (ex.: 0,13 a 0,24 s por letra, pausa antes do Enter); intervalo constante parece robô. Entradas numéricas seguidas pedem 1 a 2 s entre elas: o problema costuma ser o espaço entre entradas, não a tecla. Ritmo novo pedido para uma entrada: mude só ela e confira os quadros dela.
4. Troque o trecho de código no instante em que o narrador cita a função, nunca pelo tamanho do bloco. Mesmo visual (prompt, janela, fonte) em todas as partes, abertura e código incluídos; sem imagem congelada.
5. Renderize em 30 fps (`--w 1920 --h 1080` para combinar com as partes da Entrega), aplique ao áudio original só o `loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000` da seção 4 do `SKILL.md`, sem `afade`, e concatene com as outras partes.

Não grave a tela real do usuário para simular digitação: pausas e erros destoam e a captura pode mudar a fonte e a janela dele. A primeira sincronia costuma adiantar a tela de 1 a 2 s: não confie nela. Conferência (além da seção 6), a partir da palavra-chave de cada entrada: no instante do token a entrada ainda não aparece (a anterior já terminou); 2 s depois ela está sendo digitada ou pronta; `ffmpeg -af volumedetect` por trecho mantém o volume uniforme; a duração cabe no limite pedido.
