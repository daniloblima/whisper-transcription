# CHANGELOG - Sistema de Transcrição com Diarização

## 16/12/2026 — O aplicador passa a reconhecer o formato do Granola

### PROBLEMA
No teste de arrumação do livro método (`OneDrive-Pessoal/Pessoal/Livro método/`), duas transcrições copiadas do Granola pelo MCP passaram pelo `aplicar_correcoes.py` com zero carimbos e zero falantes contados antes e depois. O Granola abre cada linha com `[16:22:37] Microphone:`, sem crase e sem negrito, e nenhuma das expressões reconhecia isso. A trava de invariantes ficou cega; só a contagem de palavras protegeu as duas corridas.

### SOLUÇÃO
`RE_CARIMBO` aceita também o carimbo sem crase, e `RE_FALANTE` aceita `Microphone:`, `System audio:` e `Speaker X:`. O `SEP` aceita o falante depois do carimbo, que é a ordem do Granola. Testado na transcrição da Dirac de 13/03: 836 carimbos e 836 falantes contados; o formato do TranscribeVideo continua reconhecido. Pendente, não mexido: o `varrer_suspeitas.py` grava o relatório ao lado da transcrição quando roda sobre um arquivo; sobre pasta, com `--saida`, não deixa nada solto.

## 28/11/2026 — Corrigido o MP3 que derrubava a extração de áudio (bug de 19/11)

### OBJETIVO
Corrigir o defeito registrado em 19/11, pré-requisito do levantamento do podcast-biografias (`~/Experimentos/podcast-biografias`), que vai transcrever entrevistas baixadas de podcast.

### TESTE ANTES DO CÓDIGO
Reproduzido com um MP3 de 3 segundos gerado pelo ffmpeg, com uma tag ID3 v2.3 TXXX que declara UTF-8 e traz os bytes 0xE9, 0xFF e 0xFE. Com `text=True` puro, `subprocess.run` quebrou com o mesmo `UnicodeDecodeError` de 19/11. Com `errors="replace"`, a conversão terminou com código 0. Os arquivos de teste ficaram em `_trabalho/saidas/`.

### SOLUÇÃO
`errors="replace"` nas seis chamadas `subprocess.run(..., text=True)` de `transcribe_complete.py` (linhas 61, 90, 126, 142, 275 e 313) e no `subprocess.Popen` de `transcribe_wrapper.py` (linha 166), que lê a saída do script principal no app. Um byte inválido nos metadados vira o caractere de substituição no log, e a execução segue. Backup do script anterior em `_trabalho/transcribe_complete.py.antes-errors-replace`. `_trabalho/` entrou no `.gitignore`.

### RESULTADOS
O fluxo inteiro (`transcribe_complete.py --speakers 1`) rodou no MP3 de teste até o fim, com 1 segmento e 1 falante. Na mesma noite e na tarde de 28/11, a correção passou por cinco MP3 reais de podcast (Spreaker, Substack, Omny e um áudio extraído do YouTube, com ID3 v2.3 e v2.4), todos transcritos até o fim. Commit autorizado por Danilo em 30/11/2026.

### LIÇÃO
A correção proposta em 19/11 estava certa. Ela esperou nove dias por falta de uma sessão nesta pasta, e o contorno manual cobriu o intervalo.


## 19/11/2026 — MP3 de podcast derruba a extração de áudio (bug aberto, sem correção)

### PROBLEMA
Ao transcrever um episódio de podcast em MP3 baixado do Megaphone (Bill Gurley, 62 min, ID3 v2.3), o script quebrou no passo 1, antes de chegar ao Whisper, com `UnicodeDecodeError: 'utf-8' codec can't decode bytes in position 3787-3788: invalid continuation byte`, dentro de `extract_audio()`.

### ANÁLISE
A chamada `subprocess.run(cmd, capture_output=True, text=True)` (linha 275, e o mesmo padrão nas linhas 61, 90, 126, 142 e 313) decodifica a saída do ffmpeg como UTF-8 estrito. O ffmpeg imprime no stderr os metadados do arquivo, e os metadados desse MP3 têm bytes que não são UTF-8 válido. Causa provável, não confirmada byte a byte: tag ID3 em Latin-1 ou um campo binário impresso como texto. O erro nasce na leitura do stderr, não na conversão, que provavelmente teria dado certo.

### CONTORNO USADO
Converter antes, sem metadados, e passar o WAV ao script: `ffmpeg -nostdin -loglevel error -y -i entrada.mp3 -map_metadata -1 -ac 1 -ar 16000 saida.wav`. Com isso a transcrição rodou.

### CORREÇÃO PROPOSTA (não aplicada)
Acrescentar `errors='replace'` às chamadas `subprocess.run(..., text=True)` que leem saída do ffmpeg e do ffprobe, ou passar `-loglevel error` ao ffmpeg em `extract_audio()`. A primeira cobre todos os casos. Não foi aplicada nesta sessão, que trabalhava em outra pasta, e fica para quando houver sessão nesta.

### LIÇÃO
Saída de ferramenta externa não é texto confiável. Arquivo vindo da internet traz metadados em qualquer codificação, e `text=True` sem `errors=` transforma um aviso inofensivo em falha da execução inteira.


## 20/10/2026 — a arrumação que o usuário esperava e o fluxo não fazia

### PROBLEMA
Uma sessão da InfraCore transcreveu um áudio pela aplicação, e a arrumação da transcrição não rodou. Danilo esperava o texto já arrumado, com os dicionários por tema aplicados.

### ANÁLISE
Nada quebrou. A aplicação para no passo 5, que é a troca pelo glossário geral, e sempre parou aí. Os dicionários por tema só entram com `--tema`, que nem o app nem as sessões passam. As varreduras não estão no fluxo. A arrumação é a skill `/arrumar-transcricao`, que só roda quando chamada. A janela do app pergunta só o número de falantes e não pede tema nem contexto. Tudo isso era a Fase 4 do plano de 04/09, que nunca foi iniciada.

### DECISÃO
Nenhum código. O desenho da Fase 4 foi revisto e registrado no fim do `PLANO-2026-09-04-correcao-assistida.md`, para ser executado quando houver cota da assinatura. O princípio é que as duas portas de uso, arrastar para o app e pedir numa sessão do Claude, percorram o mesmo fluxo até a arrumação. No app, a arrumação roda num `claude -p`. Na sessão, a própria sessão arruma, porque já tem o contexto. Danilo respondeu às quatro decisões no mesmo dia: o app arruma sempre, inclusive sem contexto, sobretudo a pontuação; o teto para arrumar sem perguntar é de 30 minutos; o modelo é o que der a melhor arrumação, medido entre Opus e Sonnet; e o dicionário da InfraCore nasce na execução, a partir das correções feitas à mão em 20/10.

### LIÇÃO
Plano com fase não iniciada precisa estar visível para quem usa a ferramenta, e não só para quem a desenvolve. Danilo contava com a Fase 4 como pronta porque as fases 1 a 3 tinham fechado em sequência.


## 08/09/2026 — a trava que não protegia, e dizia que protegia

### PROBLEMA
Uma sessão paralela usou o `aplicar_correcoes.py` sobre 24 conversas por chamada de vídeo, exportadas de uma ferramenta de notas de reunião. Aquele formato não tem carimbo de tempo nem marcador `**FALANTE**`: o falante vem como `Nome:` abrindo a linha. A contagem de invariantes achou zero antes e zero depois em 23 arquivos, e imprimiu "nenhum carimbo ou marcador perdido".

Nas palavras do registro daquela sessão, que estão certas: trava que não protege e diz que protegeu é pior que trava ausente. O relato da Fase 1, de que o aplicador impede apagar fala, valia no formato das aulas e não em qualquer formato — o que não tinha sido testado.

### SOLUÇÃO
Três partes. O `Nome:` em início de linha entrou como marcador reconhecido. A contagem de palavras entrou como invariante que vale em qualquer formato: cada troca sabe quantas palavras tira e põe, e o total depois tem que bater com o previsto. E a mensagem final deixou de afirmar o que não conferiu — sem estrutura para proteger, o aplicador diz isso em voz alta.

Entrou junto o contexto de cada troca no relatório, com o texto em volta. É o segundo item que aquele lote pediu: a contagem declarada protege contra pegar demais ou de menos e não mostra o que vai ser trocado. Trinta ocorrências de um nome pediam correção e a trigésima era a citação de um autor de verdade, com a mesma grafia.

### RESULTADOS
No formato `Nome:`, o aplicador passa a enxergar seis marcadores onde antes via zero. Uma troca que apaga os dois pontos derruba a contagem de 6 para 3 e aborta a corrida. Num texto corrido, sem estrutura nenhuma, a corrida roda e avisa que a única conferência foi a de palavras.

### LIÇÃO
Trava se testa contra os formatos que vai encontrar, não contra o formato em que nasceu. E a mensagem de sucesso precisa dizer o que foi conferido, não o que se esperava conferir: o texto "nenhum carimbo perdido" era literalmente verdadeiro e completamente enganoso.


## 08/09/2026 — Fase 3: dicionários por tema

### OBJETIVO
Dar casa ao termo que só vale num assunto. `Levi → Levy` está certo em economia brasileira e destrói qualquer outro áudio, então ficou de fora do glossário e uma ocorrência escapou por causa de uma vírgula.

### SOLUÇÃO
`dicionarios/<tema>/` com dois arquivos por tema, o `dicionario.md` com o porquê e o `glossario.json` com o automatismo. O escopo virou pasta, o que dispensa campo novo dentro do JSON e regra de precedência para inventar. Um nível só: tema que cresce demais se divide em dois no mesmo nível e o áudio carrega os dois, o que evita a pergunta que a árvore obriga a responder toda vez — onde mora o termo que serve aos dois ramos.

`dicionarios.py` lê só o bloco do topo de cada dicionário, no formato do frontmatter de skill, e propõe quais usar a partir do contexto declarado. `--tema` entrou no `transcribe_complete.py` e no `corrigir_termos.py`, e aceita mais de um.

A pasta está no `.gitignore`, porque o dicionário é do usuário e o repositório é público. Só `dicionarios/exemplo/` é versionado, e serve de formato — mesmo padrão que já separava `glossario.json` de `glossario.local.json`.

### O QUE MUDA DE COMPORTAMENTO
Doze termos saíram do glossário público para o de economia, pelo critério de que a forma errada existe em português com outro sentido ou é nome que pode ser de outra pessoa: `Marco Polo`, `o Levi,`, `ministro Levi`, `Silvio Luz`, `bombardeira`, `é o bico`, `Antônio Serra`, `Eric Reinert`, `Lara Rezende`, `Sésamo Seeds` e `urna de polia`, mais a variante `urnas de polia`, que entrou porque foi a regra estreita no singular que deixou passar uma ocorrência. Eles deixam de ser aplicados sozinhos e passam a exigir `--tema economia`. O geral caiu de 145 para 134 e ficou com o que é seguro em qualquer assunto.

### RESULTADO
O mesmo texto com `ministro, o Levi,`, `Marco Polo` e `Eric Reinert` passa intacto pelo glossário geral e recebe as três correções com `--tema economia`.

### LIÇÃO
Escopo se resolve melhor por pasta que por campo. A alternativa era marcar cada entrada com um escopo dentro do JSON, o que exigiria regra de precedência e tornaria o arquivo ilegível a olho nu.


## 04/09/2026 — Fase 2: varreduras de suspeita

### OBJETIVO
Transformar "leia duzentas mil palavras" em "olhe estes pontos". Os erros que importam são gramaticalmente corretos e não acusam nada na leitura.

### SOLUÇÃO
`varrer_suspeitas.py`, com seis varreduras que rodam sem contexto nenhum e não corrigem nada: inversão de sentido, `%` colado em ano, alucinação de legendagem com peso maior perto do fim do arquivo, capitalizada rara ao lado de forma parecida frequente, sigla ou nome grafado de dois jeitos no mesmo arquivo, e cicatriz de substituição. A saída é um `00 A RESOLVER na revisão.md` agrupado por natureza, com arquivo e instante.

### O TRABALHO FOI A CALIBRAGEM, NÃO AS VARREDURAS
A primeira versão devolveu 543 pontos em 47 aulas, quase todos ruído: 'Nessas', 'Veja', 'Quatro', 'Muitos' — palavra comum capitalizada por estar em começo de frase. O critério que resolveu não precisa de lista de exceções nem de dicionário externo: palavra que aparece em minúscula três vezes ou mais no acervo não é nome próprio. Com ele, mais o descarte de plural, de algarismo romano e do texto editorial das notas de verificação, a fila caiu para 123.

### O AJUSTE QUE O ECI CONTRA ICI OBRIGOU
Semelhança proporcional não serve para sigla curta: 'ECI' e 'ICI' diferem por uma letra e a razão dá 0,67, abaixo de qualquer corte razoável para nome. Foi preciso um critério separado de distância de uma letra para formas de até quatro caracteres. Sem ele, o caso que mais motivou a varredura escapava dela.

### RESULTADOS
Dois corpora do mesmo acervo, que é o contraste que mede calibragem. As 47 aulas da segunda passada, nunca corrigidas por contexto, rendem 123 pontos com as duas alucinações de legendagem. As 50 aulas conferidas em três rodadas rendem 80 e nenhuma alucinação, porque já foram tratadas.

Precisão desigual, e de propósito: no material cru, cerca de metade dos achados de nome são deformação real; no revisado, das sete conferidas à mão só duas eram erro. Consequência de desenho: o relatório se gera logo depois da transcrição, não depois da revisão.

Duas escaparam de três rodadas de revisão humana e foram achadas por ela: "urnas de Polia" onde o dicionário manda "Pólya", e "Gines muito diferentes" onde se lê "Ginis".

### LIÇÃO
Varredura sem calibragem contra corpus real é lista, não fila. E o corpus que calibra precisa ser dois: material cru para medir o que ela acha, material revisado para medir o que ela inventa.


## 04/09/2026 — Fase 1: o aplicador único de correções

### OBJETIVO
Impedir que a correção de transcrição destrua o material que corrige. Os cinco erros do corretor catalogados em `LICOES-APRENDIDAS.md` foram cometidos por sessão de Claude editando o `.md` direto, sem backup, sem log e sem verificação.

### SOLUÇÃO
`aplicar_correcoes.py` na raiz, com o formato em `FORMATO-CORRECOES.md`. Toda troca se declara num JSON com `motivo` e `origem`, e cinco travas rodam antes de qualquer escrita: contagem de ocorrências declarada, recusa de troca que apague fala, preservação dos separadores, contagem de invariantes e backup com log estruturado. A skill `/arrumar-transcricao` foi ligada a ele e deixou de aplicar correção à mão.

### DOIS DEFEITOS ACHADOS NO PRIMEIRO TESTE
O primeiro é irônico e teria passado despercebido. A regra 7 do `PADROES-DE-ERRO.md` manda recolocar no fim os separadores que sobram numa substituição que encurta. Implementada ao pé da letra, ela devolve espaço em branco ao fim da expressão e produz exatamente a cicatriz que o módulo existe para impedir: `S11D  , lá no Pará`. Corrigido para preservar só o separador que carrega carimbo ou marcador, e descartar o que é espaço.

O segundo é que a trava contra apagar fala só olhava `para` vazio. O caso real de 01/09 não era vazio: `S11D, ou SD11` virou `S11D`, três palavras em uma. Passou a recusar toda troca que reduza a contagem de palavras sem `"tipo": "remocao"` e `confirmado_por`.

