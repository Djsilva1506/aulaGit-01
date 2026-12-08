# Template: Desenho

Use este template junto com a Máquina de Reels.
Pedido: "Edita esse vídeo usando o template Desenho."

## Formato
9:16, 30 fps. Funciona com áudio, com roteiro ou só com uma ideia. Se você mandar um vídeo gravado, a IA usa só a sua voz: a tela é 100% animação, você não aparece.
Antes de aplicar o estilo, corte as pausas, os erros e as repetições da fala.

## A ideia do estilo
Bonecos 3D brancos num palco preto contam a sua mensagem como uma pequena história:
- **Comparação:** dois bonecos começam do mesmo ponto e fazem escolhas diferentes (ex.: ESPECTADOR no sofá × CRIADOR gravando).
- **O tempo passa:** a repetição aparece na tela (posts empilhando, dias passando, tijolos subindo).
- **Revelação:** a virada que ninguém vê ("todo mundo viu o viral, ninguém viu os 86 antes").
- **Imagem final:** a cena que fica na cabeça de quem assistiu.
Antes de animar, a IA mostra a comparação, a revelação e as frases do topo e espera a sua aprovação.

## Tela
- **Mundo:** fundo preto total com um chão espelhado brilhante, que reflete os bonecos e some no escuro. Sem paredes e sem céu; só aparece o que a história precisa.
- **Bonecos:** o herói é branco, com cabeça redonda e braços e pernas grossos e arredondados. Os outros são cinza, mais escuros quanto mais longe.
- **Objetos:** 3D realistas e bem iluminados (madeira, papel, metal, tecido): sofá, celular, tripé com ring light, pilha de papéis, escada, mesa, calendário, bandeira. Tons neutros.
- **Uma cor só de destaque:** vermelho, usado apenas no que importa (a bandeira, o número, a palavra-chave).
- **Composição:** a cena fica no meio da tela, a frase no topo e a metade de baixo fica escura, só com o reflexo.
- O 3D é feito em código (three.js), com sombra, reflexo e brilho só nas luzes de verdade (ring light, lâmpada, tela do celular).

## Texto
- Fonte pixel (tipo Silkscreen), em CAIXA ALTA e com letras espaçadas.
- **Frase do topo:** centralizada, entra uma linha por vez no início da fala e fica empilhada ("OS DOIS QUERIAM CRESCER." → "SÓ UM APERTOU PUBLICAR."). A palavra-chave fica em vermelho.
- **Rótulos:** em cima de cada boneco (ESPECTADOR / CRIADOR) e números presos aos objetos (POST 87, 1,2 MI DE VIEWS).
- Sem legenda corrida embaixo: a frase do topo é a legenda.
- Nada pequeno: rótulos com pelo menos 24 px, frase do topo entre 38 e 44 px.

## Animações
- Cada ação acontece no tempo exato da palavra: o card cai quando você diz "post", a bandeira sobe na revelação, o contador muda quando o número é dito.
- **Câmera:** corte seco entre plano aberto e plano fechado; sobe acompanhando o que cresce (pilha, escada, torre); aproxima devagar; dá um tranco leve no impacto.
- Os bonecos nunca congelam: respiram, rolam o celular, digitam, andam.
- Passagem de tempo pode usar um fade rápido; o resto é corte seco.

## Som
- **Sem música.** Só efeitos sonoros: o barulho real de cada coisa (passo, toque no celular, papel caindo, bandeira, impacto da revelação, brilho).
- Cada ação visível tem o seu som, mas o mesmo som nunca se repete colado.
- Com voz, os efeitos ficam bem abaixo da fala.
- O volume final fica no padrão do Instagram: −14 LUFS, com pico abaixo de −1 dB.

## Regras gerais
- Movimento contínuo e fluido. Nada de quadro parado.
- Tudo dentro da área segura do Reels: textos entre 220 e 1440 px de altura e com margem lateral de 60 px. Rótulo perto da borda muda de lado.
- A frase do topo e os rótulos nunca ficam em cima de boneco ou objeto.
- Um vermelho só. Sem roxo. Sem cor nos bonecos.
- Sem logos, marcas ou nomes de outros criadores.
- Antes de começar, mostre o plano (tempo de cada trecho e o que aparece) e espere a aprovação.
- No final, salve como reels-final.mp4 e gere uma capa 9:16 com o quadro da revelação e a frase em pixel no topo.
