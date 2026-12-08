# Template: Retrô 3D

Use este template junto com a Máquina de Reels (versão 1.1 ou mais nova).
Pedido: "Edita esse vídeo usando o template Retrô 3D." Ou só o atalho `/retro3d`.

## Formato
9:16, 30 fps. 100% animação em 3D (three.js): a IA usa só a sua voz, você não aparece. Funciona com áudio, com roteiro ou só com uma ideia.
Antes de aplicar o estilo, corte as pausas, os erros e as repetições da fala.

## A ideia do estilo
Cutscene de videogame dos anos 2000: 3D low-poly, texturas pequenas, luz simples, render em baixa resolução ampliado, cores de 15 bits.

## Tela
- **Low-poly de propósito:** caixas, cilindros de 5–8 lados, extrusões; materiais Lambert com `flatShading`; texturas de 16–64 px (fachada com janelas, rosto pintado 16×16).
- **Render pequeno:** WebGL em **270×480** (1/4 da saída) com `antialias:false`, depois cor de 15 bits (passos de 8 com pontilhado Bayer leve) e ampliação **bilinear** (suave) pra 1080×1920.
- Luz ambiente forte + 1 direcional, sombra "pintada" (disco escuro no chão), névoa só quando o lugar pede.
- **O lugar da história,** não sempre praça vazia ao entardecer: rua, quarto, escritório, escola…
- Personagem com roupa, cabelo e props que o identificam e que **são os mesmos em todos os planos.**

## Animações
Linguagem de cutscene: planos com cortes secos (aberto → sobre o ombro → acompanhando), andar meio mecânico, cabeça virando, câmera empurrando devagar, partículas simples.
- Cada ação acontece no tempo exato da palavra que você fala; nada de tela parada.
- O assunto, os objetos e a história vêm da sua fala: a IA desenha o que você cita, nunca uma cena genérica.

## Texto
Legenda palavra por palavra na faixa de baixo da tela (fonte Inter), com uma palavra-chave destacada por frase. Nada importante fica atrás da legenda.

## Som
Sem música. Só efeitos sonoros: thud nos passos, blip em cada legenda nova, cut nos cortes de plano, ding no fim. Discreto.

## Fica de fora
Plástico brilhante high-poly; pixel art (não é sprite); textura com ruído escondendo o objeto; personagem diferente entre planos; câmera dentro de objeto. E também: roxo, logo/marca/nome de outro criador, quadro parado > 0,6 s, coisa fora da área segura.
