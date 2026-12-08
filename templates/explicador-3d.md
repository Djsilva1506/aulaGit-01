# Template: Explicador 3D

Use este template junto com a Máquina de Reels (versão 1.1 ou mais nova).
Pedido: "Edita esse vídeo usando o template Explicador 3D." Ou só o atalho `/explicador3d`.

## Formato
9:16, 30 fps. 100% animação em 3D (three.js): a IA usa só a sua voz, você não aparece. Funciona com áudio, com roteiro ou só com uma ideia.
Antes de aplicar o estilo, corte as pausas, os erros e as repetições da fala.

## A ideia do estilo
Explicador 3D arredondado e didático: objetos macios tipo vinil/massinha, luz suave, cortes que mostram como a coisa funciona por dentro.

## Tela
- **3D macio e legível:** formas arredondadas mas reconhecíveis (o avião é avião, o coração é coração), `MeshPhysicalMaterial` com rugosidade ~0,42 e clearcoat ~0,35, ambiente fosco, sombras largas, luz principal levemente quente.
- **Demonstração:** plano aberto da ação → close no mecanismo (corte, seta, fluxo, partículas) → recompensa. O detalhe na tela é o que a fala explica.
- Setas e rótulos no espaço 3D quando ajudam (ar, força, calor), com texto grande.
- Lugar pela história (céu, laboratório, corpo humano, cozinha), mais limpo e gráfico que o Cinema 3D.

## Animações
Cortes suaves entre plano 3/4 e detalhe, leve câmera na mão, objeto animado com propósito (asa inclinando, fluxo passando), partículas só quando há ação.
- Cada ação acontece no tempo exato da palavra que você fala; nada de tela parada.
- O assunto, os objetos e a história vêm da sua fala: a IA desenha o que você cita, nunca uma cena genérica.

## Texto
Legenda palavra por palavra na faixa de baixo da tela (fonte Inter), com uma palavra-chave destacada por frase. Nada importante fica atrás da legenda.

## Som
Sem música. Só efeitos sonoros: whoosh de vento/movimento, pop nos rótulos, riser antes da explicação principal, impact leve na conclusão.

## Fica de fora
Bolas genéricas no lugar do objeto; desfoque escondendo a história; proporção impossível; morros genéricos repetidos; legenda tampando o mecanismo. E também: roxo, logo/marca/nome de outro criador, quadro parado > 0,6 s, coisa fora da área segura.