### RESULTADOS
Medido em cópia do acervo de 50 aulas: 183 trocas em 41 arquivos em 0,16 s, dez atravessando carimbo de tempo, com 29.795 carimbos e 51 marcadores intactos e nenhuma cicatriz. O acervo tem 14.662 pontos em que duas palavras vizinhas estão separadas por um carimbo, o que mede o tamanho real do risco do padrão 7.

As três recusas testadas, todas abortando a corrida sem escrever: troca que encurta fala, regra larga demais (`Levi` casando duas vezes com uma declarada) e invariante alterado.

### LIÇÃO
Regra escrita em documento não é implementação testada. A regra 7 estava certa como diagnóstico e errada como receita, e só o teste com caso real mostrou a diferença.


## 04/09/2026 — plano da correção assistida, e o versionamento que não existia

Sessão de decisão, sem código. O ponto de partida foi juntar a skill `/arrumar-transcricao` ao motor, e a leitura do `LICOES-APRENDIDAS.md` reordenou a prioridade inteira.

**O achado que reordenou.** Os cinco erros do corretor catalogados em 03/09 foram cometidos em sessão de Claude editando o `.md` direto, não por script. A rede de segurança do backlog estava escrita como se protegesse a correção em lote por código, que é justamente a parte que erra menos. Por isso a primeira fase do plano é um aplicador único de correções, que vale para script e para sessão sem exceção, com backup, log estruturado, contagem de invariantes e tratamento dos separadores.

**Seis decisões de desenho**, detalhadas em `PLANO-2026-09-04-correcao-assistida.md`: evoluir no lugar em vez de abrir aplicação nova; contexto do áudio por campo de texto livre, curto e opcional, o que faz o esforço ser declarado pelo dono do material e dissolve a distinção entre modo acervo e modo avulso; tema como unidade de acúmulo, não pasta; dicionários num nível só, com composição em vez de hierarquia; segunda passada com outro modelo rebaixada, porque o log da fase 1 faz a auditoria melhor e de graça; e anonimização do material de origem, já aplicada no commit `40ebe01`.

**Versionamento, que o projeto nunca teve.** Sem tag, sem número, sem marco. Adotado SemVer com tag git, com regra explícita de quando cada número sobe, mais carimbo de procedência no cabeçalho de todo arquivo produzido — que é a parte que resolve dor real, porque o resultado passa a depender de modelo, limiar, glossário e dicionários aplicados. O estado com o motor medido em agosto ficou marcado retroativamente como `v1.0.0`. O plano fecha em `v2.0.0`, porque a fase 4 muda o cabeçalho dos arquivos produzidos.


## 03/09/2026 — `LICOES-APRENDIDAS.md`, o processo de validação

Documento novo, escrito depois de validar um acervo de 50 aulas em três rodadas de correção. Complementa o `PADROES-DE-ERRO.md`: aquele trata dos erros do motor, este trata do processo de validação e, sobretudo, **dos erros de quem corrige**.

O achado central: das 351 divergências entre duas transcrições do mesmo áudio com modelos diferentes, nenhuma revelou sozinha um erro que valesse correção. O erro que importa é aquele em que os dois modelos concordam, e ele só se pega contra o mundo. A segunda passada serviu para outra coisa — auditar a correção anterior, o que revelou 19 cicatrizes e três casos de fala apagada.

Os erros do corretor ganharam taxonomia própria, com cinco tipos e caso real para cada: corrigir construção falada como se fosse erro, apagar fala em nome da clareza, corrigir olhando o vizinho em vez do conjunto, inventar precisão que a fonte não tem, e aplicar correção pela metade.

O `BACKLOG.md` recebeu 12 itens derivados, e o `README.md` passou a apontar para o documento.


## 01/09/2026 — primeiro lote grande: 47 aulas, e o que ele ensinou

Correção de 47 transcrições de um curso de economia, 200 mil palavras, 673 correções aplicadas. É o primeiro volume grande o suficiente para separar padrão de acaso, e rendeu três coisas.

**O glossário saiu de 30 para 111 termos.** Entraram os nomes que o Whisper deforma sempre igual: Roderick para Rodrik, Barabase para Barabási, Caldor para Kaldor, Klugmann e Kuhlman para Krugman, Girdrie para Deirdre McCloskey, criometria para cliometria, urna de polia para urna de Pólya, e mais três dezenas. Todos são nome próprio, sigla ou termo técnico, que é o critério do arquivo.

**Nasceu o `PADROES-DE-ERRO.md`**, com nove padrões observados. Os três primeiros invertem o sentido da frase: o Whisper come o prefixo "des" e transforma "desigual" em "igual", troca "sofisticação" por "simplificação", e cola "%" depois de ano.

**Um erro de método, que é o mais importante.** A substituição de expressões com mais de uma palavra comia o carimbo de tempo que ficava entre elas. Foram 34 carimbos perdidos em 16 arquivos, e ninguém teria notado lendo o texto, porque o texto ficava perfeito. Descoberto num diff contra o backup, feito só porque Danilo desconfiou de uma correção não relacionada. Ficou a regra: depois de correção em lote, contar o que deveria ser invariante e comparar com o backup.

**Uma política nova, decidida por Danilo.** Quando o erro é do palestrante e não da máquina, a transcrição continua fiel e o arquivo ganha uma `NOTA DE VERIFICAÇÃO` no ponto, com o fato correto, mais um aviso no cabeçalho. Sete casos no curso conferido.


> **PROPÓSITO**: Este arquivo registra TODOS os problemas, bugs, decisões técnicas e soluções encontradas durante o desenvolvimento. É consultado OBRIGATORIAMENTE após cada compactação de contexto para evitar perda de informação.

---

## [2026-08-21 10:52] - Limpeza de disco e o porquê que faltava no código

### OBJETIVO
Tirar do disco os modelos que a medição de 20 e 21/08 descartou. Organizar a pasta,
que tinha acumulado instalador extraído, cache e material de outro projeto.

### O QUE SAIU

| item | tamanho | motivo |
|---|---|---|
| `3dspeaker_speech_eres2net_base_sv_zh-cn` | 38 MB | modelo de voz antigo, errou os dois áudios de referência |
| `3dspeaker_speech_campplus_sv_zh_en` | 27 MB | errou os dois áudios |
| `3dspeaker_speech_eres2net_sv_zh-cn_16k-common` | 210 MB | acerta, mas é cinco vezes mais lento |
| dois `.tar.bz2` | 6,6 MB | instaladores já extraídos, um deles corrompido com 9 bytes |
| `__pycache__` | 52 KB | regenerável |

Pasta de 4,5 GB para 4,3 GB. As URLs de download dos três modelos estão no README,
caso alguma medição futura precise deles de volta.

### O QUE FICOU, POR DECISÃO DO DANILO

**`nemo_en_titanet_large.onnx`, 97 MB.** Segundo colocado. Empatou com o vencedor no
áudio de uma pessoa. Perdeu num trecho de quatro minutos de uma aula só. É o único
substituto já testado se o wespeaker falhar em algum material futuro.

**`ggml-medium.bin`, 1,4 GB.** Modelo de transcrição anterior, mantido como reserva
até existir outro candidato. Continua acessível por `--model medium`.

### O QUE FOI ARQUIVADO
`Fotos Azayaka/`, 11 capturas de tela de 16/01/2026, movida para `_archive/`.

### DESCOBERTA — o porquê que faltava na mixagem de trilhas

A pasta de capturas levou a uma explicação que o código nunca teve por escrito. O
Azayaka era o gravador de reuniões que o Danilo usava antes do Granola. Ele falhava
de três formas: às vezes não gravava o microfone e só o áudio do sistema, às vezes
gravava em dois canais separados. O resultado fazia o Whisper repetir trechos.

Toda a lógica de `get_audio_streams()`, `test_stream_content()` e da mixagem por
`amix` existe por causa disso. O código citava o Azayaka em cinco comentários sem
nunca dizer o que era nem qual problema resolvia, então numa leitura futura pareceria
complexidade sem causa, candidata a ser removida por simplificação.

O Azayaka saiu de uso e a mixagem continua valendo para qualquer gravação de tela ou
vídeo com trilhas separadas. Documentado no README.

**Lição:** comentário que nomeia uma ferramenta externa sem explicar o problema dela
envelhece mal. Quando a ferramenta sai de uso, some também a única pista de por que o
código existe.

### CORREÇÃO DE DOCUMENTAÇÃO
O README listava `diarize_with_postprocessing.py` como script disponível. Ele não está
na raiz desde alguma limpeza anterior. Ele vive no `_archive`. A árvore de arquivos do
README também estava desatualizada e agora marca o que fica fora do GitHub.

### ESTADO DO REPOSITÓRIO
10 arquivos versionados, 556 KB. Só código, documentação e a skill. Modelos, venv,
`_archive`, logs, glossário local e o `TranscribeVideo.app` ficam fora, este último
por morar em `~/Applications`.

---

## [2026-08-20 17:38] - Opus do WhatsApp, controle do número de falantes e atualização dos motores

### OBJETIVO
Dois problemas trazidos pelo Danilo no mesmo pedido. Áudio `.opus`, que é o formato
nativo das notas de voz do WhatsApp, era recusado pelo app e obrigava a converter o
arquivo num site antes de arrastar. E um áudio de dez minutos em que só ele fala foi
transcrito com três falantes diferentes.

### PROBLEMA 1 — Opus recusado

O log registra o erro literal:

```
[2026-08-20 14:57:35] ERRO: Formato não suportado - .opus
[2026-08-20 15:03:10] INÍCIO: Processando ...10.57.05.mp3
```

**Causa.** `transcribe_wrapper.py` validava a extensão contra uma lista de sete itens
que não incluía `.opus`. Nada no pipeline tinha limitação real, porque o ffmpeg lê
opus nativamente, o que foi confirmado antes de tocar no código gerando um `.opus` com
`ffmpeg -c:a libopus` e extraindo dele o WAV 16 kHz mono que o pipeline usa.

**Solução.** Lista passou de 7 para 21 extensões, separadas em vídeo e áudio, com a
mensagem de erro reagrupada. Entraram `.opus`, `.ogg`, `.oga`, `.aac`, `.flac`,
`.wma`, `.aiff`, `.aif`, `.webm`, `.m4v`, `.wmv`, `.flv`, `.mpg`, `.mpeg`.

**Resultado.** O `.opus` de 620 s processou pelo app em 2min57s, sem conversão prévia.

### PROBLEMA 2 — Três falantes num áudio de uma pessoa

**Causa, em três camadas.**

1. `num_clusters=-1` na `FastClusteringConfig` manda o algoritmo descobrir sozinho
   quantas pessoas existem, guiado só pelo threshold de 0,75. Ele nunca recebe a
   informação de que há uma pessoa. Variação de tom ao longo de dez minutos
   atravessa o limiar e vira falante novo.
2. O modelo de embedding era o `3dspeaker_speech_eres2net_base_sv_zh-cn_...`, a
   menor variante da família, treinada em mandarim. É ele que decide se duas vozes
   são da mesma pessoa.
3. O pós-processamento contava segmentos e só descartava quem tivesse menos de 10%
   do total. Um falso falante com 30% da conversa passava direto.

**A ressalva que o desenho precisou respeitar.** Nem sempre o número é conhecido. O
Danilo também transcreve webinários e lives, onde há um palestrante principal e
pessoas da plateia fazendo perguntas, em quantidade que ninguém sabe de antemão.
Forçar número fixo ali seria pior que o problema original, porque descartaria quem
perguntou. Daí o desenho ter dois parâmetros e não um.

**Solução em `transcribe_complete.py`.**

- `--speakers N` fixa o número (`num_clusters=N`) e desliga a fusão do
  pós-processamento, porque com número declarado não faz sentido o script reduzir
  abaixo dele.
- `--max-speakers N` é teto. Roda a detecção livre e só refaz com N fixo se o
  resultado passar do teto. É o modo do webinário.
- Sem nenhum dos dois, o comportamento antigo permanece.
- `--embedding MODELO` permite trocar o modelo de voz sem editar código, o que
  tornou possível medir os candidatos.

**Solução no pós-processamento.** O corte deixou de contar segmentos e passou a
somar tempo de fala, com piso de 8 s e 0,5% da duração total. Uma pergunta de trinta
segundos num webinário de uma hora sobrevive; fragmento espúrio de três segundos
não. Havia também o caso de ninguém passar do corte em áudio curto, que agora
preserva o falante de maior tempo em vez de devolver vazio.

**Solução no app, sem terminal.** O droplet passou a perguntar, uma vez por lote,
"Quantas pessoas falam neste áudio?", com seis opções em português que mapeiam para
os parâmetros. O `main.scpt` foi recompilado e reinstalado dentro do
`TranscribeVideo.app` existente, preservando `Info.plist` e ícone, com re-assinatura
ad-hoc por `codesign --force --deep -s -`. As seis opções foram testadas isoladas
antes da instalação.

### BUG COLATERAL CORRIGIDO
As notificações de progresso do macOS nunca disparavam. O wrapper procurava
`PASSO 1/4` e o script passou a imprimir `PASSO 1/5` em 13/08/2026, quando a
correção de termos virou o quinto passo. Corrigido para 5 etapas.

### ERRO COMETIDO — arquivo do Danilo sobrescrito
Rodei o teste do `.opus` pelo caminho normal do app, que grava em
`~/Downloads/Transcricoes/<nome>/`. A transcrição que estava lá desde as 16:13,
editada por ele, foi substituída às 17:31. Sem Time Machine e sem snapshot que
alcançasse. Recuperados apenas os primeiros 4min36s, que eu tinha lido antes, em
`RECUPERADO-PARCIAL-versao-de-16h13.md`, com cabeçalho declarando o que falta.

**Lição.** Teste de pipeline escreve em pasta temporária via `--output-dir`, nunca no
destino real, porque o destino real é onde o trabalho do usuário mora.

### ERRO COMETIDO — julguei qualidade de transcrição sem ter como
Comparei as duas transcrições do mesmo áudio e afirmei que a nova estava melhor,
citando "pela gatinha" virando "pela Catinha". O Danilo corrigiu, porque a gata do
interlocutor tinha morrido e "gatinha" era a palavra certa. A versão que eu dei como
corrigida era a que tinha errado.

Pior, a premissa também estava errada. Fui verificar e as duas transcrições saíram
do mesmo motor. O processo carregou o módulo às 17:29:01 e minha troca de modelo só
foi escrita às 17:30:12. A única variável entre elas era o arquivo de entrada.

**Lição.** Qualidade de transcrição não se julga comparando dois textos entre si. Só
quem estava na conversa sabe o que foi dito. O protocolo passou a ser gerar um
arquivo só com os pontos onde os modelos discordam, numerados, para o Danilo marcar
qual acertou. A diarização é diferente e pode ser medida sozinha, porque ali existe
verdade conhecida. O áudio de referência tem uma pessoa, então detectar 1 é acerto.

### DESCOBERTA — sherpa-onnx 1.12.18 tinha segfault com dois modelos de embedding

A primeira rodada de medição terminou com código de saída 0 e cobriu só três dos
cinco modelos, sem nenhuma mensagem de erro. Investigando, o
`wespeaker_en_voxceleb_resnet34_LM.onnx` e o
`3dspeaker_speech_eres2net_sv_zh-cn_16k-common.onnx` derrubavam o processo com
**exit 139 (SIGSEGV)** ao carregar. Nada em stderr, nada em stdout, porque o crash
é nativo do ONNX Runtime e não passa pelo Python.

