# Eclipse Carmesim

Avatar original para transmissão, em desenvolvimento. A versão 0.3 usa uma malha articulada para as duas formas. A câmera não liga automaticamente.

![Rosto do modelo 0.3 nas duas formas](Eclipse-03.png)

[Arte aprovada e três vistas do modelo](Comparacao-v03.png) · [Cinco etapas da transformação](Fases-v03.png) · [Movimento em GIF](Movimento-v03.gif)

## O que mudou na versão 0.3

A pele recebeu uma textura facial de 1536 × 1024, com a sombra concentrada na mandíbula. O pescoço, a gola e as orelhas foram remodelados. A nova abertura das pálpebras acompanha a íris nas piscadas, com controles separados para cada olho. A forma sobrenatural mantém a pinta, altera os caninos e abre espaço entre as mechas para os chifres.

As mechas da nuca e das têmporas têm respostas diferentes à rotação. O sobretudo ganhou ajustes nas lapelas, no forro e nos acabamentos. Os polegares e o volume das botas foram revisados. A malha passou de 276.464 para 254.010 triângulos, uma redução de 8,1%.

## Arquivos grandes nesta branch

O modelo VRM está em **Modelo-3D.zip**. As prévias e o visor HTML estão prontos para abrir. O Blender e o ZIP do Windows foram divididos em volumes de até 8 MB para o envio pelo GitHub.

Ao baixar a branch pelo botão **Code → Download ZIP**, extraia a pasta. Para reunir os arquivos, abra o terminal nessa pasta e execute `python restaurar.py` com Python 3. O script confere o SHA-256 de cada resultado e preserva cópias alteradas. Também é possível abrir **Eclipse.blend.001** e **Eclipse-Windows.zip.001** com o 7-Zip, mantendo todos os volumes na mesma pasta. Os downloads individuais enviados pelo chat já estão reunidos.

## Teste rápido

