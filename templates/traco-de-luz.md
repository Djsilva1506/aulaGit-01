# Template: Traço de Luz

Use este template junto com a Máquina de Reels (versão 1.1 ou mais nova).
Pedido: "Edita esse vídeo usando o template Traço de Luz." Ou só o atalho `/glowsketch`.

## Formato
9:16, 30 fps. 100% animação em 2D (SVG/Canvas): a IA usa só a sua voz, você não aparece. Funciona com áudio, com roteiro ou só com uma ideia.
Antes de aplicar o estilo, corte as pausas, os erros e as repetições da fala.

## A ideia do estilo
Fundo quase preto e o assunto desenhado com linhas pontilhadas luminosas, como um esboço de luz; um único destaque dourado mostra o que importa.

## Tela
- **Fundo** `#07070a` (quase preto, sem roxo).
- **Contornos pontilhados:** traço de pontos redondos (`stroke-dasharray` "0.1 11", ~5–6 px) com uma linha-guia contínua fininha embaixo (~metade da opacidade) e um brilho borrado separado (blur ~5).
- **Volume com pontilhado:** o interior ganha pontinhos esparsos (stippling) só onde há forma; varie a espessura e a densidade pra separar o principal do secundário.
- **Dourado só no foco:** `#ffc85a` com brilho radial, no caminho/objeto que a fala destaca. O resto fica em branco-acinzentado.
- Objetos reconhecíveis pelo contorno (perfil de cabeça, motor, prédio, molécula), nunca bolinhas anônimas nem "orbe dourado" genérico.

## Animações
Contorno se traçando devagar (máscara que revela os pontos), pulsos de luz correndo pelas linhas, anel que se abre só nos momentos-chave, deriva lenta de câmera (parallax).
- Cada ação acontece no tempo exato da palavra que você fala; nada de tela parada.
- O assunto, os objetos e a história vêm da sua fala: a IA desenha o que você cita, nunca uma cena genérica.

## Texto
Legenda palavra por palavra na faixa de baixo da tela (fonte Inter), com uma palavra-chave destacada por frase. Nada importante fica atrás da legenda.

## Som
Sem música. Só efeitos sonoros: shimmer quando o dourado acende, blip/tick discretos nos pulsos, riser curto antes da revelação.

## Fica de fora
Neon de tubo liso (tem que ser pontilhado); roxo; brilho estourado; tudo dourado; orbe decorativo que não mostra o assunto. E também: roxo, logo/marca/nome de outro criador, quadro parado > 0,6 s, coisa fora da área segura.