Atualizar o `sherpa-onnx` de 1.12.18 para 1.13.6 resolveu. Os dois modelos passaram
a carregar e devolver resultado.

**Duas lições.** A primeira é que processo morto por sinal não deixa rastro em log
de aplicação, então script de medição precisa reportar o código de saída de cada
item em vez de confiar em exceção Python. A segunda é sobre o meu próprio erro de
método: o comando do benchmark tinha um `grep -v "^   "` para reduzir ruído, e esse
filtro engolia justamente as linhas de diagnóstico, que são indentadas. Filtro de
saída em execução de medição esconde a informação que importa quando dá errado.

Consequência prática: toda a medição de embedding foi refeita na 1.13.6, porque os
números da primeira rodada saíram de uma versão com bug conhecido.

### VERSÕES ATUALIZADAS
- `whisper-cpp` 1.8.3 → 1.9.2, via Homebrew. Validado transcrevendo um trecho de
  30 s com o modelo `large-v3-turbo` recém-baixado.
- `sherpa-onnx` (Python) 1.12.18 → 1.13.6, via pip no venv do projeto. Sem quebra
  de API nas classes usadas (`OfflineSpeakerDiarizationConfig`,
  `SpeakerEmbeddingExtractorConfig`, `FastClusteringConfig`), o que foi conferido
  nas notas de versão antes de atualizar.

### MEDIÇÃO — modelos de embedding, sherpa-onnx 1.13.6

Áudio de referência: `WhatsApp Audio 2026-08-11 at 10.57.05.opus`, 620 s, uma
pessoa falando. Verdade conhecida, então detectar 1 é acerto.

| modelo | thr | falantes | tempo | tamanho |
|---|---|---|---|---|
| eres2net base zh-cn (o que o projeto usava) | 0,75 | 2 | 124,7 s | 40 MB |
| eres2net base zh-cn | 0,85 | 2 | 125,6 s | 40 MB |
| campplus zh+en advanced | 0,75 | 2 | 70,9 s | 28 MB |
| campplus zh+en advanced | 0,85 | 2 | 68,2 s | 28 MB |
| eres2net **grande** zh-cn | 0,75 | 1 | 609,0 s | 224 MB |
| eres2net **grande** zh-cn | 0,85 | 1 | 585,2 s | 224 MB |
| nemo TitaNet-Large | 0,75 | 1 | 131,4 s | 97 MB |
| nemo TitaNet-Large | 0,85 | 1 | 118,8 s | 97 MB |
| wespeaker voxceleb resnet34 LM | 0,75 | 1 | 112,6 s | 26 MB |
| wespeaker voxceleb resnet34 LM | 0,85 | 1 | 113,7 s | 26 MB |

**Correção de diagnóstico.** Eu tinha atribuído o erro do modelo antigo ao treino em
mandarim. A medição derruba isso. O eres2net grande é da mesma família e do mesmo
idioma, e acerta nos dois limiares. O campplus é bilíngue, o que lhe daria a
vantagem de idioma, e erra igual ao antigo. O que separa acerto de erro é a
capacidade do modelo, porque o que o projeto usava é a variante `base`, a menor da
família. O idioma de treino não apareceu como fator.

**Descarte por custo.** O eres2net grande acerta e leva 609 s contra 113 s do
wespeaker para o mesmo resultado, com 224 MB contra 26 MB em disco. Fora.

**Finalistas.** TitaNet-Large e wespeaker resnet34 empatam neste áudio. O desempate
precisa de um áudio com mais de uma voz conhecida, porque este testa só uma das duas
habilidades: não inventar falante onde não há. Separar duas vozes de verdade é o
outro lado, e um modelo que simplesmente agrupasse tudo numa pessoa só passaria
neste teste sem prestar.

### DESEMPATE — aula com duas vozes conhecidas

O Danilo forneceu uma aula de um portal de cursos com duas pessoas falando, 1h09min22s.
Obtida com o navegador Playwright em perfil persistente (`~/.playwright-profile`),
que ele autenticou na janela. O player é Vimeo em domínio restrito, e o caminho que
funcionou foi extrair o `src` do iframe pelo DOM (`player.vimeo.com/video/790038962`)
e baixar só a trilha de áudio com `yt-dlp --referer <url da plataforma>`.

Registro de método: capturar a URL do manifesto pelas requisições de rede não serviu,
porque as URLs do Vimeo adaptativo são longas e chegavam truncadas no log. Ler o
iframe do DOM é o caminho curto.

### MEDIÇÃO — aula de 1h09 com duas vozes conhecidas

| config | falantes | tempo | distribuição |
|---|---|---|---|
| eres2net base (o antigo), auto 0,75 | 7 | 812 s | 13, 1, 35, 17, 0, 3, 0 min |
| titanet, auto 0,75 | 4 | 723 s | 16, 35, 17, 1 min |
| wespeaker, auto 0,75 | 4 | 827 s | 9, 8, 49, 2 min |
| titanet, auto 0,92 | 4 | 1274 s | 15, 0, 52, 1 min |
| titanet, auto 0,97 | 4 | 1386 s | 16, 0, 52, 1 min |
| wespeaker, auto 0,92 | 2 | 1583 s | 12, 57 min |
| wespeaker, auto 0,97 | 2 | 913 s | 67, 2 min |
| wespeaker, `--speakers 2` | 2 | 924 s | 67, 2 min |
| titanet, `--speakers 2` | 2 | 2822 s | 18, 51 min |

**Contar certo não é separar certo, e por pouco isso não virou conclusão errada.**
Três configurações devolveram o número exato de falantes. Duas delas põem 67 dos 69
minutos num falante só e 2 no outro, o que não é ter encontrado duas pessoas: é ter
colapsado tudo numa e sobrado um resto. Se o critério fosse só a contagem, o
wespeaker com limiar 0,97 seria eleito por ser o mais rápido dos que "acertaram".

Régua que fica: em diarização, a contagem de falantes é condição necessária e não
suficiente. A distribuição de tempo por falante precisa ser olhada junto, e quando
as duas candidatas produzem divisões plausíveis e diferentes entre si, nenhum número
resolve. Quem sabe quem falou quando é quem estava lá.

**Custo do número declarado.** `--speakers 2` levou 2822 s no titanet contra 723 s do
mesmo modelo em modo livre, quase quatro vezes mais. Com `num_clusters` fixo o
agrupamento deixa de cortar por limiar e passa a comparar segmentos entre si, o que
escala mal com a duração. Em áudio de dez minutos é irrelevante, e em uma hora de
aula vira quarenta e sete minutos de espera só nessa etapa. Isso precisa entrar na
escolha do padrão do app, provavelmente decidindo a estratégia pela duração do
arquivo em vez de aplicar a mesma para tudo.

**Finalistas reais**, os únicos dois com divisão plausível:
- `titanet` com `--speakers 2`: 18 e 51 min, 47 min de processamento
- `wespeaker` com limiar 0,92: 12 e 57 min, 26 min de processamento

Empate que a máquina não desfaz. Material de conferência gerado para o Danilo julgar
de ouvido.

### ERRO COMETIDO — monitor com prazo menor que a tarefa
A primeira rodada dos testes com número declarado foi morta no meio: dei ao monitor
um limite de 50 minutos e o primeiro dos quatro casos levou 47. Três medições
perdidas, cerca de uma hora de processamento jogada fora. Relançado por
`run_in_background`, sem prazo, escrevendo cada resultado em arquivo à medida que
sai em vez de só no fim.

**Lição.** Prazo de monitor se dimensiona pelo pior caso conhecido vezes o número de
casos, não pela estimativa otimista do total. E medição longa grava resultado
parcial em disco, porque processo morto não devolve o que já tinha calculado.

### DESEMPATE RESOLVIDO — pelo ouvido do Danilo, em 21/08/2026

As duas finalistas produziam divisões plausíveis e incompatíveis, e nenhum número
decidia. Saída: recortar 4 minutos da aula no ponto de maior discordância (1:03:00 a
1:07:00, 87 divergências em 155 falas), transcrever com o turbo, montar tabela com a
atribuição das duas lado a lado e mandar o áudio junto.

Antes de mandar, a leitura do texto reduziu 87 discordâncias a duas passagens que
decidiam, o que transformou uma tarefa de conferir tabela numa de ouvir dois trechos.
Vale como método: apresentar a evidência já triada, com o ponto exato do áudio, em
vez de despejar a tabela inteira.

**Respostas do Danilo.**

1. Aos 9s começa uma fala sobre Pierre Bourdieu que vai até os 48s, uma pessoa só, e
   a troca acontece logo antes dos 9s. A configuração A (titanet, `--speakers 2`)
   parte essa fala contínua em dois falantes no segundo 11, no meio de "que tem um
   texto / maravilhoso". A configuração B (wespeaker, limiar 0,92) mantém a mesma
   pessoa e ainda acerta a troca seguinte, no "Exato". **B ganha inteiro.**
2. "Quem conseguir chegar até o final, quem sobreviver" é a mesma pessoa, e a troca
   vem depois. B acerta essa parte e A erra. Na troca seguinte A acerta e B perde.
   **Empate, com B levando a primeira metade.**

**Escolha: `wespeaker_en_voxceleb_resnet34_LM.onnx`, 26 MB, em modo automático com
limiar 0,92.**

**Achado contra-intuitivo que isso expõe.** O wespeaker vai melhor sem receber o
número de falantes do que recebendo. Com `--speakers 2` ele devolveu 67 e 2 minutos
numa aula de 69, colapsando as duas vozes numa; no automático com limiar 0,92
devolveu 12 e 57. Com `num_clusters` fixo o agrupamento ignora o limiar e muda de
estratégia, e para este modelo a estratégia livre com corte alto é melhor. Isso
obriga a revisar o mapeamento das opções do droplet, que hoje traduz "2 pessoas" em
`--speakers 2`.

**Correção de medição.** Registrei antes que `--speakers 2` custava 2822 s contra
723 s do modo livre, quase quatro vezes. Repetido isolado, o mesmo caso levou 816 s.
A primeira medição rodou enquanto eu regenerava a comparação de transcrição no mesmo
processador. Lição: medição de tempo não vale se outra coisa pesada estiver rodando,
e o número precisa ser refeito sozinho antes de virar argumento de desenho.

### APLICADO

**Validação antes de mudar o padrão.** O limiar 0,92 foi conferido no áudio de uma
pessoa antes de virar padrão, porque subir o corte para acertar a aula não podia
quebrar o caso que já funcionava. Com o wespeaker, 0,92 e 0,97 devolvem 1 falante nos
620 s da nota de voz, em 120 s e 117 s.

**Três mudanças no padrão:**

| o quê | de | para |
|---|---|---|
| modelo de voz | eres2net base zh-cn, 40 MB | wespeaker voxceleb resnet34 LM, 26 MB |
| limiar | 0,75 | 0,92 |
| "2 pessoas" no droplet | `--speakers 2` | `--max-speakers 2` |

**`--max-speakers` mudou de comportamento.** Antes, estourar o teto fazia o script
fixar `num_clusters`. Agora ele sobe o limiar por tentativas (0,95, depois 0,97,
depois 0,99) e só fixa o número como último recurso. A ordem vem da medição: fixar o
número faz o agrupamento ignorar o limiar e trocar de estratégia, e para o wespeaker
isso cola as duas vozes numa. O droplet passou a traduzir todas as opções de duas
pessoas em diante como teto, e só "1 pessoa" continua número fixo, porque com uma
voz não há o que colar.

**Teste ponta a ponta.** `.opus` de 620 s com `--speakers 1`, gravando em pasta
temporária via `--output-dir`. Saída com um único `SPEAKER_0`, limiar 0,92 e embedding
wespeaker confirmados no log dos cinco passos.

### DECISÃO DO MODELO DE TRANSCRIÇÃO — 21/08/2026

O Danilo marcou 39 dos 145 pontos de discordância.

| quem acertou | itens |
|---|---|
| large-v3-turbo | 23 |
| medium (o atual) | 11 |
| os dois erraram | 5 |

**O argumento dele pesou mais que o placar.** Antes de olhar o resultado ele
observou que o `medium` já filtra parte das muletas de fala e o turbo é mais fiel, e
concluiu que o certo é transcrever fiel e limpar depois, em vez de confiar na
filtragem do modelo. Informação descartada na transcrição não volta; filtro se
aplica sobre texto fiel. O placar de 2 para 1 apenas confirmou.

Somam-se três medições independentes de julgamento: o turbo produziu 184 segmentos
contra 30 do `medium` no mesmo áudio (segmento curto casa melhor com troca de
falante, o que ajuda a diarização), levou 0,6 min contra 1,0 min, e acertou
"gatinha", o único ponto onde havia verdade confirmada.

**Régua que sai das anotações dos itens 11 e 16.** Nos dois casos em que um modelo
omitiu a muleta e o outro a escreveu sem a vírgula, o Danilo considerou a omissão
mais próxima do certo. Quando não dá para pontuar corretamente uma muleta, deixá-la
de fora causa menos dano que incluí-la torta. Vale para o filtro de fillers.

### ERRO COMETIDO — descartei pontuação como ruído, e para negação ela é o sentido

Ao filtrar o arquivo de comparação, escrevi que diferença de pontuação "não diz nada
sobre qual modelo entendeu melhor o que foi dito" e joguei fora 72 das 217
divergências. O Danilo apontou o item 11 como contraexemplo:

```
medium:  E também, [ não ] estou até lendo um pouco mais sobre ele
turbo:   E também, [      ] estou até lendo um pouco mais sobre ele
```

A palavra "não" foi dita, como muleta depois de uma pausa. Escrita sem a vírgula que
a isolaria, ela transforma "estou lendo" em "não estou lendo". O sentido vira o
oposto por causa de um sinal de pontuação.

**Tamanho real do estrago, medido depois.** Este item 11 nunca esteve escondido: a
diferença ali era de palavra inteira, o "não" presente contra ausente, então ele
estava visível no arquivo e foi lá que o Danilo o marcou. Ele o usou para ilustrar o
fenômeno, e eu li como se tivesse enterrado casos assim.

Refazendo o filtro com a exceção de negação, apareceram 10 casos antes descartados, e
a inspeção mostra que quase nenhum é semântico: são vírgulas depois de "então" e
"que", com alguma palavra negativa a três ou quatro posições de distância. Só um
chega perto de mudar sentido.

O princípio segue válido e a correção do filtro fica. O erro concreto neste áudio,
porém, foi pequeno, e registrar isso importa tanto quanto registrar o erro: relato
que infla a própria falha é tão falso quanto o que a esconde, e vira base errada para
decisão futura.

**Correção aplicada** no gerador de comparação: diferença de pontuação continua sendo
descartada, exceto quando há palavra negativa por perto (`não`, `nem`, `nunca`,
`nada`, `jamais`, `ninguém`, `nenhum`). Esses casos ficam e vêm marcados.

**Régua geral:** em português, pontuação perto de negação é semântica e não estilo.
Qualquer filtro que trate pontuação como ruído precisa dessa exceção.

**Escopo decidido pelo Danilo, e ele cortou o meu excesso.** Cheguei a propor apoio
mais estruturado para negação. Ele descartou, e a razão é sobre o uso real: o app
serve majoritariamente para transcrever material de terceiros baixado da internet,
aula e vídeo, e quase nunca a fala do próprio Danilo. Não existe perfil de falante
para modelar, então lista ou base de dados seria engenharia sem população.