- Abra **Eclipse-3D.html** no Edge ou Chrome para examinar o avatar sem câmera. Esse arquivo é a prévia independente.
- Para captura, extraia **Eclipse-Windows.zip** e abra **Eclipse.exe** no Windows x64. O executável não é assinado. O painel abre em [127.0.0.1:17491](http://127.0.0.1:17491/) no navegador padrão. Use um navegador atualizado com WebGL 2 e WebAssembly SIMD. Mantenha a janela do servidor e a aba do painel abertas.
- Selecione a câmera e clique em **Ligar câmera**. Depois da permissão, os nomes dos dispositivos ficam disponíveis. Para trocar, pare a captura. O DroidCam precisa aparecer no Windows como câmera virtual. Olhe de frente com a expressão neutra e clique em **Calibrar rosto**.
- Em **Microfone e voz**, selecione o microfone, ligue-o e fale para conferir o medidor. A boca combina volume, distribuição espectral e dados faciais. Para ouvir a voz processada, use fones, marque **Ouvir a saída nos fones** e **Voz demoníaca**. A saída é áudio do navegador. O programa não instala um microfone virtual.
- Para trocar de forma por voz, use **Ensinar comando de voz** e repita a mesma frase curta três vezes, com um segundo de silêncio entre elas. A comparação acústica local é experimental e pode confundir frases parecidas. O perfil é apagado ao desligar o microfone ou sair.
- A mão em V aciona a aura. Mantenha o indicador e o mínimo estendidos, com o médio e o anelar dobrados, por cerca de 0,7 s para trocar de forma. Solte o gesto para rearmar. A posição dos cotovelos é estimada. O enquadramento de corpo inteiro facilita a visualização.
- Para encerrar, pare as capturas e feche a aba e a janela do servidor. O painel usa a porta local 17491. Não envie o endereço para fora do computador.

## Controles

| Tecla | Ação |
| --- | --- |
| T | Alternar forma |
| V | Testar a resposta do cabelo a uma virada |
| 1 / 2 / 3 | Alternar sorriso, irritação ou surpresa |
| C | Calibrar a expressão neutra |
| R | Centralizar e limpar expressão manual |
| F / Esc | Entrar e sair da tela cheia |

Use o controle **Transformação** para parar entre 0% e 100%. Selecione **¾** para ver a raiz dos chifres. Arraste para os lados para girar, para cima ou para baixo para inclinar a cabeça e use a roda do mouse para aproximar ou afastar. Para alterar um atalho, clique no campo correspondente e pressione a tecla desejada. Os atalhos funcionam com o painel em foco. Apenas as teclas ficam salvas no navegador.

## OBS

Em **Fontes**, adicione uma fonte de navegador com a URL `http://127.0.0.1:17491/?obs`. Comece em 1280 × 720 com aceleração gráfica. Essa saída exibe apenas o avatar com transparência e recebe os parâmetros da pose pelo servidor local. Mantenha a janela de controle visível para evitar que o navegador reduza o ritmo da captura. Adicione o cenário desejado numa camada inferior do OBS. Para usar o chroma key ou o cenário do painel, capture a janela em tela cheia. Para a voz com efeito, capture separadamente o áudio da aplicação e evite duplicar o microfone original.

## Modelo e fonte

- **Modelo-3D.zip** contém Eclipse.vrm. O modelo abre em T em ferramentas que exibem a pose de referência. Para transformar use a expressão personalizada `Eclipse` em um leitor compatível com VRM 1.0. O aplicativo acrescenta fumaça, partículas, variações de luz e controles de palco. O estágio intermediário dos chifres usa a chave auxiliar `Impulso` no estúdio e na animação do Blender. Um leitor VRM externo pode interpolar as formas de outra maneira.
- **Eclipse.blend** é a cena editável do Blender 4.3.2, com materiais internos, câmeras, esqueleto e chaves de forma. Veja os quadros 1 e 76 em Material Preview ou Cycles. A demonstração da linha do tempo é animada por chaves. A física em tempo real roda no painel ou em leitores compatíveis com VRM Spring Bone.
- **escultura.py**, **retrato.py**, **materiais.py** e **exportar.py** constroem geometria, texturas e rig. **blender.py** gera a cena editável a partir do VRM. Salve uma cópia das alterações artísticas antes de regenerar os arquivos.
- **palco.js** desenha o modelo, resolve os braços e simula molas do cabelo, acessórios e caudas. **captura.js**, **voz.js** e **grave.js** implementam rastreamento e áudio. **estudio.js**, **index.html** e **estudio.go** compõem o painel e o servidor.
- [Conceitos aprovados](DIRECAO.md) · [Rosto anterior](Rosto-v02.png) · [Corpo anterior](Corpo-v02.png)

![Modelo 0.3 em quatro vistas](Corpo-v03.png)

## Recriar os arquivos

Use Python 3.12, Node.js 22, Go 1.24 e Blender 4.3.2 na raiz do projeto.

```sh
python -m pip install -r requirements.txt
npm ci
python escultura.py
blender -b --python-exit-code 1 -P blender.py
python compilar.py
npm test
```

Na primeira compilação, o script baixa os modelos de rosto e mãos do Google, versão float16/1, e confere os hashes. O executável já carrega internamente o modelo, o painel, os arquivos do MediaPipe e as licenças. Não é necessário baixar dependências para usar o programa compilado. As imagens, o vídeo e o áudio da câmera e do microfone não são gravados nem enviados a serviços externos. Os controles de pose são compartilhados localmente entre painel e OBS, sem arquivo de histórico. O fundo personalizado fica na aba.

## Verificação e limites

Veja [os testes e as limitações da versão 0.3](TESTES-03.md). O glTF foi verificado sem erros nem avisos. A importação em Three VRM confirmou 52 ossos humanoides, 18 expressões e 14 cadeias de molas. O Blender renderizou as duas formas. Os testes de desenvolvimento usaram Linux, Chromium com WebGL por software e dispositivos simulados. O binário Windows foi compilado para x64. Ainda é preciso medir desempenho e conferir câmera física, oclusões, DroidCam, qualidade de voz e OBS Studio no Windows. O rosto pode apresentar pequenas interseções ao combinar expressões fortes. O arquivo de alta densidade ainda não recebeu retopologia para PCs mais fracos.

Trabalho artístico original. Componentes de terceiros preservam suas licenças em THREE-LICENSE.txt e MEDIAPIPE-LICENSE.txt. O fonte de compilação contém as URLs dos modelos do MediaPipe.

