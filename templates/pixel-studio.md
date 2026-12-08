# Template: Pixel Studio

Use este template junto com a Máquina de Reels (versão 1.1 ou mais nova).
Pedido: "Edita esse vídeo usando o template Pixel Studio."

## Formato
9:16, 30 fps. 100% animação em 2D (Canvas): a IA usa só a sua voz, você não aparece. Funciona com áudio, com roteiro ou só com uma ideia.
Antes de aplicar o estilo, corte as pausas, os erros e as repetições da fala.

## A ideia do estilo
Pixel art de verdade, colorida, como um joguinho indie de console: um quartinho, uma cidade ou uma fase inteira desenhada numa tela minúscula, cheia de detalhe e cor, com uma paleta fechada em rampas. Cada frase vira um evento na cena (algo cai, acende, pula, abre, explode em faíscas).

## Tela
- **Tela pequena de verdade:** desenhe num buffer de **180×320** e amplie **6×** sem suavizar (`imageSmoothingEnabled=false`). Só pixel inteiro: retângulo, linha, círculo, polígono e sprite. Nada de caminho suave, degradê, sombra de CSS ou rotação suavizada.
- **Paleta indexada e colorida (até ~28 cores em rampas de 2–8 tons):** o desenho guarda o número da cor, nunca a cor em si. Uma rampa de estrutura do escuro ao claro (parede, sombras, metal) e rampas vivas por material: madeira, verde de planta, ciano de tela, amarelo de luz, coral/vermelho, céu (pôr do sol laranja-rosa, noite azul). Cada personagem/objeto-chave com a sua cor viva e o tom de sombra dela. Escurecer = descer um tom dentro da mesma rampa. Nunca roxo, nunca tudo de uma cor só.
- **Transparência = pontilhado Bayer 4×4:** fumaça, brilho, sombra no chão, luz de tela, escurecer o quarto e o fade final são feitos ligando e desligando pixels. Nunca opacidade.
- **Volume com luz:** objetos redondos sombreados como bola iluminada (lua, cabeça, fruta), colunas como cilindro (pé de mesa, perna, caneca), contorno escuro de 1 px nos personagens. O herói é o que tem mais contraste na tela.
- **Cena cheia e detalhada, não slide:** parede com papel listrado, janela com céu em degradê pontilhado e cidade com janelas acesas, prateleira com livros coloridos, planta, caneca com vapor, mesa de madeira com veios e puxador dourado, tapete. Um objeto grande no centro (monitor, prédio, máquina) ocupando a largura. Nada boiando num fundo vazio.
- Um HUD de jogo no canto de cima (contador, nível, tempo) que muda com a fala.
- Área segura: nada importante acima de y 37 nem abaixo de y 237 no buffer; laterais de 10 px.

## Animações
- O desenho anda em **degraus de 12 quadros por segundo** (arredonde o tempo pra 1/12 s), mesmo com o vídeo em 30 fps: é isso que dá a cara de jogo.
- Física simples e certa: personagem salta em arco e pousa no chão, coisa cai e quica, faíscas saem e caem com gravidade. Tudo calculado só a partir do tempo (mesmo quadro = mesma imagem).
- Pós-efeitos curtos de jogo: tremor de 1–3 px no impacto, flash pontilhado de até 0,2 s (nunca a tela chapada de uma cor), glitch de linhas na troca de tela.
- Estrutura que segura: número no HUD → mudança pequena que cresce → virada (flash, tremor) → resultado → título digitado letra por letra.
- Cada ação acontece no tempo exato da palavra que você fala; nada de tela parada mais de 0,4 s.
- O assunto, os objetos e a história vêm da sua fala: a IA desenha o que você cita, nunca uma cena genérica.

## Texto
Legenda palavra por palavra em fonte pixel de 3×5 (ampliada 2×, com acentos), dentro da cena, numa tarja escura pontilhada na parte de baixo (y 213–234 do buffer). Uma ou duas palavras-chave por frase na cor de destaque. Títulos e telas dentro da cena usam a mesma fonte.

## Som
Sem música (ou uma trilha chiptune bem baixa, se você pedir). Efeitos 8-bit poucos e bem abaixo da voz, cada um no quadro do evento (~0,03 s antes): blip em pulo, chime em conquista, tick em contagem, thump no impacto, whoosh na troca de tela. Volume final −14 LUFS.

## Fica de fora
Filtro de pixelizar por cima de imagem normal; degradê ou transparência de verdade; cor fora da paleta; texto em fonte comum; tela chapada piscando; personagem sem contorno. E também: roxo, logo/marca/nome de outro criador, quadro parado > 0,6 s, coisa fora da área segura.