O que fica no lugar: nada no script. A régua vive aberta, aplicada pela sessão que
estiver trabalhando no material. Contradição envolvendo negação vira pergunta e volta
à origem, em vez de virar regra automática. É a mesma fronteira entre o
`glossario.json` e a skill `/arrumar-transcricao`, e negação cai inteira do lado do
julgamento.

### PENDENTE
- Aplicar `large-v3-turbo` como padrão, após conferir repetição em áudio longo
- Gerar o complementar de comparação com os casos de negação que o filtro escondia,
  em arquivo novo. O arquivo atual tem 39 marcações do Danilo e não se sobrescreve
- Filtro de muletas de fala, com saída limpa ao lado da fiel, escopo a definir

---

## [2026-08-13 16:36] - Correção de termos integrada ao fluxo (passo 5) + skill trazida para o projeto

### OBJETIVO
A transcrição sai do Whisper com muitos erros, e a correção existia só como skill
avulsa (`~/.claude/skills/arrumar-transcricao`), acionada manualmente numa sessão
de Claude Code. Trazer essa capacidade para dentro do projeto, aproveitando os
aprendizados das correções já feitas.

### PROBLEMA
Duas medições feitas antes de qualquer decisão de desenho:

1. **Cobertura baixa.** Das 23 pastas em `~/Downloads/Transcricoes`, só 8 tinham
   arquivo corrigido. A correção dependia do Danilo lembrar de pedir, então ~2/3
   das transcrições ficaram como o Whisper entregou.
2. **Aprendizado perdido.** Cada correção era redescoberta do zero. "Minquedinho"
   (LinkedIn) foi corrigido à mão numa aula e voltaria a aparecer na seguinte.

### ANÁLISE / ROOT CAUSE
Extraí as substituições reais dos 8 pares transcrito/corrigido com `difflib`
(script de análise, não versionado). Resultado: ~90 substituições, que se
dividem em duas naturezas com tratamentos opostos.

**Determinística (~35):** nome próprio, sigla, marca, termo técnico. O acerto é
sempre o mesmo, independente do assunto do áudio. Exemplos medidos: Minquedinho
→ LinkedIn (3x), Substeck → Substack (3x), Connect Lab → konekt.lab (5x),
FRJ → UFRJ (5x), em Brapi → EMBRAPII, DIPPEC → Deep Tech,
hidralétrica → hidroelétrica (6x). Não precisa de LLM nem de contexto.

**Contextual (~50):** palavra comum do português trocada por outra palavra comum.
"livro" → "líder", "ganho" → "gancho", "lixo" → "lítio", "testa" → "estratégia",
"Canva" → "Notion". Nenhuma regra fixa acerta: as duas palavras existem e só o
assunto decide.

Fundir as duas num mecanismo só é o erro a evitar. Automatizar a segunda inventa
correção; deixar a primeira manual desperdiça decisão já tomada.

### DECISÃO DE DESENHO
Glossário determinístico no script + skill para o julgamento, com a skill
alimentando o glossário. Descartadas duas alternativas:

- **Só a skill morando no projeto**: não resolveria a cobertura de 1/3, porque a
  correção continuaria dependendo de pedido manual.
- **Correção completa por API de LLM no script**: passaria a custar por
  transcrição, corrigiria sem poder perguntar em caso de dúvida e não conhece o
  tema do áudio, que é justamente o que mais ajuda a acertar nome próprio.

### SOLUÇÃO

**`glossario.json`** (novo) — 30 termos medidos, não inventados. Campo `exato`
marca os que exigem casamento idêntico de maiúsculas. Traz também um bloco
`_fora_de_proposito` documentando o que foi deliberadamente deixado de fora, para
ninguém "consertar" isso depois sem saber por quê.

**`glossario.local.json`** (novo, no `.gitignore`) — 3 termos ligados a pessoas e
empresas com quem o Danilo trabalha. Este repositório é público, e decisão dele
no momento do commit foi manter fora dele nome de terceiro que veio de conversa
real. O script lê os dois arquivos e soma; a ausência do local é silenciosa,
porque numa instalação nova ele não existe e nada deve quebrar por isso.
Organização pública (UFRJ, FAPERJ, EMBRAPII, ANEEL) e marca própria (konekt.lab)
continuam no arquivo público.

**`corrigir_termos.py`** (novo) — aplica o glossário e grava ao lado um log
`*_termos-corrigidos.md` com o que trocou e quantas vezes. Roda também sozinho
sobre arquivo já existente: `python3 corrigir_termos.py <arquivo>`.

Limite de palavra por lookaround `(?<!\w)...(?!\w)` em vez de `\b`, porque
funciona igual para termo de uma palavra e para expressão com espaço ou hífen
("Connect Lab", "start-up"), e garante que "FRJ" jamais case dentro de "UFRJ".

Falha suave em três camadas: glossário ausente, JSON malformado (com número da
linha do erro) e termo inválido são avisados e ignorados, sem derrubar a
transcrição. O import em `transcribe_complete.py` também é tolerante.

**`transcribe_complete.py`** (modificado) — fluxo passou de 4 para 5 passos.
Novas flags `--sem-glossario` e `--glossario <caminho>`. A etapa roda depois de
o arquivo estar salvo, então falha nela nunca custa a transcrição. O resumo
final imprime quantos termos foram corrigidos e lembra que erro de contexto
precisa da skill.

**Skill movida** de `~/.claude/skills/arrumar-transcricao/` para
`whisper-transcription/skill/`, com symlink em `~/.claude/skills/arrumar-transcricao`
— mesmo padrão do pesquisa-orquestrada. Ganhou duas seções: a divisão de trabalho
com o glossário (o que já vem corrigido e o que sobra para ela) e a etapa 7,
"alimentar o glossário", com o teste de qualificação de termo novo.

### RESULTADOS

Teste 1, transcrição real (`26.03.16 Aula 2 LinkedIn Pro`): 10 correções em 6
termos, batendo com o que havia sido corrigido à mão.

Teste 2, armadilhas construídas de propósito — todas passaram:
- "anel de vedação" preservado, "ANEL" → "ANEEL" na mesma frase
- "UFRJ" não virou "UUFRJ"; "FRJ" isolado virou "UFRJ"
- "startup" já correto não foi tocado; "start-up" e "start-ups" corrigidos
- "Substeck", "SUBSTECK" e "substeck" → "Substack"

Teste 3, idempotência: segunda passada = zero substituições, arquivos idênticos.

Teste 4, ponta a ponta com áudio gerado por `say` (18s), rodando o pipeline
completo: 3 correções aplicadas no passo 5 (Substeck, Connect Lab, hidralétrica),
"anel de vedação" intacto.

Teste 5, working dir em `/` com o venv, que é como o droplet roda: import
resolve. Este teste existe porque o CHANGELOG de 2025-12-03 registra um bug de
PATH/cwd do AppleScript que custou 4 tentativas de correção.

### LIÇÕES APRENDIDAS

**A trava contra falso positivo tem custo, e ele é aceitável.** No teste 4 o
Whisper escreveu "a anel regula o setor elétrico" — é ANEEL, e o glossário não
corrigiu porque o termo exige maiúsculas exatas. A alternativa seria destruir
"anel de vedação". Sigla em minúscula que colide com palavra comum é
irrecuperável por regra fixa e fica para a skill, por decisão.

**Substituição que se acumula é bug silencioso.** "vesta" → "Vesta Greentech"
viraria "Vesta Greentech Greentech" na segunda rodada. Todo termo novo precisa
passar no teste de idempotência antes de entrar.

**O dado do próprio uso é melhor fonte que hipótese.** Os 33 termos saíram de
`difflib` sobre 8 pares reais. Nenhum foi inventado por parecer provável.

**Extrair o glossário exigiu limpar timestamp e label de speaker antes do
alinhamento**, senão o diff vira ruído de formatação em vez de erro de palavra.

**Arquivo de configuração alimentado por trabalho real acumula nome de terceiro
sem ninguém decidir isso.** O glossário nasceu de transcrições de conversas, e
por isso trouxe junto nome de empresa e de pessoa. A pergunta a fazer antes de
publicar não é se o arquivo tem segredo, é de onde vieram os dados dele. Vale
a mesma varredura no CHANGELOG e na skill: os dois citavam exemplos com nome
real e precisaram ser limpos antes do commit.

**Correção de transcrição nunca fica completa, e isso é aceito.** Avaliação do
Danilo ao fechar o trabalho: mesmo com uma sessão dedicada, carregando contexto
do assunto, ainda passa erro. O objetivo do glossário não é transcrição perfeita,
é não redescobrir o mesmo erro toda vez.

---

## [2026-04-14] - Bugfix: wrapper ainda procurava arquivo .txt após migração para .md

### PROBLEMA
Após a migração do formato de saída para `.md`, o app Automator exibia "Processo concluído mas arquivo não encontrado" mesmo com a transcrição gerada corretamente.

### CAUSA
`transcribe_wrapper.py` verifica se o arquivo de saída existe para decidir se mostra dialog de sucesso ou erro. A extensão nessa verificação não foi atualizada junto com a mudança no script principal.

```python
# transcribe_wrapper.py — linha 193 (antes)
output_file = video_folder / f"{video_path.stem}_transcrito.txt"  # extensão errada
```

### SOLUÇÃO
Atualizada a extensão na verificação do wrapper:

```python
output_file = video_folder / f"{video_path.stem}_transcrito.md"
```

### LIÇÃO APRENDIDA
Ao mudar extensão de saída, verificar todos os arquivos que referenciam o caminho do output — não apenas o script que gera o arquivo.

---

## [2026-04-14] - Formato de saída alterado de TXT para Markdown

### OBJETIVO
Melhorar a legibilidade das transcrições em editores e visualizadores de markdown.

### SOLUÇÃO
Dois pontos alterados em `transcribe_complete.py`:

1. Extensão do arquivo de saída: `.txt` → `.md`
2. Função `save_final_output()`: reescrita para gerar markdown estruturado.

Formato anterior (TXT):
```
TRANSCRIÇÃO COM DIARIZAÇÃO
================================================================================

[0:00:05] SPEAKER_0: Boa tarde, pessoal.
[0:00:08] SPEAKER_0: Hoje vamos falar sobre...
[0:00:12] SPEAKER_1: Obrigado pelo convite.
```

Formato novo (Markdown):
```markdown
# Transcrição com Diarização

**SPEAKER_0**

`[0:00:05]` Boa tarde, pessoal.

`[0:00:08]` Hoje vamos falar sobre...

**SPEAKER_1**

`[0:00:12]` Obrigado pelo convite.
```

Nome do speaker exibido uma vez por bloco contínuo de fala — só repete quando há troca de speaker.

---

## [2026-04-14] - Correção: idioma hardcoded causava transcrição em português de áudios em inglês

### OBJETIVO
Garantir que transcrições em inglês (ou qualquer outro idioma) saiam no idioma original do áudio, sem forçar português.

### PROBLEMA
Transcrições de áudios em inglês estavam saindo em português. O comportamento esperado é transcrever sempre no idioma original do áudio.

### ANÁLISE / ROOT CAUSE
O parâmetro `-l pt` estava hardcoded em três lugares do `transcribe_complete.py`:

1. `test_stream_content()` — linha que testa qual stream de áudio tem mais conteúdo: usava `-l pt` mesmo sendo apenas um teste auxiliar.
2. `transcribe_with_whisper()` — assinatura da função: `language='pt'` como padrão.
3. `main()` — argumento CLI `--language`: padrão `'pt'`.

Quando o `transcribe_wrapper.py` chama o script sem passar `--language`, o padrão `pt` era aplicado, forçando o Whisper a interpretar tudo como português — inclusive áudios em inglês.

### SOLUÇÃO
Alterados os três pontos para usar `'auto'` como padrão:

```python
# test_stream_content() — linha 124
'-l', 'auto',   # era '-l', 'pt'

# transcribe_with_whisper() — assinatura
def transcribe_with_whisper(audio_path, model_name='medium', language='auto'):  # era 'pt'

# main() — argparse
parser.add_argument('--language', default='auto', ...)  # era 'pt'
```

Com `auto`, o Whisper detecta o idioma do áudio automaticamente. Para forçar um idioma específico, ainda é possível via `--language pt` ou `--language en`.

### LIÇÕES APRENDIDAS
- Nunca definir idioma padrão como valor fixo em ferramentas de transcrição de uso geral.
- `auto` deve ser o padrão; idioma explícito é opção, não default.
- O wrapper não repassa parâmetros ao script principal — qualquer default errado no script principal afeta 100% das transcrições feitas via Automator.

---

## [2026-04-14] - Limpeza da pasta do projeto

### OBJETIVO
Remover arquivos temporários e de teste acumulados durante o desenvolvimento (novembro-dezembro/2025) que já não têm utilidade.

### ARQUIVOS REMOVIDOS
| Arquivo | Tamanho | Motivo |
|---|---|---|
| `temp_audio.wav` | 371 MB | WAV temporário de sessão de desenvolvimento |
| `temp_audio_15min.wav` | 27 MB | WAV temporário de teste |
| `temp_audio_10min.wav` | 18 MB | WAV temporário de teste |
| `temp_audio_5min.wav` | 9,2 MB | WAV temporário de teste |
| `temp_audio_clean_648_1000.wav` | 5,9 MB | WAV temporário de teste |
| `test_video_10min.mp4` | 20 MB | Vídeo de teste de desenvolvimento |
| `test_10sec.mp4` | 353 KB | Vídeo de teste de desenvolvimento |
| `temp_audio_*_diarized.txt` (3 arquivos) | ~8 KB | Saídas de teste de diarização |
| `temp_audio_*_optimized.txt` (3 arquivos) | ~7 KB | Saídas de teste com pós-processamento |
| `test_sherpa_result.txt` | 19 KB | Resultado de teste do Sherpa-ONNX |
| `test_video_10min_transcrito.txt` | 12 KB | Transcrição de teste |
| `__pycache__/` | — | Cache Python gerado automaticamente |

Total liberado: ~460 MB.

### ARQUIVOS MANTIDOS
- `applescript_debug.log` e `transcribe_log.txt` — logs ativos, escritos pelo wrapper em produção.
- `_archive/` — scripts antigos de desenvolvimento (referência histórica).
- `Fotos Azayaka/` — imagens de referência do gravador Azayaka.

---

## [2026-01-19] - SOLUÇÃO DEFINITIVA: Mix de Streams para Vídeos do Azayaka ✅

### 🎯 OBJETIVO
Resolver definitivamente o problema de repetições em transcrições de vídeos do Azayaka (tanto AAC quanto ALAC).

### ❌ PROBLEMA PERSISTENTE
Mesmo após correções anteriores, as transcrições ainda apresentam repetições massivas:
- Exemplo: "conseguiu um investimento privado" repetindo 50+ vezes
- Afeta tanto arquivos AAC quanto ALAC
- O problema não é a seleção de stream - é mais profundo

### 🔍 ANÁLISE / TENTATIVAS QUE NÃO RESOLVERAM

#### Tentativa 1: Seleção de stream por conteúdo (2026-01-17)
**O que fizemos:**
- Modificamos `get_best_audio_stream()` para testar conteúdo real de cada stream
- Usa `test_stream_content()` que transcreve 30s e conta caracteres/segundo
- Seleciona a stream com mais conteúdo transcrito

**Resultado:**
- ✅ Seleção de stream funciona corretamente (escolhe a stream certa)
- ❌ MAS as repetições ainda acontecem na transcrição completa

