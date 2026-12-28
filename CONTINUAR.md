# Continuidade de Eclipse Carmesim • VTuber 3D autoral

Este é meu personagem original e meu modelo 3D próprio. Criei este projeto para usar como VTuber. As imagens anexas são as minhas referências de design aprovadas. Você vai trabalhar no modelo que já existe, preservando sua identidade. Não use uma base pronta de outro personagem, não adapte um avatar de terceiros e não substitua a malha por um desenho plano.

## Estado em 28 de dezembro de 2026

A revisão 0.3 mantém as duas formas aprovadas em conceito. Falta a avaliação visual do modelo atualizado pelo autor. Para continuar, use os arquivos da versão 0.3 neste pacote e preserve uma cópia antes de editar. Consulte [README.md](README.md), [TESTES-03.md](TESTES-03.md) e [Comparacao-v03.png](Comparacao-v03.png). Os parágrafos seguintes registram o pedido original de passagem da 0.2 para a 0.3.

## Acesso e ponto de partida

Trabalhe exclusivamente no [repositório privado DanAaz1/eclipse-carmesim](https://github.com/DanAaz1/eclipse-carmesim). Nunca mexa nos meus outros projetos. A revisão de referência é [e353625](https://github.com/DanAaz1/eclipse-carmesim/commit/e3536258c40580bbb570ddf5a907be228e72e7a6). Confira a main atual e preserve qualquer trabalho posterior. Se o conector estiver em outra conta ou o GitHub estiver indisponível, abra o pacote Eclipse-Projeto.zip que estou enviando. Crie uma branch de trabalho e mantenha uma cópia da versão 0.2.

Leia DIRECAO.md e README.md. Abra Eclipse.blend no Blender 4.3 ou posterior compatível e extraia Eclipse.vrm de Modelo-3D.zip. Caso o arquivo do Blender não esteja na árvore do repositório, procure nos anexos da versão ou no pacote completo. Como alternativa, execute blender -b --python-exit-code 1 -P blender.py com o VRM na raiz. Não sobrescreva ajustes manuais no Blender ao regenerar a malha.

## Referências que definem a aparência

- **Retratos.png** é a referência principal para rosto, olhar, cabelo, pescoço e transformação.
- **Vistas.png** define as proporções de frente, perfil e costas, as botas e o caimento do sobretudo.
- **Expressoes.png** orienta as expressões, as presas, os chifres e a progressão das marcas.
- Rosto-v02.png e Corpo-v02.png são renders do modelo atual. Movimento.gif mostra um teste anterior à última correção da pele. Use as ilustrações aprovadas como alvo. Ainda não aprovei o resultado 3D final.

## Próxima missão • fidelidade do rosto

Minha prioridade é a qualidade visual em close durante uma live. Compare o modelo com a ilustração na mesma escala, nos dois estados e de vários ângulos. Faça as melhorias na geometria, nos materiais e no rig. Entregue uma versão que eu consiga abrir e girar.

1. Unifique a pele da cabeça, orelhas e pescoço. Na primeira versão o pescoço parecia ter outra cor. A versão 0.2 já recebeu uma correção. Verifique as laterais, a nuca e a junção da mandíbula com a cabeça girando e olhando para cima. Preserve apenas uma sombra localizada sob o queixo. A tatuagem tem luz própria, sem tingir o pescoço inteiro.
2. Refine o rosto de um homem de 22 anos. Quero uma expressão naturalmente séria, descontraída e misteriosa. Refaça o que for necessário nas pálpebras, cílios, sobrancelhas, maçãs, nariz, boca, mandíbula e queixo. Preserve a pinta abaixo do olho esquerdo, íris carmesim com pupilas de losango e pequenas presas. Evite olhos arregalados em repouso, boca rígida, pele plástica e aspecto de boneco. Confira se as íris ficam dentro das pálpebras ao olhar para os lados, sorrir e piscar.
3. Corrija a cabeça chapada de perfil, com volume natural no crânio, topo e nuca. Modele mechas brancas finas e assimétricas, com pontas pretas bem distribuídas, sem blocos arredondados ou fios atravessando o rosto. A franja, as laterais e a nuca devem responder de forma independente quando eu virar e parar a cabeça. Ajuste inércia, amortecimento e colisões.
4. Na transformação, os dois chifres negros devem nascer do crânio na região das têmporas. Mostre a raiz entre as mechas e faça o cabelo se afastar à medida que crescem. Os aros prateados acompanham os chifres. Verifique a posição a 0%, 25%, 50%, 75% e 100%, inclusive de perfil. Preserve as escleras negras, íris luminosas, presas maiores, marcas que sobem do pescoço, fumaça escura e partículas vermelhas.
5. Preserve o físico atlético e esbelto. Melhore ombros, peito, cintura e caimento do sobretudo. Mãos naturais com polegares bem implantados, dedos articulados, unhas pretas, anéis e postura de repouso relaxada. As botas precisam ser mais finas e proporcionais. Diferencie pele, cabelo, tecido, malha canelada, couro e prata. Preserve os brincos de cruz, correntes e emblema do eclipse partido.
6. Confira o peso da malha e o desempenho em tempo real. Preserve o detalhe do rosto e a silhueta durante a otimização. Não remova os controles necessários para animar as duas formas.

## Parte técnica a preservar e validar

A versão 0.2 contém um VRM 1.0 com 80 ossos totais, 52 humanoides, 18 expressões e 14 cadeias de molas. Há um gerador em escultura.py, materiais.py e exportar.py, uma cena produzida por blender.py e um painel Three.js em palco.js e estudio.js. A captura usa MediaPipe em captura.js. voz.js e grave.js cuidam de áudio. estudio.go serve o painel local. compilar.py empacota o executável. Leia os arquivos antes de editar. Se escolher edição manual, documente como sincronizar o Blender e o VRM distribuído com a fonte.

Preserve piscadas independentes, olhar, sobrancelhas, sorrisos, fala e lábios, inclinação, rotação, aproximação, calibração e sensibilidade. Mantenha captura de duas mãos e dedos, gestos, transformação por tecla e frase treinada, voz demoníaca com intensidade, respiração e movimentos secundários. Preserve seleção de câmera e microfone, DroidCam, fundos transparente, chroma e imagem local, tela cheia e saída para OBS. Processamento local, sem gravar câmera, áudio ou imagens do usuário sem minha autorização. Não inclua chaves nem serviços de voz em nuvem.

A versão anterior abriu o VRM e as texturas, renderizou as duas formas no Blender, testou controles e iniciou MediaPipe e áudio com dispositivos simulados no Linux. O executável foi compilado para Windows x64. Ainda é preciso validar desempenho, captura real do rosto e das mãos, voz, DroidCam e OBS Studio em Windows. Não apresente um teste simulado como homologação real.

## Entrega da próxima revisão

Comece pela melhoria do rosto e do pescoço. Mostre uma comparação da arte com renders reais do modelo, de frente, três quartos e perfil, nas duas formas. Inclua uma prévia interativa HTML que abra localmente e um GIF curto da cabeça virando, parando e se transformando. O GIF no chat já falhou, então entregue também os links dos arquivos no GitHub. Não use outra ilustração para representar o resultado 3D.

Entregue .blend editável, .vrm atualizado, código-fonte, versão Windows para teste, lista dos testes realmente executados, limitações e commit de referência. Preserve a versão anterior até eu avaliar o novo visual.

