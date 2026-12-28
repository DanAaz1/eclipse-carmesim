# Eclipse Carmesim 0.3 • 28 de dezembro de 2026

Revisão visual de um VTuber 3D original de DanAaz1. A base local 0.2 está mantida em `main` no commit `3293988`. A revisão foi criada em `revisao/rosto-03`. O arquivo ZIP do projeto foi gerado com `git archive`, que registra o identificador do commit no comentário do ZIP.

## Verificações executadas

| Verificação | Resultado observado |
| --- | --- |
| Validação glTF e testes do projeto | Zero erros e zero avisos no validador. Passaram os testes de rig, modelos faciais, gesto com pontos sintéticos e comparação de padrões sonoros sintéticos. |
| Leitor Three VRM 3.4.1 | Arquivo importado com 52 ossos humanoides, 18 expressões e 14 molas. A expressão Eclipse em 100% levou a chave de crescimento dos chifres a 1. |
| Geometria | 80 ossos no total, 34 objetos e 254.010 triângulos. O VRM inclui a textura facial de 1536 × 1024. |
| Blender 4.3.2 | Reabertura da cena e renderização dos quadros 1 e 76 em Cycles. |
| Estúdio e prévia HTML | Chromium no Linux com WebGL 2 por software. O atalho T, a vista de três quartos, o corpo inteiro e o controle de 0%, 25%, 50%, 75% e 100% responderam. |
| Modelagem em movimento | Inspeção visual de frente, perfil, três quartos, costas, piscadas, virada e transformação. No teste de giro de 0,65 rad em 18 quadros a 60 Hz, a rotação residual no eixo Y da franja e das duas mechas amostradas caiu abaixo de 0,001 rad no quadro 150. |
| Captura local | Os detectores de rosto e mãos foram carregados com câmera simulada. O microfone simulado foi ligado e desligado. Monitoramento, efeito e modo de ensino da frase foram acionados. |
| Saída de cena | A rota local `/?obs` abriu no Chromium sem a interface de controle. |
| Windows x64 | Compilação cruzada concluída. Formato PE32+ x86-64 confirmado. Sem assinatura digital. |

## Limites da revisão

- A captura com uma pessoa, a calibração individual, o reconhecimento da frase na voz do autor, a qualidade sonora e a latência em Windows dependem de testes reais. O teste simulado só verifica a inicialização e os controles. O executável Windows, o DroidCam e o OBS Studio ainda precisam ser testados no computador de destino.
- A malha continua densa. Use uma janela menor caso a taxa de quadros caia. Não foi feita medição em uma GPU de transmissão.
- A franja e as pontas da nuca ainda formam camadas mais marcadas do que na ilustração. Algumas mechas podem tocar os aros durante a transformação. Combinações extremas de fala, olhar e piscada podem produzir pequenas interseções.
- O estúdio aplica uma correção intermediária nos chifres e combina os controles de olhar e pálpebras. Leitores VRM podem interpretar essas transições e a física de maneira diferente. A fumaça e as partículas são efeitos do estúdio.
- O serviço transmite apenas valores da pose no computador. Os testes usaram dispositivos simulados, sem câmera ou microfone pessoal.

## Como repetir a inspeção visual

Abra a prévia no Chrome ou Edge e use a vista de três quartos. Teste a transformação na metade, incline a cabeça arrastando e observe a raiz dos chifres. Pressione V para testar a inércia e T para alternar a forma. Veja [as cinco etapas](Fases-v03.png) e [a comparação com a arte original](Comparacao-v03.png).

A prévia abre sem ativar a captura. Para testar com câmera e áudio, siga o [guia do estúdio](README.md). As permissões de captura são pedidas quando cada dispositivo é ativado.