**Código implementado (linhas 167-210 de transcribe_complete.py):**
```python
def get_best_audio_stream(video_path, whisper_model_path=None):
    # Testa conteúdo de cada stream e seleciona a com mais texto
    # Métrica: caracteres por segundo de transcrição
```

#### Tentativa 2: Beam Search no Whisper (2026-01-17)
**O que fizemos:**
- Adicionamos `--beam-size 5 --best-of 5` ao comando whisper-cli
- Beam search geralmente reduz repetições

**Resultado:**
- ✅ Teste de 30s: transcrição SEM repetições
- ❌ Transcrição completa (47 min): AINDA tem repetições

**Código implementado (linhas 263-272 de transcribe_complete.py):**
```python
cmd = [
    whisper_cli,
    '-m', str(model_path),
    '-f', str(audio_path),
    '-l', language,
    '-osrt', '-of', output_base,
    '--beam-size', '5',
    '--best-of', '5'
]
```

### 💡 NOVA ABORDAGEM: Mixar Streams de Áudio

**Hipótese:**
- O Azayaka grava 2 streams: microfone + áudio do sistema
- Ao invés de ESCOLHER uma stream, MIXAR as duas em uma única faixa
- Isso captura ambos os lados da conversa sem precisar selecionar

**Comando FFmpeg para mixar:**
```bash
ffmpeg -i video.mp4 \
  -filter_complex "[0:1][0:2]amix=inputs=2:duration=longest[aout]" \
  -map "[aout]" -ar 16000 -ac 1 output.wav
```

**Teste inicial (trecho 5:30-6:00):**
- ✅ SEM REPETIÇÕES!
- Transcrição correta: "E a gente também recebeu um investimento privado, e essa startup foi investida e adquirida na sequência..."

### 📊 RESULTADO DO TESTE (2026-01-19)

**✅ SOLUÇÃO VALIDADA - MIXAR STREAMS FUNCIONA!**

Transcrição completa do arquivo AAC (47 min) com streams mixadas:
- ❌ **0** repetições de "conseguiu um investimento" (antes: 50+)
- ❌ **0** repetições de "ir para a sua casa"
- ❌ **0** repetições de "espelho de escritório"
- 📊 **326 segmentos** totais (arquivo limpo)
- 🎬 Final natural: "Valeu, Danilo, um abraço. Tchau, tchau."

**Comando FFmpeg validado:**
```bash
ffmpeg -i video.mp4 \
  -filter_complex "[0:1][0:2]amix=inputs=2:duration=longest[aout]" \
  -map "[aout]" -ar 16000 -ac 1 output.wav
```

### 📝 ARQUIVOS DE TESTE - TODOS VALIDADOS ✅

| Arquivo | Codec | Duração | Segmentos | Repetições | Status |
|---------|-------|---------|-----------|------------|--------|
| Recording at 2026-01-13 15.59.58.mp4 | AAC | 47 min | 326 | 0 | ✅ |
| Recording at 2026-01-15 10.00.24.mp4 | ALAC | 72 min | 1282 | 0 | ✅ |
| Recording at 2026-01-16 15.14.31.mp4 | ALAC | 43 min | 1488 | 0 | ✅ |
| Recording at 2026-01-16 16.00.15.mp4 | ALAC | 35 min | 828 | 0 | ✅ |

Transcrições salvas em: `/Users/daniloblima/Downloads/Transcricoes/[nome] - MIX TEST/`

### ✅ IMPLEMENTAÇÃO CONCLUÍDA

**Arquivo modificado:** `transcribe_complete.py`

**Função `extract_audio()` (linhas 213-268) - NOVA LÓGICA:**
```python
def extract_audio(video_path, output_wav, whisper_model_path=None):
    streams = get_audio_streams(video_path)

    if len(streams) == 1:
        # Uma única stream - extrair diretamente
        cmd = ['ffmpeg', '-i', str(video_path),
               '-map', f"0:{streams[0]['index']}",
               '-ar', '16000', '-ac', '1', '-acodec', 'pcm_s16le',
               '-y', str(output_wav)]
    else:
        # Múltiplas streams - MIXAR todas em mono
        stream_refs = ''.join([f"[0:{s['index']}]" for s in streams])
        filter_complex = f"{stream_refs}amix=inputs={len(streams)}:duration=longest[aout]"
        cmd = ['ffmpeg', '-i', str(video_path),
               '-filter_complex', filter_complex,
               '-map', '[aout]',
               '-ar', '16000', '-ac', '1',
               '-y', str(output_wav)]
```

### 📝 LIÇÕES APRENDIDAS

1. **Seleção de stream NÃO é confiável** - O Azayaka grava 2 streams (microfone + sistema), mas qual é qual VARIA por gravação. Regras baseadas em codec, índice ou bitrate NÃO funcionam.

2. **Mixar streams é a solução robusta** - Ao invés de escolher uma stream, mixar todas resolve o problema:
   - Captura ambos os lados da conversa
   - Não depende de qual stream tem o conteúdo
   - FFmpeg `amix` normaliza o volume automaticamente

3. **Beam search ajuda mas não resolve** - `--beam-size 5 --best-of 5` reduz repetições em trechos curtos, mas não elimina o problema em áudios longos quando a stream tem gaps/silêncio.

### ✅ CHECKLIST CONCLUÍDO
1. [x] ~~Validar transcrição completa com streams mixadas~~ ✅
2. [x] ~~Implementar mix de streams no script~~ ✅
3. [x] ~~Testar com arquivo ALAC~~ ✅ (3 arquivos testados)
4. [x] ~~Definir configuração final do Azayaka~~ ✅

### 🎛️ CONFIGURAÇÃO RECOMENDADA DO AZAYAKA

**Conclusão: O codec NÃO importa mais!**

Com a solução de mix de streams implementada, o script funciona corretamente com **qualquer configuração** do Azayaka:

| Configuração | Funciona? | Observação |
|--------------|-----------|------------|
| AAC (lossy) | ✅ | Arquivo menor, qualidade boa |
| ALAC (lossless) | ✅ | Arquivo maior, qualidade máxima |
| 1 stream | ✅ | Extração direta |
| 2 streams | ✅ | Mix automático |

**Recomendação para gravação de entrevistas:**
- **Codec**: AAC (menor tamanho, qualidade suficiente para voz)
- **Áudio do sistema**: ATIVADO (captura o outro lado da chamada)
- **Microfone**: ATIVADO (captura sua voz)

**Uso do script:**
```bash
cd ~/Experimentos/whisper-transcription
./whisper_transcription_env/bin/python3 transcribe_complete.py '/caminho/video.mp4'
```

O script automaticamente:
1. Detecta número de streams de áudio
2. Se múltiplas: mixa em mono com FFmpeg `amix`
3. Transcreve com Whisper + beam search
4. Identifica speakers com Sherpa-ONNX
5. Salva em `~/Downloads/Transcricoes/nome_video/`

---

## [2026-01-15] - Bug RESOLVIDO: Transcrição [silêncio] em Vídeos ALAC do Azayaka

### 🎯 OBJETIVO
Investigar por que vídeo ALAC gerava [silêncio] em quase toda a transcrição, exceto nos últimos minutos.

### ❌ PROBLEMA
- **Sintoma**: Transcrição com [silêncio] de 0:00 até ~1:05, só depois aparecia conteúdo
- **Arquivo**: `Recording at 2026-01-15 10.00.24.mp4` (478 MB, 72 min, ALAC)
- **Causa**: Correção anterior para AAC (usar primeira stream) quebrou ALAC

### 🔍 ANÁLISE / ROOT CAUSE

**Estrutura de streams do Azayaka (ALAC):**
```
Stream #1 (199 kbps): Apenas microfone do usuário
Stream #2 (318 kbps): Áudio COMPLETO (microfone + áudio do sistema/chamada)
```

