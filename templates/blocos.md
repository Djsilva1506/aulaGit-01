# Template: Blocos de Montar

Use este template junto com a Máquina de Reels (versão 1.1 ou mais nova).
Pedido: "Edita esse vídeo usando o template Blocos de Montar." Ou só o atalho `/blocos`.

## Formato
9:16, 30 fps. 100% animação em 3D (three.js): a IA usa só a sua voz, você não aparece. Funciona com áudio, com roteiro ou só com uma ideia.
Antes de aplicar o estilo, corte as pausas, os erros e as repetições da fala.

## A ideia do estilo
Tudo montado com blocos de brinquedo de plástico: peças com pinos, encaixes e brilho de plástico injetado, montando a história bloco por bloco.

## Tela
- **Peças de verdade:** pino a cada 1 unidade, tijolo com 1,2 de altura, placa com 0,4; pinos cilíndricos (raio ~0,3, altura ~0,18); cantos levemente arredondados e frestinhas entre as peças.
- **Plástico injetado:** `MeshPhysicalMaterial` com rugosidade ~0,28 e clearcoat ~0,6, ambiente de estúdio (PMREM), luz suave. Cores de brinquedo adaptadas ao assunto.
- **Tudo é feito de blocos:** cenário, objetos, até fumaça e efeitos (peças translúcidas). Nada de malha lisa com "adesivo" de pino.
- Bonecos originais feitos de blocos (cor, roupa, cabelo/capacete) — nunca cópia de bonequinho de marca, sem logos.
- Pinos repetidos com `InstancedMesh` (rápido).

## Animações
Peças caindo e encaixando com quique leve, montagem em poucas ondas, pausas tipo stop-motion, câmera girando devagar e abrindo pra mostrar o todo. A montagem é o clímax, não se repete a cada frase.
- Cada ação acontece no tempo exato da palavra que você fala; nada de tela parada.
- O assunto, os objetos e a história vêm da sua fala: a IA desenha o que você cita, nunca uma cena genérica.

## Texto
Legenda palavra por palavra na faixa de baixo da tela (fonte Fredoka), com uma palavra-chave destacada por frase. Nada importante fica atrás da legenda.

## Som
Sem música. Só efeitos sonoros: pop2/stamp no encaixe, coin em detalhe final, shimmer na revelação.

## Fica de fora
Forma lisa sem blocos; pino flutuando; peças atravessando; cópia de boneco de marca; montagem repetida sem motivo. E também: roxo, logo/marca/nome de outro criador, quadro parado > 0,6 s, coisa fora da área segura.
