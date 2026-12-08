# Template: Animação Premium

Use este template junto com a Máquina de Reels (versão 1.1 ou mais nova).
Pedido: "Edita esse vídeo usando o template Animação Premium."

## Formato
9:16, 24 fps. 100% animação em 2D (Canvas): a IA usa só a sua voz, você não aparece. Funciona com áudio, com roteiro ou só com uma ideia.
Antes de aplicar o estilo, corte as pausas, os erros e as repetições da fala.

## A ideia do estilo
Ilustração de livro premium, desenhada nos mínimos detalhes, no nível "polish" (acabamento final): cada objeto tem volume de verdade, brilho, sombra e textura, como uma ilustração de estúdio, mas tudo feito em código, quadro a quadro.

## Tela
- **Toda superfície com acabamento completo, nessa ordem:** cor base → degradê de volume (luz vindo de cima à esquerda: tom claro, médio e escuro) → hachura fina só no lado da sombra → brilho especular (uma elipse branca suave) → luz de borda quente no lado oposto → contorno de tinta escura (#1E1612, 3–5 px, cantos arredondados) → sombra de contato suave no chão. Cor chapada sem volume = inacabado.
- **Materiais reais:** vidro (degradê radial claro, reflexo curvo branco, borda brilhante), metal (faixas de degradê claro-escuro, como rosca de lâmpada), madeira (degradê + veios ondulados + nós), couro (degradê, poros, costura tracejada clara, botão de pressão de metal), papel kraft, cerâmica com reflexo, planta com nervura clara nas folhas, cortiça com grãos.
- **Pessoas detalhadas:** cabeça com degradê de pele, orelhas, nariz, sobrancelha, olhos com ponto de brilho que piscam, bochecha rosada; cabelos variados (curto, comprido, coque, cacheado) com reflexo; roupa com costura, gola e cordão de moletom. Multidão em fileiras com perspectiva.
- **Mostre o lugar:** parede com papel listrado e faixas de luz entrando na diagonal, quadro de cortiça com post-its (cantinho dobrado, alfinete brilhante), mesa de madeira com caderno, lápis, caneca com vapor e planta. Fundo, meio e primeiro plano. O objeto principal ocupa pelo menos metade da largura.
- Paleta viva e limpa (azul-claro, madeira, amarelo de luz, verde, vermelho, laranja), escolhida pelo assunto. Nunca roxo.
- Área segura: nada importante acima de y 220 nem abaixo de y 1420 (1080×1920).

## Animações
- Objetos entram com escala e exagero que assenta (overshoot), sem tremer depois de parados.
- **Câmera que anda pelo mundo:** recua pra revelar (a lâmpada vira o topo de uma plateia), desce pra próxima cena (a mesa com a carteira), aproxima no detalhe. Movimentos suaves com aceleração e freio.
- Física de desenho animado: antecipação, pulo em arco, carimbo com tremor, elástico que puxa de volta, moeda girando com reflexo.
- Efeitos: raios de luz em volta do que acende, anel que se expande, faíscas, corações subindo, linhas de velocidade.
- Cada ação acontece no tempo exato da palavra que você fala; nada de tela parada mais de 0,5 s.
- O assunto, os objetos e a história vêm da sua fala: a IA desenha o que você cita, literalmente, nunca uma cena genérica.

## Texto
Legenda compacta numa pílula escura de vidro (preta 86%, borda clara fina, sombra suave), texto **branco** (Inter Tight 800, ~56 px), palavra por palavra entrando de baixo com fade; a pílula cresce junto com as palavras. A palavra falada agora fica 100% branca, as anteriores um pouco mais apagadas. Sem cor na legenda. O nome do assunto aparece no fim digitado grande, com cursor e um sublinhado.

## Som
Sem música. Efeitos poucos e bem abaixo da voz, no quadro do contato (~0,03 s antes): pop quando algo surge, chime quando acende, thump no carimbo, boing no elástico, click quando fecha, whoosh na câmera. Volume final −14 LUFS.

## Fica de fora
Vetor liso sem volume; cor chapada; contorno de espessura irregular; personagem bolha; fundo vazio; legenda colorida ou grande demais. E também: roxo, logo/marca/nome de outro criador, quadro parado > 0,6 s, coisa fora da área segura.