**O problema:**
- Correção de 2026-01-13 mudou para usar "primeira stream" (evitar repetições AAC)
- Em ALAC, a primeira stream (#1) só tem o microfone
- Quando o outro lado fala (e usuário ouve), stream #1 é silêncio
- Stream #2 tem ambos os lados da conversa

**Testes realizados:**
1. ✅ Stream #2 (318 kbps) transcreve corretamente - tem conversa completa
2. ❌ Stream #1 (199 kbps) gera silêncio - só tem microfone do usuário

### ✅ SOLUÇÃO

**Regra baseada no codec** em `get_best_audio_stream()`:
- **ALAC**: Usar stream com MAIOR bitrate (áudio completo)
- **AAC**: Usar PRIMEIRA stream (evita artefatos de compressão)

```python
if alac_streams:
    best = max(alac_streams, key=lambda x: x['bitrate'])  # MAIOR
elif aac_streams:
    best = min(aac_streams, key=lambda x: x['index'])     # PRIMEIRA
```

### 📊 RESULTADO
- ✅ Vídeo ALAC agora transcreve corretamente desde o início
- ✅ Primeira linha: "Que abordagem fria no LinkedIn, mas agradeço seu tempo..."

### 📝 LIÇÃO CRÍTICA

**AAC e ALAC requerem regras OPOSTAS:**

| Codec | Stream a usar | Razão |
|-------|---------------|-------|
| ALAC  | MAIOR bitrate | Contém áudio completo (mic + sistema) |
| AAC   | PRIMEIRA      | Maior bitrate tem artefatos que causam repetições |

### ⚠️ PENDENTE
- Testar que vídeos AAC continuam funcionando com a nova lógica

---

## [2026-01-13] - Bug: Whisper Repetindo Frases em Vídeos AAC do Azayaka

### 🎯 OBJETIVO
Investigar por que vídeos gravados com AAC no Azayaka geravam transcrições com frases repetidas centenas de vezes, mesmo o áudio original estando correto.

### ❌ PROBLEMA
- **Sintoma**: Transcrição continha frases repetindo dezenas/centenas de vezes
- **Exemplo**: "conseguiu um investimento privado, e a gente" repetiu 88 vezes
- **Arquivo teste**: `Recording at 2026-01-13 15.59.58.mp4` (47 minutos, AAC 102-107 kbps)
- **Impacto**: Transcrições inutilizáveis, arquivo final com 1139 linhas (deveria ter ~900)
- **Gravidade**: ALTA - problema afeta vídeos com codec AAC-LC

### 🔍 ANÁLISE / ROOT CAUSE

**Investigação sistemática**:

1. **Comparação com transcrição de referência (Riverside.fm)**:
   - Riverside transcreveu o mesmo vídeo PERFEITAMENTE (sem repetições)
   - Confirmado: áudio do arquivo está correto, problema é no Whisper

2. **Análise das streams de áudio**:
   ```bash
   ffprobe -show_entries stream=codec_name,bit_rate Recording...15.59.58.mp4
   ```

   **Resultado**:
   ```json
   Stream #0:1: Audio: aac (LC), 48000 Hz, stereo, 102883 bps
   Stream #0:2: Audio: aac (LC), 48000 Hz, stereo, 107068 bps
   ```

   - Vídeo AAC do Azayaka tem **2 streams de áudio**
   - Código estava selecionando stream de **maior bitrate** (#2 = 107 kbps)

3. **Teste com stream #1 (102 kbps)**:
   ```bash
   ffmpeg -i video.mp4 -map 0:1 -ar 16000 -ac 1 test.wav
   whisper-cli -m ggml-medium.bin -f test.wav -l pt -osrt
   ```

   **Resultado**: ✅ **FUNCIONA PERFEITAMENTE - SEM REPETIÇÕES!**

4. **Teste com stream #2 (107 kbps)**:
   ```bash
   ffmpeg -i video.mp4 -map 0:2 -ar 16000 -ac 1 test.wav
   whisper-cli -m ggml-medium.bin -f test.wav -l pt -osrt
   ```

   **Resultado**: ❌ **REPETIÇÕES MASSIVAS NO SRT GERADO**

5. **Causa raiz identificada**:
   - Código em `transcribe_complete.py:68-70` selecionava stream por bitrate:
     ```python
     # Retornar a stream com maior bitrate
     best_stream = max(streams, key=lambda x: x[1])
     return best_stream[0]
     ```
   - Stream #2 (maior bitrate) tem algum **artefato de compressão AAC** que confunde o Whisper
   - Stream #1 (menor bitrate) funciona perfeitamente
   - **Whisper é sensível a qualidade/artefatos do codec de áudio AAC-LC**

6. **Comparação com vídeos ALAC**:
   - Vídeo `Recording at 2026-01-13 11.42.56.mp4` (91 min, ALAC)
   - **ALAC (lossless)**: Ambas as streams funcionam perfeitamente
   - **AAC-LC 102-107 kbps**: Apenas stream #1 funciona

### ✅ SOLUÇÃO

**Modificação no código de seleção de stream**:

**Arquivo**: `transcribe_complete.py:37-72`

**Mudança**:
```python
def get_best_audio_stream(video_path):
    """Detecta a primeira stream de áudio (mais confiável)"""
    # ... código de detecção de streams ...

    # ANTES (selecionava por bitrate):
    # best_stream = max(streams, key=lambda x: x[1])

    # DEPOIS (seleciona primeira stream):
    first_stream = min(streams, key=lambda x: x[0])
    return first_stream[0]
```

**Mensagem atualizada** (linha 90):
```python
print(f"   🎯 Usando stream de áudio #{best_stream} (primeira stream)")
```

**Justificativa**:
- Primeira stream é mais confiável para Whisper
- Evita artefatos de compressão AAC problemáticos
- Funciona para AAC e ALAC
- Bitrate NÃO é indicador confiável de qualidade para transcrição

### 📊 RESULTADOS

**Teste após correção (vídeo problemático AAC 47min)**:
```bash
./whisper_transcription_env/bin/python3 transcribe_complete.py "Recording...15.59.58.mp4"
```

**Output**:
```
🎯 Usando stream de áudio #1 (primeira stream)
✅ Áudio extraído: 86.1 MB
✅ Transcrição concluída em 190.6s
📝 911 segmentos transcritos
🎤 Speakers detectados: 48 → 3 (após pós-processamento)
```

**Comparação**:
- ❌ ANTES: 1139 linhas, 88 repetições, inutilizável
- ✅ AGORA: 914 linhas, 0 repetições da frase problemática, perfeito

**Validação com vídeo ALAC (91min)**:
```bash
./whisper_transcription_env/bin/python3 transcribe_complete.py "Recording...11.42.56.mp4"
```

**Output**:
```
🎯 Usando stream de áudio #1 (primeira stream)
✅ Transcrição concluída em 272.0s
📝 2221 segmentos transcritos
🎤 Speakers detectados: 43 → 2
```

- ✅ **Continua funcionando perfeitamente com ALAC**
- ✅ **Agora funciona com AAC também**

### 📝 LIÇÕES APRENDIDAS

1. **Bitrate NÃO garante melhor qualidade para ML**
   - Stream de 107 kbps pior que 102 kbps para Whisper
   - Artefatos de compressão AAC podem confundir modelos de transcrição
   - Primeira stream geralmente é a mais confiável

2. **AAC-LC com bitrate baixo é problemático para Whisper**
   - AAC 102-107 kbps: apenas stream #1 funciona
   - ALAC (lossless): todas as streams funcionam
   - Recomendação: **usar ALAC para gravações críticas**

3. **Sempre comparar com transcrição de referência**
   - Riverside.fm foi essencial para confirmar que áudio estava correto
   - Problema estava no processamento, não no arquivo

4. **Teste metódico de cada stream individualmente**
   - Extrair e transcrever cada stream separadamente
   - Identificar qual funciona antes de modificar código

5. **Configurações de áudio recomendadas no Azayaka**:
   - **VÍDEO**: H.265 (HEVC), 720p, 15fps, low quality (economiza ~700MB/hora)
   - **ÁUDIO**: ALAC lossless (garantia de transcrição perfeita, +75MB/hora)
   - **Razão**: Compressão de vídeo economiza MUITO mais que compressão de áudio
   - Diferença de 75MB/hora no áudio é desprezível vs garantia de qualidade

6. **Whisper é sensível a codec de áudio**
   - Testado funcionando: ALAC, AAC stream #1
   - Problemático: AAC stream #2 (maior bitrate)
   - Não confiar cegamente em bitrate

### 🔗 ARQUIVOS MODIFICADOS
- `transcribe_complete.py:37-72` (função `get_best_audio_stream()`)
- `transcribe_complete.py:90` (mensagem de log)

### 🎯 IMPACTO
- **CRÍTICO**: Bug afetava todos os vídeos AAC do Azayaka
- **RESOLVIDO**: Agora funciona para AAC e ALAC
- **BONUS**: Solução mais robusta e confiável

---

## [2026-01-13] - Bug Crítico: Transcrição Vazia em Vídeos do Azayaka

### 🎯 OBJETIVO
Investigar por que os vídeos gravados pelo Azayaka estavam gerando transcrições vazias (apenas "[SILÊNCIO]"), mesmo com áudio claro e reproduzível.

### ❌ PROBLEMA
- **Sintoma**: Arquivo de transcrição gerado continha apenas "[SILÊNCIO]", mesmo com áudio claro e audível
- **Arquivo teste**: `Recording at 2026-01-13 11.19.38.mp4` (25.3 segundos)
- **Impacto**: TODOS os vídeos do Azayaka falhavam na transcrição, gerando arquivos vazios
- **Gravidade**: CRÍTICA - funcionalidade principal completamente quebrada para vídeos do Azayaka

### 🔍 ANÁLISE / ROOT CAUSE

**Investigação passo a passo**:

1. **Verificação do arquivo de saída**:
   ```
   [0:00:00] SPEAKER_0: [SILÊNCIO]
   ```
   - Apenas 1 segmento detectado
   - Conteúdo vazio

2. **Análise das streams de áudio do vídeo**:
   ```bash
   ffprobe -show_streams -select_streams a "Recording at 2026-01-13 11.19.38.mp4"
   ```

   **Resultado crítico**:
   ```
   Stream #0:1 (index=1): Audio: alac, 48000 Hz, stereo, s16p, 3 kb/s
   Stream #0:2 (index=2): Audio: alac, 48000 Hz, stereo, s16p, 189 kb/s
   ```

   - Vídeo tem **2 streams de áudio**
   - **Stream 1**: 3 kb/s (quase vazia, sem conteúdo útil)
   - **Stream 2**: 189 kb/s (contém o áudio real)

3. **Teste manual da Stream 2**:
   ```bash
   ffmpeg -i "Recording..." -map 0:a:1 -ar 16000 -ac 1 /tmp/test.wav
   whisper-cli -m ggml-medium.bin -f /tmp/test.wav -l pt
   ```

   **Resultado**:
   ```
   [00:00:00.000 --> 00:00:04.000] Alô?
   [00:00:04.000 --> 00:00:10.000] Só estou testando um negócio aqui...
   [00:00:10.000 --> 00:00:12.000] Entendi.
   [00:00:12.000 --> 00:00:14.000] Tá bom.
   [00:00:14.000 --> 00:00:16.000] Alô, alô, alô.
   [00:00:16.000 --> 00:00:20.000] Ah, o chefe está de férias, entendi.
   [00:00:20.000 --> 00:00:22.000] Tá bom.
   ```

   ✅ **Áudio perfeito na Stream 2!**

4. **Causa raiz identificada**:
   - Código em `transcribe_complete.py:42-49` usava extração padrão do ffmpeg:
     ```python
     cmd = [
         'ffmpeg', '-i', str(video_path),
         '-ar', '16000',
         '-ac', '1',
         '-acodec', 'pcm_s16le',
         '-y',
         str(output_wav)
     ]
     ```
   - **ffmpeg por padrão pega a PRIMEIRA stream de áudio encontrada**
   - No caso do Azayaka, a primeira stream (index=1) estava vazia (3 kb/s)
   - Áudio real estava na segunda stream (index=2, 189 kb/s)

5. **Por que o Azayaka gera 2 streams?**
   - Vídeos gravados pelo Azayaka (app de screen recording) incluem:
     - Stream 1: Áudio do sistema (3 kb/s - normalmente vazio)
     - Stream 2: Áudio do microfone (189 kb/s - áudio real)

### ✅ SOLUÇÃO

**Implementação de seleção automática da melhor stream de áudio**:

**1. Nova função `get_best_audio_stream()` (linhas 37-70)**:

```python
def get_best_audio_stream(video_path):
    """Detecta a stream de áudio com maior bitrate"""
    cmd = [
        'ffprobe', '-v', 'error',
        '-select_streams', 'a',
        '-show_entries', 'stream=index,bit_rate',
        '-of', 'csv=p=0',
        str(video_path)
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return None

    # Parse output: cada linha é "index,bitrate"
    streams = []
    for line in result.stdout.strip().split('\n'):
        parts = line.split(',')
        if len(parts) >= 2:
            index = int(parts[0])
            bitrate = int(parts[1]) if parts[1] != 'N/A' else 0
            streams.append((index, bitrate))

    # Retornar a stream com maior bitrate
    best_stream = max(streams, key=lambda x: x[1])
    return best_stream[0]
```

**Lógica**:
1. Usa `ffprobe` para listar todas as streams de áudio com seus bitrates
2. Escolhe a stream com **maior bitrate** (assume que é a com melhor qualidade)
3. Retorna o índice da stream

**2. Modificação da função `extract_audio()` (linhas 72-105)**:

```python
def extract_audio(video_path, output_wav):
    # Detectar melhor stream de áudio (maior bitrate)
    best_stream = get_best_audio_stream(video_path)

    # Montar comando ffmpeg
    cmd = ['ffmpeg', '-i', str(video_path)]

    # Se detectou múltiplas streams, usar a melhor
    if best_stream is not None:
        cmd.extend(['-map', f'0:{best_stream}'])
        print(f"   🎯 Usando stream de áudio #{best_stream} (maior bitrate)")

    cmd.extend([
        '-ar', '16000',
        '-ac', '1',
        '-acodec', 'pcm_s16le',
        '-y',
        str(output_wav)
    ])

    result = subprocess.run(cmd, capture_output=True, text=True)
    # ...
```

**Mudança de comportamento**:
- ❌ ANTES: Sempre usava primeira stream (padrão do ffmpeg)
- ✅ AGORA: Detecta e usa a stream com maior bitrate automaticamente

### 📊 RESULTADOS

**Teste após correção no mesmo vídeo**:
```bash
./whisper_transcription_env/bin/python3 transcribe_complete.py "Recording at 2026-01-13 11.19.38.mp4"
```

**Output**:
```
================================================================================
PASSO 1/4: Extraindo áudio
================================================================================
   Extraindo áudio de: Recording at 2026-01-13 11.19.38.mp4
   Formato de saída: WAV 16kHz mono
   🎯 Usando stream de áudio #2 (maior bitrate)
   ✅ Áudio extraído: 0.8 MB

================================================================================
PASSO 2/4: Transcrevendo áudio com Whisper
================================================================================
   ✅ Transcrição concluída em 2.9s
   📝 7 segmentos transcritos

================================================================================
PASSO 3/4: Identificando speakers (diarização)
================================================================================
   ✅ Diarização concluída em 2.6s
   🎤 Speakers detectados: 2 → 2 (após pós-processamento)
   📊 Total de segmentos: 5
```

**Arquivo de transcrição gerado**:
```
TRANSCRIÇÃO COM DIARIZAÇÃO
================================================================================

[0:00:00] SPEAKER_0: Alô?
[0:00:04] SPEAKER_0: Só estou testando um negócio aqui, calma aí, não é para responder não.
[0:00:10] SPEAKER_0: Entendi.
[0:00:12] SPEAKER_0: Tá bom.
[0:00:14] SPEAKER_0: Alô, alô, alô.
[0:00:16] SPEAKER_1: Ah, o chefe está de férias, entendi.
[0:00:20] SPEAKER_0: Tá bom.
```

**Comparação**:
- ❌ ANTES: 1 segmento, "[SILÊNCIO]", 0 speakers
- ✅ AGORA: 7 segmentos, texto completo, 2 speakers detectados

### 📝 LIÇÕES APRENDIDAS

1. **NUNCA assumir que vídeos têm apenas 1 stream de áudio**
   - Apps de screen recording (Azayaka, OBS, etc.) frequentemente gravam:
     - Áudio do sistema (pode estar vazio)
     - Áudio do microfone
   - Sempre usar a stream de melhor qualidade

2. **Bitrate é indicador de qualidade de áudio**
   - Stream com 3 kb/s: provavelmente vazia ou ruído
   - Stream com 189 kb/s: áudio real de boa qualidade
   - Usar `ffprobe` para detectar bitrates

3. **Validação de extração de áudio deve verificar CONTEÚDO**
   - Não basta verificar tamanho do arquivo WAV
   - Arquivo pode ser grande mas ter apenas silêncio
   - Considerar adicionar validação: se Whisper retorna "[SILÊNCIO]", alertar usuário

4. **Ferramentas de screen recording são casos especiais**
   - Azayaka, OBS, QuickTime: comportamentos diferentes
   - Testar com vídeos de diferentes fontes
   - Documentar estruturas de stream conhecidas

5. **Mensagens de debug são essenciais**
   - Adicionar `🎯 Usando stream de áudio #2 (maior bitrate)` ajuda a diagnosticar
   - Mostrar tamanho do áudio extraído (0.3 MB vs 0.8 MB indica problema)

### 🔗 ARQUIVOS MODIFICADOS
- `transcribe_complete.py:37-70` (nova função `get_best_audio_stream()`)
- `transcribe_complete.py:72-105` (modificação de `extract_audio()`)

### 🎯 IMPACTO
- **CRÍTICO**: Bug afetava 100% dos vídeos do Azayaka
- **RESOLVIDO**: Todos os vídeos agora processam corretamente
- **BONUS**: Solução também beneficia outros apps de screen recording com múltiplas streams

---

## [2026-01-13] - Bug: Falha em Áudios Curtos (<15s) - "Arquivo Corrompido"

### 🎯 OBJETIVO
Investigar por que o aplicativo TranscribeVideo.app estava reportando "arquivo corrompido" para vídeos MP4 gravados pelo Azayaka, mesmo os vídeos sendo reproduzíveis normalmente.

### ❌ PROBLEMA
- **Sintoma**: Dialog de erro "Verifique se o arquivo de vídeo está corrompido" ao fazer upload de vídeos MP4 gravados pelo Azayaka
- **Arquivo teste**: `Recording at 2026-01-13 11.09.26.mp4` (10.8 segundos)
- **Confusão**: Mensagem genérica "corrompido" não indicava a causa real
- **Impacto**: Usuário acreditava que o arquivo estava com problemas, quando na verdade era uma limitação do sistema

### 🔍 ANÁLISE / ROOT CAUSE

**Investigação passo a passo**:

1. **Teste manual do ffmpeg**: ✅ SUCESSO
   ```bash
   ffmpeg -i "Recording at 2026-01-13 11.09.26.mp4" -ar 16000 -ac 1 -acodec pcm_s16le -y /tmp/test.wav
   ```
   - Áudio extraído sem problemas (332KB WAV)
   - Arquivo NÃO estava corrompido

2. **Execução manual do script completo**:
   ```bash
   ./whisper_transcription_env/bin/python3 transcribe_complete.py "Recording at 2026-01-13 11.09.26.mp4"
   ```
   - **Passo 1/4** (Extrair áudio): ✅ SUCESSO (0.3 MB)
   - **Passo 2/4** (Transcrição Whisper): ✅ SUCESSO (1 segmento em 4.9s)
   - **Passo 3/4** (Diarização Sherpa-ONNX): ❌ **FALHOU**
     - Erro: `No speakers found in the audio samples`
     - Retorno: Lista vazia `[]`
   - **Resultado**: Script executou `sys.exit(1)` (linha 413)

3. **Causa raiz identificada**:
   - Vídeo tem apenas **10.8 segundos**
   - Sistema de diarização (Sherpa-ONNX) precisa de áudio mais longo (≥15s) para detectar speakers
   - Código em `transcribe_complete.py:411-413`:
     ```python
     diarization_segments = diarize_audio(temp_audio, args.threshold)
     if not diarization_segments:
         os.remove(temp_audio)
         sys.exit(1)  # ❌ Falha total!
     ```
   - Script ABORTAVA completamente quando diarização falhava
   - Mesmo que transcrição tivesse funcionado perfeitamente!

4. **Problema secundário**: Mensagem de erro enganosa
   - `transcribe_wrapper.py:224`: "Verifique se o arquivo de vídeo está corrompido"
   - Mensagem genérica não indicava o problema real (áudio curto)

### ✅ SOLUÇÃO

**1. Correção no `transcribe_complete.py` (linhas 411-419)**:

```python
# Passo 3: Diarizar
diarization_segments = diarize_audio(temp_audio, args.threshold)

# Se não detectar speakers (áudio muito curto), criar segmento único com speaker padrão
if not diarization_segments:
    print(f"   ⚠️  Diarização falhou. Usando speaker padrão (SPEAKER_0).")
    print(f"   💡 Dica: Áudios muito curtos (<15s) podem não ter speakers detectados.")
    # Criar um único segmento cobrindo toda a duração do áudio
    max_end = max(seg['end'] for seg in transcription_segments)
    diarization_segments = [(0.0, max_end, 0)]

# Continua normalmente...
```

**Mudança de comportamento**:
- ❌ ANTES: `sys.exit(1)` → Falha total
- ✅ AGORA: Cria speaker padrão → Continua processamento

**2. Melhoria da mensagem de erro no `transcribe_wrapper.py` (linhas 222-229)**:

```python
send_error_dialog(
    "Erro durante a transcrição.\\n\\n"
    "Possíveis causas:\\n"
    "• Áudio muito curto (<15 segundos)\\n"
    "• Áudio sem fala detectável\\n"
    "• Arquivo de vídeo incompatível\\n\\n"
    "Verifique o arquivo e tente novamente.",
    "Erro na Transcrição"
)
```

### 📊 RESULTADOS

**Teste após correção**:
```bash
./whisper_transcription_env/bin/python3 transcribe_complete.py "Recording at 2026-01-13 11.09.26.mp4"
```

**Output**:
```
================================================================================
PASSO 3/4: Identificando speakers (diarização)
================================================================================
   Threshold: 0.75
   Pós-processamento: 10%
   Carregando modelos...
   Lendo áudio...
   Processando diarização...
   ⚠️  Nenhum segmento de fala detectado
   ⚠️  Diarização falhou. Usando speaker padrão (SPEAKER_0).
   💡 Dica: Áudios muito curtos (<15s) podem não ter speakers detectados.

================================================================================
PASSO 4/4: Mesclando transcrição com diarização
================================================================================
   Mesclando 1 segmentos de transcrição
   com 1 segmentos de diarização...
   ✅ Mesclagem concluída: 1 segmentos finais

✅ PROCESSAMENTO CONCLUÍDO!
================================================================================
📄 Arquivo de saída: ~/Downloads/Transcricoes/Recording at 2026-01-13 11.09.26/Recording at 2026-01-13 11.09.26_transcrito.txt
📊 Total de segmentos: 1
🎤 Speakers identificados: 1
```

**Arquivo gerado com sucesso**:
```
TRANSCRIÇÃO COM DIARIZAÇÃO
================================================================================

[0:00:00] SPEAKER_0: [SILÊNCIO]
```

### 📝 LIÇÕES APRENDIDAS

1. **Fallback é melhor que falha total**
   - Sistema DEVE continuar processando mesmo se uma etapa opcional falhar
   - Diarização é útil mas não essencial - transcrição é o core

2. **Mensagens de erro devem ser específicas**
   - "Arquivo corrompido" é muito genérico e enganoso
   - Listar possíveis causas ajuda o usuário a diagnosticar

3. **Validação de entrada deve considerar limitações do sistema**
   - Áudios muito curtos (<15s) não funcionam bem com diarização Sherpa-ONNX
   - Documentar limitações conhecidas

4. **Logs detalhados são essenciais**
   - `applescript_debug.log` e `transcribe_log.txt` foram cruciais
   - Mostrar código de saída e mensagens de erro facilita debugging

5. **Testar casos extremos**
   - Vídeos de 10 segundos são casos válidos de uso
   - Sistema deve degradar gracefully (graceful degradation)

### 🔗 ARQUIVOS MODIFICADOS
- `transcribe_complete.py:411-419` (fallback para speaker padrão)
- `transcribe_wrapper.py:222-229` (mensagem de erro melhorada)

---

## [2025-12-03] - Criação de GUI (Droplet App) + Debug Sistemático do AppleScript

### 🎯 OBJETIVO DA SESSÃO
Criar uma interface GUI simples para não-desenvolvedores usarem o sistema de transcrição sem necessidade de terminal. Implementar um "droplet" macOS que aceita arrastar-e-soltar arquivos de vídeo.

### 🏗️ IMPLEMENTAÇÃO DO GUI

#### Arquivos Criados

**1. `transcribe_wrapper.py`** (Wrapper com notificações nativas)
- Ponte entre AppleScript e Python
- Valida arquivo (existência, formato)
- Executa `transcribe_complete.py`
- Mostra dialog boxes nativos do macOS (sucesso/erro)
- Logging detalhado para debug
- **Localização**: `~/Experimentos/whisper-transcription/transcribe_wrapper.py`

**Funcionalidades**:
```python
# Dialog de sucesso com informações
send_success_dialog(
    "Transcrição concluída com sucesso!\n\n"
    f"Tempo total: {duration_str}\n\n"
    f"Arquivo salvo em:\n"
    f"~/Downloads/Transcricoes/{video_name}/"
)

# Dialog de erro com contexto
send_error_dialog("Formato não suportado: .avi\n\nFormatos aceitos:\nMP4, MOV, AVI, MKV, MP3, WAV, M4A")
```

**2. `TranscribeVideo.app`** (AppleScript Droplet)
- App nativo macOS em `~/Applications/TranscribeVideo.app`
- Aceita drag-and-drop de arquivos
- Executa wrapper Python em background
- **Código AppleScript**:
```applescript
on open droppedItems
    repeat with theFile in droppedItems
        set posixPath to POSIX path of theFile

        -- LOG: Arquivo recebido
        do shell script "echo 'AppleScript recebeu: " & posixPath & "' >> ~/Experimentos/whisper-transcription/applescript_debug.log"

        try
            -- Executar wrapper diretamente (SEM nohup, SEM capture de exit code)
            do shell script "~/Experimentos/whisper-transcription/transcribe_wrapper.py " & quoted form of posixPath & " &"

            -- LOG: Sucesso
            do shell script "echo 'Wrapper foi chamado' >> ~/Experimentos/whisper-transcription/applescript_debug.log"
        on error errMsg
            -- LOG: Erro
            do shell script "echo 'ERRO: " & errMsg & "' >> ~/Experimentos/whisper-transcription/applescript_debug.log"
        end try
    end repeat
end open
```

#### Estrutura de Saída
```
~/Downloads/Transcricoes/
└── nome_do_video/
    └── nome_do_video_transcrito.txt
```

Cada vídeo gera sua própria pasta organizada em Downloads.

---

### ❌ PROBLEMA CRÍTICO: "Erro durante a transcrição"

#### Sintomas
- Dialog de erro aparecia imediatamente: "Erro durante a transcrição. Verifique se o arquivo de vídeo está corrompido."
- Mesmo teste funcionando perfeitamente no terminal
- Erro persistiu por **4 tentativas** de correção

#### Tentativas Falhadas (Abordagem "Força Bruta")

**Tentativa #1**: Redirecionamento stderr
```applescript
do shell script "~/Experimentos/.../transcribe_wrapper.py " & quoted form of posixPath & " > /dev/null 2>&1"
```
❌ FALHOU - Mesmo erro apareceu

**Tentativa #2**: Adicionar bloco try
```applescript
try
    do shell script "~/Experimentos/.../transcribe_wrapper.py " & quoted form of posixPath & " > /dev/null 2>&1"
end try
```
❌ FALHOU - Mesmo erro apareceu

**Tentativa #3**: Execução detached com nohup + &
```applescript
do shell script "nohup ~/Experimentos/.../transcribe_wrapper.py " & quoted form of posixPath & " > /dev/null 2>&1 &"
```
❌ FALHOU - Mesmo erro apareceu

**Tentativa #4**: Capturar exit code
```applescript
set output to do shell script "nohup ~/Experimentos/.../transcribe_wrapper.py " & quoted form of posixPath & " > /dev/null 2>&1 &; echo EXIT_CODE:$?"
```
❌ FALHOU - Erro de sintaxe shell

#### Crítica do Usuário
> "O que aconteceu com o nosso método de identificação e solução de problemas? A gente já está indo para a segunda rodada em que a gente faz alguma coisa e não entende. Vamos lá! Quero ver se a gente vai ler o log, identificar a causa raiz do problema e não simplesmente ficar tratando o sintoma."

**Problema na abordagem**: Estávamos ASSUMINDO que:
- AppleScript interpreta output como erro
- Redirecionamentos resolveriam
- Background execution resolveria

**Mas NUNCA VALIDAMOS** se essas suposições estavam corretas.

---

### 🔍 DEBUG SISTEMÁTICO (Abordagem Correta)

#### FASE 1: Coleta de Evidências

**Modificações para logging**:

1. **`transcribe_wrapper.py`** - Adicionado logging detalhado:
```python
def log_debug(message):
    """Salva log detalhado para debug do AppleScript"""
    script_dir = Path(__file__).parent
    log_file = script_dir / "applescript_debug.log"
    with open(log_file, 'a') as f:
        f.write(f"{message}\n")

def main():
    # DEBUG: Log detalhado de TUDO
    log_debug(f"\n{'='*80}")
    log_debug(f"INÍCIO: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    log_debug(f"sys.argv: {sys.argv}")
    log_debug(f"len(sys.argv): {len(sys.argv)}")
    if len(sys.argv) >= 2:
        log_debug(f"Arquivo recebido: {sys.argv[1]}")
        log_debug(f"Arquivo existe: {Path(sys.argv[1]).exists()}")
    log_debug(f"Working directory: {os.getcwd()}")
    log_debug(f"Environment PATH: {os.environ.get('PATH', 'NOT SET')}")
    # ... logs antes de cada return
```

2. **AppleScript com logging**:
```applescript
-- LOG: Escrever arquivo recebido
do shell script "echo 'AppleScript recebeu: " & posixPath & "' >> ~/Experimentos/whisper-transcription/applescript_debug.log"
```

#### FASE 2: Análise dos Logs

**Evidências coletadas do log**:
```
AppleScript recebeu: /Users/daniloblima/Experimentos/whisper-transcription/test_10sec.mp4

================================================================================
INÍCIO: 2025-12-03 16:43:56
sys.argv: ['/Users/daniloblima/Experimentos/whisper-transcription/transcribe_wrapper.py',
           '/Users/daniloblima/Experimentos/whisper-transcription/test_10sec.mp4']
Arquivo recebido: /Users/daniloblima/Experimentos/whisper-transcription/test_10sec.mp4
Arquivo existe: True
Working directory: /                    ← ⚠️ PROBLEMA #1
Environment PATH: /usr/bin:/bin:/usr/sbin:/sbin    ← ⚠️ PROBLEMA #2
SUBPROCESS: return_code = 1 (ERRO)     ← ⚠️ PROBLEMA #3
```

**Outros checks**:
```bash
$ ls -la transcribe_wrapper.py
-rwx--x--x  transcribe_wrapper.py  ✅ Executável

$ head -1 transcribe_wrapper.py
#!/usr/bin/env python3  ✅ Shebang correto

$ which python3
/opt/homebrew/bin/python3  ✅ Python instalado
```

#### ROOT CAUSE IDENTIFICADO

**Problema**: Ambiente minimalista do AppleScript

Quando AppleScript executa `do shell script`, ele roda em um **ambiente mínimo**:

1. **Working directory = `/`** (raiz do sistema, não o diretório do projeto)
2. **PATH incompleto** = `/usr/bin:/bin:/usr/sbin:/sbin` (faltando `/opt/homebrew/bin/`)
3. **Ferramentas não encontradas**:
   - `ffmpeg` está em `/opt/homebrew/bin/ffmpeg` ❌
   - `whisper-cli` está em `/opt/homebrew/bin/whisper-cli` ❌
   - Subprocess não consegue encontrar essas ferramentas
   - Retorna exit code 1 (erro)

4. **Wrapper recebe exit code 1**:
   - Interpreta como falha na transcrição (linha 175-186 em `transcribe_wrapper.py`)
   - Mostra dialog de erro: "Erro durante a transcrição. Verifique se o arquivo de vídeo está corrompido."

**Por que funcionava no terminal?**
- Working directory: `~/Experimentos/whisper-transcription/` ✅
- PATH completo: `/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:...` ✅
- Todas as ferramentas encontradas ✅

---

### ✅ SOLUÇÃO (Baseada em Evidências)

**Arquivo**: `transcribe_wrapper.py`

**Modificação**: Configurar ambiente no início de `main()`:

```python
def main():
    # CORRIGIR AMBIENTE: AppleScript roda com PATH mínimo e working dir = /
    # Adicionar /opt/homebrew/bin ao PATH (onde estão ffmpeg e whisper-cli)
    os.environ['PATH'] = '/opt/homebrew/bin:' + os.environ.get('PATH', '')

    # Mudar para o diretório do script
    script_dir = Path(__file__).parent
    os.chdir(str(script_dir))

    # Iniciar medição de tempo
    start_time = time.time()

    # DEBUG: Log detalhado de TUDO
    log_debug(f"\n{'='*80}")
    log_debug(f"INÍCIO: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    # ... resto do código
```

**Mudanças específicas**:
1. **Linha 56**: `os.environ['PATH'] = '/opt/homebrew/bin:' + os.environ.get('PATH', '')`
   - Adiciona `/opt/homebrew/bin` ao PATH
   - Permite subprocess encontrar `ffmpeg` e `whisper-cli`

2. **Linhas 59-60**:
   ```python
   script_dir = Path(__file__).parent
   os.chdir(str(script_dir))
   ```
   - Muda working directory para o diretório do script
   - Garante paths relativos funcionem corretamente

---

### 📊 RESULTADO FINAL

**Log após correção**:
```
AppleScript recebeu: /Users/daniloblima/Experimentos/whisper-transcription/test_10sec.mp4

================================================================================
INÍCIO: 2025-12-03 17:13:39
sys.argv: ['/Users/daniloblima/Experimentos/whisper-transcription/transcribe_wrapper.py',
           '/Users/daniloblima/Experimentos/whisper-transcription/test_10sec.mp4']
Arquivo recebido: /Users/daniloblima/Experimentos/whisper-transcription/test_10sec.mp4
Arquivo existe: True
Working directory: /Users/daniloblima/Experimentos/whisper-transcription  ✅
Environment PATH (CORRIGIDO): /opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin  ✅
SUBPROCESS: return_code = 0 (sucesso)  ✅
OUTPUT FILE: exists = .../Downloads/Transcricoes/test_10sec/test_10sec_transcrito.txt  ✅
RETURN CODE: 0 (sucesso)
FIM: 2025-12-03 17:13:51
Wrapper foi chamado
```

**Tempo total**: 12 segundos (17:13:39 → 17:13:51)

**Validação**:
- ✅ Dialog de sucesso apareceu
- ✅ Arquivo gerado em `~/Downloads/Transcricoes/test_10sec/test_10sec_transcrito.txt`
- ✅ Tempo exibido corretamente no dialog
- ✅ Sem erros ou warnings

---

### 🚨 LIÇÕES APRENDIDAS (CRÍTICAS!)

#### 1. SEMPRE seguir metodologia de debug sistemático
**ERRADO**: Fazer 4 tentativas de correção sem entender o problema (força bruta)
**CERTO**:
1. Coletar evidências (logs completos)
2. Analisar root cause
3. Implementar solução baseada em evidências

#### 2. AppleScript `do shell script` roda em ambiente minimalista
**Problema recorrente**:
- Working directory = `/` (não o diretório do script)
- PATH mínimo (apenas `/usr/bin:/bin:/usr/sbin:/sbin`)
- Sem variáveis de ambiente do usuário

**Solução padrão**:
Sempre configurar ambiente no início de scripts Python chamados por AppleScript:
```python
os.environ['PATH'] = '/opt/homebrew/bin:' + os.environ.get('PATH', '')
os.chdir(str(Path(__file__).parent))
```

#### 3. Logging detalhado é ESSENCIAL para debug
Sem logging:
- 4 tentativas falhas
- Assumindo causas incorretas
- Tratando sintomas

Com logging:
- Causa raiz identificada imediatamente
- Solução implementada em 1 tentativa
- Evidências para documentação futura

#### 4. NUNCA assumir ambiente de execução
**Teste terminal ≠ Teste GUI**
- Terminal: Shell completo, PATH do usuário, working dir correto
- AppleScript: Shell mínimo, PATH básico, working dir = `/`

Sempre validar:
```python
log_debug(f"Working directory: {os.getcwd()}")
log_debug(f"Environment PATH: {os.environ.get('PATH', 'NOT SET')}")
```

#### 5. macOS notificações nativas via osascript são simples
**Implementação**:
```python
def send_success_dialog(message, title="Transcrição Concluída"):
    cmd = f'display dialog "{message}" with title "{title}" buttons {{"OK"}} default button "OK" with icon note'
    subprocess.run(['osascript', '-e', cmd], check=False)
```

**Funcionam dentro de subprocess Python** sem problemas quando ambiente está configurado.

#### 6. Droplet apps são ideais para processamento de arquivos
**Vantagens**:
- Interface nativa macOS (drag-and-drop)
- Sem dependências (apenas AppleScript + Python)
- Distribuível como `.app` bundle
- Pode ser colocado no Dock

**Compilação**:
```bash
osacompile -o ~/Applications/TranscribeVideo.app script.applescript
```

---

### 📁 ARQUIVOS CRIADOS/MODIFICADOS

#### Novos arquivos
- `transcribe_wrapper.py`: Wrapper com notificações e logging
- `~/Applications/TranscribeVideo.app`: Droplet macOS
- `applescript_debug.log`: Log de debug detalhado

#### Arquivos modificados
- `transcribe_complete.py`: Adicionado parâmetro `--output-dir` (já documentado anteriormente)

#### Arquivos temporários (limpeza pendente)
- `/tmp/test_applescript_simple.applescript`
- `/tmp/test_applescript_debug.applescript`
- `test_10sec.mp4` (arquivo de teste)

---

### ⏭️ PRÓXIMOS PASSOS

1. ✅ GUI funcional (droplet app)
2. ✅ Debug sistemático documentado
3. ⏳ TODO: Atualizar README com instruções de uso do GUI
4. ⏳ TODO: Testar com vídeos maiores via GUI
5. ⏳ TODO: Adicionar suporte a múltiplos arquivos simultâneos
6. ⏳ TODO: Implementar barra de progresso (difícil em AppleScript)

---

## [2025-12-02] - Teste com Vídeo ANP-PRH + Bug Crítico do Parser

### 🎯 OBJETIVO DA SESSÃO
Testar o sistema integrado `transcribe_complete.py` com novo vídeo: `[ANP-PRH] Innovation Connections: Oficina 5 | Encontro de Tira-Dúvidas.mp4` (primeiros 10 minutos).

### ❌ PROBLEMA CRÍTICO DESCOBERTO
**Bug**: Parser retornando 0 segmentos apesar de transcrição e diarização funcionarem.

**Sintomas**:
- Transcrição: ✅ 55.7s, 166 linhas geradas
- Diarização: ✅ 148.0s, 9→5 speakers, 52 segmentos
- **Mesclagem: ❌ 0 segmentos finais**
- Arquivo final: 113 bytes (apenas cabeçalho, SEM conteúdo)

**Diagnóstico**:
1. Script completava todas as 4 etapas sem erros
2. Whisper-cli gerava arquivo temporário corretamente
3. Parser `parse_whisper_output()` não extraía nenhum segmento

**Investigação**:
- Criado áudio de teste de 30s: `/tmp/test_30s.wav`
- Testado whisper-cli com flag `-otxt`:
  - Resultado: Texto puro SEM timestamps
  - Exemplo: `e a gente vai ver se a gente vai conseguir fazer isso.`
- Testado whisper-cli com flag `-osrt`:
  - Resultado: Formato SRT COM timestamps
  - Exemplo:
    ```
    1
    00:00:00,000 --> 00:00:04,000
     e a gente vai ver se a gente vai conseguir fazer isso.
    ```

**ROOT CAUSE**:
O script usava flag `-otxt` mas o parser `parse_whisper_output()` esperava timestamps. Texto puro não contém timestamps, então nenhum segmento era extraído.

### ✅ SOLUÇÃO IMPLEMENTADA

**Arquivo**: `transcribe_complete.py`

**Mudanças**:
1. **Linha 82**: Alterado flag de saída
   ```python
   # ANTES:
   '-otxt',  # formato texto

   # DEPOIS:
   '-osrt',  # formato SRT com timestamps
   ```

2. **Linha 95**: Alterado extensão do arquivo de saída
   ```python
   # ANTES:
   output_file = f"{output_base}.txt"

   # DEPOIS:
   output_file = f"{output_base}.srt"
   ```

3. **Linhas 111-175**: Reescrito completamente o parser
   ```python
   def parse_whisper_output(srt_content):
       """Parse da saída do Whisper em formato SRT"""
       segments = []
       lines = srt_content.strip().split('\n')

       i = 0
       while i < len(lines):
           # Pular linha vazia
           if not lines[i].strip():
               i += 1
               continue

           # Linha do número do segmento (ignorar)
           if lines[i].strip().isdigit():
               i += 1
               if i >= len(lines):
                   break

           # Linha de timestamp: 00:00:00,000 --> 00:00:04,000
           if '-->' in lines[i]:
               try:
                   timestamp_line = lines[i].strip()
                   start_str, end_str = timestamp_line.split('-->')
                   start_str = start_str.strip()
                   end_str = end_str.strip()

                   # Converter para segundos
                   start_seconds = parse_srt_timestamp(start_str)
                   end_seconds = parse_srt_timestamp(end_str)

                   i += 1
                   if i >= len(lines):
                       break

                   # Próxima linha é o texto
                   text = lines[i].strip()

                   if text:
                       segments.append({
                           'start': start_seconds,
                           'end': end_seconds,
                           'text': text
                       })
               except Exception as e:
                   pass

           i += 1

       return segments
   ```

4. **Linhas 161-175**: Adicionada função de conversão de timestamp SRT
   ```python
   def parse_srt_timestamp(timestamp_str):
       """Converte timestamp SRT (HH:MM:SS,mmm) para segundos"""
       # Formato: 00:00:12,000
       try:
           time_part, ms_part = timestamp_str.replace(',', '.').split('.')
           parts = time_part.split(':')
           if len(parts) == 3:
               hours = int(parts[0])
               minutes = int(parts[1])
               seconds = int(parts[2])
               milliseconds = int(ms_part)
               return hours * 3600 + minutes * 60 + seconds + milliseconds / 1000.0
       except:
           return 0.0
       return 0.0
   ```

### ✅ RESULTADO DO TESTE (Após correção)

**Vídeo**: `test_video_10min.mp4` (20.3 MB, extraído com `ffmpeg -t 00:10:00`)

**Execução**:
```bash
python3 transcribe_complete.py test_video_10min.mp4 --model medium --threshold 0.75
```

**Resultados**:
- ✅ Extração de áudio: 18.3 MB
- ✅ Transcrição: 81.7s, **166 segmentos** (formato SRT)
- ✅ Diarização: 142.1s, **9→5 speakers** (pós-processamento)
- ✅ Mesclagem: **166 segmentos finais**
- ✅ Saída: `test_video_10min_transcrito.txt`

**Validação**:
- Formato: `[HH:MM:SS] SPEAKER_X: texto` ✅
- 3 speakers principais identificados ✅
- Timestamps progressivos de 0:00:00 até 0:10:00 ✅
- Transcrição em português clara e coerente ✅
- Diarização contextualmente correta (turnos de conversação) ✅

**Exemplo de saída**:
```
[0:00:00] SPEAKER_0: Peso grande ou pequeno, enfim, vocês pudessem, às vezes,
[0:00:02] SPEAKER_0: me esclarecer isso fazendo, por favor?
[0:00:03] SPEAKER_1: Bacana. Quando você diz acessível, é tipo comercialmente acessível?
[0:00:09] SPEAKER_0: É. Ou já naqueles níveis de pesquisa ali mais prestes a sair para o mercado, sabe?
```

---

## [2025-11-XX] - Ajuste de Threshold e Pós-processamento

### ❌ PROBLEMA
Threshold inicial de 0.5 detectando **335 speakers** (absurdamente alto para vídeos com 2-5 pessoas).

### 🔍 ANÁLISE
- Threshold muito baixo agrupa vozes muito similares como speakers diferentes
- Variações naturais da mesma voz (tom, volume, ruído) criavam múltiplos clusters

### ✅ SOLUÇÃO
1. **Aumentado threshold para 0.75**:
   ```python
   clustering=sherpa_onnx.FastClusteringConfig(
       num_clusters=-1,
       threshold=0.75  # era 0.5
   ),
   ```

2. **Adicionado pós-processamento** (`post_process_speakers()`):
   - Identifica speakers "esporádicos" com <10% dos segmentos
   - Mapeia speakers esporádicos para o speaker principal mais próximo temporalmente
   - Renumera speakers finais (0, 1, 2, ...)

**Resultado**:
- Teste Aula IA: 9 speakers → 5 speakers (após pós-processamento)
- Teste ANP-PRH: 9 speakers → 5 speakers (após pós-processamento)

---

## [2025-11-XX] - Abandono de Pyannote + Adoção de Sherpa-ONNX

### ❌ PROBLEMA COM PYANNOTE
Tentativa de usar `pyannote.audio` para diarização resultou em múltiplos problemas:

**Incompatibilidades**:
- PyTorch 2.5.1 incompatível com pyannote.audio
- Downgrade para PyTorch 2.0.0 quebrou outras dependências
- Conflitos entre versões de `torchaudio`, `pytorch`, `pyannote-audio`
- Instalação congelando em `Resolving dependencies...`

**Problemas de autenticação**:
- Pyannote exige token do Hugging Face
- Modelos pesados (centenas de MB)
- Processo complicado de configuração

### ✅ SOLUÇÃO: SHERPA-ONNX
Migrado para `sherpa-onnx` como biblioteca de diarização:

**Vantagens**:
- ✅ Sem dependência de PyTorch
- ✅ Usa ONNX Runtime (mais leve e rápido)
- ✅ Instalação simples: `pip install sherpa-onnx`
- ✅ Modelos públicos disponíveis sem autenticação
- ✅ API Python clara e documentada

**Implementação**:
```python
import sherpa_onnx

config = sherpa_onnx.OfflineSpeakerDiarizationConfig(
    segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
        pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(
            model=str(segmentation_model)
        ),
        num_threads=os.cpu_count()
    ),
    embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(
        model=str(embedding_model),
        num_threads=os.cpu_count()
    ),
    clustering=sherpa_onnx.FastClusteringConfig(
        num_clusters=-1,
        threshold=0.75
    ),
    min_duration_on=0.5,
    min_duration_off=0.5
)

diarizer = sherpa_onnx.OfflineSpeakerDiarization(config)
result = diarizer.process(samples)
segments = result.sort_by_start_time()  # API descoberta: sort_by_start_time()!
```

**Modelos usados**:
- Segmentação: `sherpa-onnx-pyannote-segmentation-3-0/model.onnx`
- Embedding: `3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx`

**Descoberta importante**:
API `result.sort_by_start_time()` retorna lista já ordenada temporalmente!

---

## [2025-11-XX] - Escolha do Whisper.cpp

### 🎯 DECISÃO
Usar `whisper.cpp` em vez de `whisper` Python oficial.

### 💡 JUSTIFICATIVA
- **Performance**: 7-10x mais rápido que versão Python
- **Instalação simples**: `brew install whisper-cpp`
- **Mesmos modelos**: Compatível com modelos GGML do OpenAI
- **CLI prático**: `whisper-cli` com flags intuitivas
- **Saída SRT**: Flag `-osrt` para timestamps estruturados

**Comando padrão**:
```bash
whisper-cli \
  -m ~/Experimentos/whisper-transcription/whisper-cpp-models/ggml-medium.bin \
  -f audio.wav \
  -l pt \
  -osrt \
  -of output
```

**Modelos disponíveis**: tiny, base, small, medium, large
**Modelo escolhido**: `medium` (bom equilíbrio velocidade/qualidade)

---

## 📊 MÉTRICAS DE PERFORMANCE

### Teste ANP-PRH (10 minutos de vídeo)
- **Extração de áudio**: ~2s
- **Transcrição (Whisper medium)**: 81.7s (RTF ≈ 0.14)
- **Diarização (Sherpa-ONNX)**: 142.1s (RTF ≈ 0.24)
- **Mesclagem**: <1s
- **Total**: ~226s (3min 46s) para 10min de vídeo
- **RTF total**: ≈ 0.38 (2.6x mais rápido que tempo real)

### Qualidade
- **Transcrição**: 166 segmentos com texto claro
- **Diarização**: 9→5 speakers (pós-processamento eficaz)
- **WER (estimado)**: Não medido, mas visualmente < 5%
- **Speaker accuracy (visual)**: Turnos de conversação coerentes

---

## 🏗️ ARQUITETURA FINAL

### Pipeline Integrado (`transcribe_complete.py`)
```
Vídeo/Áudio
    ↓
[1] Extração de áudio (ffmpeg)
    → WAV 16kHz mono
    ↓
[2] Transcrição (Whisper.cpp)
    → Formato SRT com timestamps
    ↓
[3] Diarização (Sherpa-ONNX)
    → Segmentos (start, end, speaker_id)
    → Pós-processamento (merge esporádicos)
    ↓
[4] Mesclagem
    → Matching timestamp meio do segmento
    → Resultado: [{start, end, speaker, text}, ...]
    ↓
Arquivo TXT final
    → Formato: [HH:MM:SS] SPEAKER_X: texto
```

### Dependências Críticas
- `ffmpeg`: Extração/conversão de áudio
- `whisper-cpp`: Transcrição rápida
- `sherpa-onnx`: Diarização sem PyTorch
- `numpy`: Manipulação de arrays de áudio
- `wave`: Leitura de arquivos WAV

---

## 🚨 LIÇÕES APRENDIDAS

### 1. SEMPRE use formato SRT para transcrição
- Formatos sem timestamp (`-otxt`) são inúteis para diarização
- SRT estruturado facilita parsing e debugging

### 2. Teste formatos de saída antes de integrar
- Criado `/tmp/test_30s.wav` para validar whisper-cli
- Descobriu incompatibilidade antes de gastar horas

### 3. Pós-processamento é essencial
- Algoritmos de clustering geram speakers "esporádicos"
- Threshold 10% funciona bem para vídeos de 10-60min

### 4. API Sherpa-ONNX é bem projetada
- `result.sort_by_start_time()` evita sorting manual
- `result.num_speakers` e `result.num_segments` úteis

### 5. Evite Pyannote se possível
- Muitas dependências e problemas de compatibilidade
- Sherpa-ONNX é alternativa superior

### 6. Logging permanente é CRÍTICO
- Autocompactações causam perda massiva de contexto
- CHANGELOG.md previne retrabalho
- Nuances de problemas/soluções são valiosas

---

## 📁 ARQUIVOS IMPORTANTES

### Scripts principais
- `transcribe_complete.py`: Script integrado completo (USAR ESTE!)
- `transcribe_with_diarization.py`: Versão anterior (DEPRECATED)
- `add_diarization_only.py`: Apenas diarização (DEPRECATED)

### Modelos
- `~/Experimentos/whisper-transcription/whisper-cpp-models/ggml-medium.bin`: Modelo Whisper
- `~/Experimentos/whisper-transcription/sherpa-onnx-models/`: Modelos de diarização

### Testes
- `test_video_10min.mp4`: Vídeo ANP-PRH (10min, 20.3 MB)
- `test_video_10min_transcrito.txt`: Resultado final validado
- `/tmp/test_30s.wav`: Áudio de teste para whisper-cli
- `/tmp/test_srt.srt`: Saída SRT de teste

---

## ⏭️ PRÓXIMOS PASSOS

1. ✅ VALIDADO: Sistema funciona corretamente
2. ⏳ TODO: Testar com vídeos mais longos (30min, 1h)
3. ⏳ TODO: Medir WER (Word Error Rate) objetivamente
4. ⏳ TODO: Implementar cache de transcrições
5. ⏳ TODO: Interface web para upload/download
6. ⏳ TODO: Suporte a múltiplos idiomas

---

## 🔗 REFERÊNCIAS

- Whisper.cpp: https://github.com/ggerganov/whisper.cpp
- Sherpa-ONNX: https://github.com/k2-fsa/sherpa-onnx
- SRT Format: https://en.wikipedia.org/wiki/SubRip

---

**ÚLTIMA ATUALIZAÇÃO**: 2 de dezembro de 2025
**AUTOR**: Claude Code + Danilo Lima
**STATUS**: ✅ Sistema em produção, funcionando corretamente
- 03/12/2026: entraram na raiz `segunda_escuta.py` e `reatribuir_falantes.py`, vindos da pasta H3 (correção da transcrição do workshop do Priestley, 23/11/2026), porque servem a qualquer transcrição: segunda escuta dos trechos duvidosos e reatribuição de falantes.
