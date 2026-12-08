# Template: Pixel Art Animado

Use este template junto com a Máquina de Reels (versão 1.1 ou mais nova).
Pedido: "Edita esse vídeo usando o template Pixel Art Animado." Ou só o atalho `/pixelart`.

## Formato
9:16, 30 fps. 100% animação em 2D (SVG/Canvas): a IA usa só a sua voz, você não aparece. Funciona com áudio, com roteiro ou só com uma ideia.
Antes de aplicar o estilo, corte as pausas, os erros e as repetições da fala.

## A ideia do estilo
Cena de jogo 16-bit desenhada pixel por pixel: cenário em camadas, personagens com silhueta clara, luz e pontilhado de verdade (não é filtro).

## Tela
- **Pixel de verdade:** desenhe num canvas pequeno (9:16 = **180×320**) e amplie **6×** sem suavizar (`imageSmoothingEnabled=false`, `image-rendering:pixelated`). Tudo em coordenadas inteiras.
- **Cada coisa com silhueta e 3–5 tons**, contorno de 1 pixel lógico quando ajuda. Paleta curta tirada da história (amanhecer, cidade, escritório…), não sempre pôr do sol roxo.
- **Transição de tons com pontilhado Bayer 4×4** fixo (céu, luz), nunca degradê liso.
- Cenário em camadas (fundo, prédios, rua, primeiro plano) com parallax; gente com roupa, pose e props que a identificam.
- Mundo pode ser maior que a tela (ex.: 380 px de largura) pra câmera passear.

## Animações
Movimento em passos de pixel (em "dois": muda a cada 2 quadros), fumaça/vapor e brilhos de 1–2 pixels, câmera em panorâmica pixel a pixel, tremida de 1–2 pixels no impacto.
- Cada ação acontece no tempo exato da palavra que você fala; nada de tela parada.
- O assunto, os objetos e a história vêm da sua fala: a IA desenha o que você cita, nunca uma cena genérica.

## Texto
Legenda palavra por palavra na faixa de baixo da tela (fonte Silkscreen), com uma palavra-chave destacada por frase. Nada importante fica atrás da legenda.

## Som
Sem música. Só efeitos sonoros: blip em balão/caixa, coin em conquista, notif em sino/porta, thud em passo; tudo 8-bit e baixo.

## Fica de fora
Borrado/reamostrado; meio pixel; degradê liso; HUD de jogo sem motivo; personagem pequeno demais pra reconhecer. E também: roxo, logo/marca/nome de outro criador, quadro parado > 0,6 s, coisa fora da área segura.
