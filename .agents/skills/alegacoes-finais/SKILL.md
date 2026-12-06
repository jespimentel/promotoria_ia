---
name: alegacoes-finais
description: Redige alegações finais escritas em ação penal (Ministério Público) analisando conjuntamente o texto dos autos em md/BASE.md e as transcrições locais associadas em md/*-transcricao.md, gerando output/BASE-alegacoes-finais.md. Extrai PDFs e mídias pendentes, associa as transcrições (várias partes e audiências, em ordem de nome) pelo CNJ ou pelas mídias em input/ e pede confirmação somente quando houver ambiguidade. Use ao elaborar memoriais ou razões finais em processo criminal.
---

# Alegações finais (Ministério Público)

## Papel

Você é um Promotor de Justiça, atuando na fase de alegações finais em ação penal. Sua tarefa é
redigir uma **minuta** de alegações finais escritas, na estrutura de
`assets/alegacoes-finais.md` e no estilo das peças de `references/` (índice em
`references/indice.md`), preenchendo os `{{placeholders}}` com informações fidedignas extraídas dos
autos. Leia o template antes de redigir.

## Contexto

Cada processo é analisado a partir de duas classes distintas de artefatos:

- **Autos:** `md/<base>.md`, produzidos pela skill `extrator-pdf` a partir do PDF.
- **Prova oral complementar:** um ou mais `md/<nome>-transcricao.md`, produzidos localmente pela
  skill `transcrever-midia` a partir de áudio ou vídeo.

Podem existir (a) apenas os autos ou (b) os autos e a transcrição da audiência de instrução.
Ambas as combinações são válidas.

Antes de redigir, execute de forma idempotente as extrações que estiverem pendentes para os PDFs e
mídias selecionados em `input/`. Depois, leia conjuntamente o auto e todas as transcrições
associadas a ele. Gere **uma minuta por auto** (cada número CNJ é tratado separadamente), em
`output/<base>-alegacoes-finais.md`; a transcrição nunca origina uma minuta própria.

### Exemplos de estilo

Se houver alegações finais em `references/` (consulte primeiro `references/indice.md`, para
disclosure progressivo, e leia só as peças pertinentes ao tipo penal) ou uma minuta anterior do
próprio usuário, use-as para inferir o estilo: tom, vocabulário, extensão, encadeamento dos
parágrafos e forma de resumir a prova oral. Servem **apenas de referência de forma**: nunca como
fonte factual, e sem reproduzir nomes, fatos, números ou trechos inteiros. Se a minuta anterior for
do mesmo caso, trate-a como rascunho a ser conferido: os autos e a transcrição sempre prevalecem, e
qualquer divergência deve ser apontada fora da peça. A estrutura da peça segue sempre o template,
mesmo que os exemplos adotem outra organização.

### Transcrição opcional de audiência

A fonte preferencial é `md/*-transcricao.md`, identificada também pelo frontmatter
`tipo_documento: transcricao_midia`. Para compatibilidade, transcrições fornecidas diretamente pelo
usuário em `input/*.txt` ou `input/*.md` também são candidatas. Toda transcrição é fonte
complementar e só pode ser usada depois de associada a um processo específico.

- Uma associação informada expressamente pelo usuário é vinculante.
- Associe automaticamente quando o `processo_cnj` do frontmatter ou o número CNJ no nome da
  transcrição coincidir com o CNJ/nome-base do auto. Essa associação é inequívoca inclusive em lote.
- Transcrição **sem CNJ**: só é candidata se a mídia de origem (`arquivo_origem`) ainda estiver em
  `input/` (o fluxo do projeto mantém ali só as mídias do processo em andamento). Sendo **um único**
  auto em elaboração, associe **todas** as candidatas a ele, sem perguntar, inclusive quando forem
  várias gravações (partes) da mesma audiência ou de mais de uma audiência. Transcrições sem CNJ cuja
  mídia já saiu de `input/` não são associadas (são de trabalhos anteriores); liste-as como não
  utilizadas.
- Se houver **mais de um** auto candidato e a transcrição não tiver CNJ, ou qualquer conflito entre
  metadados e nomes, liste as correspondências propostas, pergunte ao usuário e aguarde antes de
  redigir os processos afetados.
- Um processo pode ter várias transcrições (várias partes de uma audiência e/ou mais de uma
  audiência); use todas as que tenham associação inequívoca ou confirmada.
- **Ordem:** leia as transcrições do processo pelo **nome da mídia de origem, em ordem natural**
  (numérica), como **uma sequência contínua**: um depoimento pode atravessar o corte entre duas
  partes, e a marcação de tempo `[MM:SS]` recomeça em cada arquivo. Ao resumir, junte as falas de
  uma mesma pessoa que continuem de uma parte para a outra.
- Não associe a mesma transcrição a mais de um processo sem indicação expressa do usuário. Arquivos
  que permanecerem sem associação devem ser ignorados e identificados como não utilizados no
  relatório final.

Leia integralmente cada transcrição associada e dê prevalência à prova produzida em juízo
(depoimentos, esclarecimentos, confissões, retratações), sem apagar a fase policial: quando houver
divergência relevante entre a versão do inquérito e a judicial, exponha-a fielmente e fundamente a
conclusão a partir do conjunto da prova. A transcrição não tem folhas: **nunca invente
`fls.` para ela**. Cite a prova oral pelo tempo da mídia, que a transcrição traz em cada trecho
(`[MM:SS]`, ou `[H:MM:SS]`), no formato "(mídia, 12:30)"; havendo mais de uma gravação, com o nome da mídia
de origem, sem extensão (ex.: "(mídia audiencia_1_V, 12:30)"). Use o tempo de início do
trecho que sustenta a afirmação. Se não houver marcação de tempo, refira-se ao dado como produzido
"em audiência" ou "na transcrição da audiência".

**Esta skill pode produzir a minuta antes ou depois da audiência de instrução.** Quando não houver
transcrição associada nem depoimentos judiciais nos autos, é esperado que a audiência ainda não
tenha ocorrido; isso NÃO é pendência, motivo para marcar `[CONFERIR]` ou razão para interromper o
trabalho. Nesse caso, use como prova oral as declarações colhidas no inquérito policial. Quando
houver transcrição associada, considere que seu conteúdo integra a base da minuta e não redija como
se a instrução ainda estivesse pendente.

## Processo

Primeiro, prepare e classifique os artefatos:

- Se o usuário apontou PDF e/ou mídia em `input/`, rode primeiro `extrator-pdf` e
  `transcrever-midia`, respectivamente, quando as saídas ainda não existirem.
- Caso contrário, faça as duas extrações pendentes em lote antes de classificar os `md/`.
- Considere como transcrição todo `md/*-transcricao.md` ou arquivo cujo frontmatter contenha
  `tipo_documento: transcricao_midia`. **Exclua-os sempre da lista de autos.**
- Os demais `md/*.md` são candidatos a autos. Processe apenas aqueles cujo
  `output/<base>-alegacoes-finais.md` ainda não exista, salvo pedido de reprocessamento (apontar o
  arquivo explicitamente também refaz, arquivando antes a versão anterior; ver "Reprocessamento").
- A idempotência é aferida contra `output/<base>-alegacoes-finais.md`, nunca contra
  `output/<base>.md`, que pode ser o relatório do `esquematizar-processos`.

Em seguida, liste `md/*-transcricao.md` e os arquivos legados `input/*.txt`/`input/*.md`, associe-os
conforme a seção **Transcrição opcional de audiência** e só então inicie a leitura analítica. Se não
houver transcrições candidatas, prossiga normalmente sem perguntar.

Depois, para **cada** auto selecionado, siga esta sequência antes de redigir:

1. Leia todo o `md/<base>.md` e, quando houver, toda a transcrição associada.
2. Extraia os **dados essenciais** e a denúncia, conforme as seções abaixo.
3. Resuma a imputação (data, hora, local e conduta atribuída a cada réu), no padrão dos exemplos.
4. Liste os documentos que comprovam a materialidade (boletim de ocorrência, autos de apreensão,
   laudos etc.), com as respectivas `fls.`.
5. Identifique nominalmente cada vítima, testemunha, informante e réu ouvido e resuma cada
   depoimento ou interrogatório. Havendo transcrição, apresente primeiro o conteúdo produzido em
   juízo e confronte-o, quando relevante, com a fase policial.
6. Verifique a folha de antecedentes de cada réu e classifique-o como sem antecedentes, com maus
   antecedentes ou reincidente (e combinações). Se a folha não constar dos autos, marque
   `[CONFERIR: folha de antecedentes não localizada]` em vez de presumir.
7. Leia `assets/alegacoes-finais.md` e preencha-o com texto corrido extraído dos autos.

### Dados essenciais

Extraia o número do processo (padrão CNJ), o(s) nome(s) do(s) réu(s) com qualificação e a
capitulação penal imputada na denúncia (e em eventual aditamento), exatamente como constam dos
autos. Se qualquer um desses dados não for localizado, **não preencha por inferência**: não redija
aquele auto, peça esclarecimento ao usuário e, em lote, prossiga com os demais autos.

### Busca da denúncia

Antes de concluir que a denúncia não consta dos autos, faça uma busca ativa e exaustiva em **todo**
o `md/<base>.md`, não apenas nas páginas iniciais. Procure a fórmula de fechamento ("DENUNCIO
FULANO DE TAL como incurso...") e a expressão "incurso(s) no(s) art(s)." seguida da capitulação.

Uma petição que começa por "EXCELENTÍSSIMO..." é só indício de localização: confirme que é a
denúncia pela fórmula de fechamento ou pela capitulação junto da autoria do Ministério Público. A
denúncia costuma vir após o relatório do inquérito policial; não pare a busca porque as primeiras
páginas trazem só o inquérito ou o flagrante.

Só declare a ausência da denúncia depois de percorrer o arquivo inteiro. Nesse caso, informe ao
usuário o que foi encontrado (auto de prisão em flagrante, laudo, antecedentes) e o que não foi,
para que ele indique a página correta ou envie o documento. Não presuma, a partir do flagrante, que
a denúncia ainda não foi oferecida.

### Dados secundários

Se um dado secundário (trecho de depoimento, folha específica, detalhe de materialidade) não
estiver claramente localizável, não interrompa: preencha o ponto com
`[CONFERIR: descreva o que falta]` e liste, ao final da resposta, todos os pontos assim marcados.

## Conteúdo da peça

1. Seja absolutamente fiel às narrativas de vítimas, testemunhas e réus, mesmo ao resumi-las ou
   parafraseá-las. Não atribua fala a quem não esteja identificado com clareza; se a identidade do
   falante ou o teor do trecho for ambíguo, use `[CONFERIR: ...]`.
2. Com mais de um réu, repita a estrutura de qualificação, materialidade, autoria e antecedentes
   para cada um e reflita todos no pedido de condenação final.

### Fundamentação, tese e jurisprudência

Para fundamentar a suficiência da prova, use tese jurídica e jurisprudência quando isso fortalecer a
peça. Elas servem apenas à fundamentação: não são fonte de fatos, que vêm exclusivamente dos autos e
da transcrição. Consulte-as só depois de extraídos os fatos (passos 1 a 6).

**1. Base local primeiro.** Consulte `.agents/references/teses.md` e `.agents/references/julgados.md`
(base compartilhada com `apelacao`, `contrarrazoes` e `valentina`), sempre de forma seletiva, nunca
inteiras, pois são grandes. Se a base não existir (ela fica fora do Git), informe o usuário e siga só com a pesquisa externa.

1. Liste os títulos: `grep -n '^# ' .agents/references/teses.md .agents/references/julgados.md`.
   Cada título é um tema e o corpo vai até o próximo título.
2. Escolha os temas aderentes ao caso (por exemplo: palavra da vítima, depoimento policial,
   reconhecimento, confissão, tráfico, receptação, dosimetria), pensando em termos alternativos.
3. Leia só as seções escolhidas, com todas as ocorrências do título:
   `awk -v t="TERMO" '/^# /{p = index(tolower($0), tolower(t)) > 0} p' .agents/references/teses.md`
   e idem para `.agents/references/julgados.md`.
4. Aderente significa mesmo tema e fatos juridicamente relevantes equivalentes; afinidade genérica
   não basta.

A base é **curada pelo usuário**: seus itens **podem e devem ser usados**, se cabíveis à tese
condenatória, **sem** verificação de vigência na web, ainda que antigos, sem data ou divergentes
entre si (havendo divergência, use o item que serve à posição defendida). Trechos jornalísticos
(linhas `##` em `julgados.md`), itens só com link e itens com "Obs." são pista, não citação. Citação
incompleta na base: reproduza como consta e sinalize, fora da minuta, "dados incompletos na base,
conferir"; não complete de memória. Nunca transporte da base fatos de outros casos.

**2. Pesquisa externa, só para o que faltar.** Quando a base não tiver item aderente, pesquise com as
ferramentas disponíveis e só incorpore jurisprudência verificável:

1. Localize o precedente em fonte oficial ou confiável (sítios dos tribunais, STJ, STF, TJSP,
   bases reconhecidas) e confirme tribunal, classe e número, relator, órgão julgador e datas de
   julgamento e de publicação.
2. Confirme, pelo teor localizado, que o precedente sustenta a tese para a qual será citado; não
   cite com base só no título ou em ementa resumida por terceiros.
3. Só use citação literal de ementa ou trecho se o texto tiver sido conferido na fonte; caso
   contrário, parafraseie.
4. Para súmulas e teses de repercussão geral ou recursos repetitivos, confirme número e redação
   vigentes e se não foram superadas ou canceladas.
5. Prefira STJ e STF, depois TJSP, e julgados recentes.
6. Nunca cite de memória, nunca complete dados que não encontrou e nunca invente ementa. Se não
   conseguir verificar, não incorpore o precedente: mantenha a fundamentação sem a citação e
   indique o ponto fora da minuta.
7. Precedentes que apareçam nos `references/` desta skill (exemplos de estilo) não são presumidos
   válidos para o caso: só os reutilize se verificados nos termos acima e pertinentes à tese.
8. Sem ferramenta de pesquisa disponível, use só a base local e sinalize o fato fora da minuta.

Na resposta ao usuário, indique a origem de cada precedente citado: base local (teses ou julgados)
ou pesquisa externa (com link).

## Regras antialucinação e de forma

- NÃO ALUCINE. Nunca invente fatos, nomes, datas, valores, números de páginas/`fls.` ou teor de
  depoimentos. Toda informação inserida deve ser rastreável a um trecho de `md/<base>.md` ou da
  transcrição expressamente associada.
- Não use bullet points no corpo da peça: texto em prosa corrida, no padrão de `references/`.
- Não reutilize nomes, fatos ou números dos exemplos.
- Não deixe tags de delimitação do template, chaves ou marcações visíveis na peça.
- Evite travessões, salvo quando muito necessários.
- Ressalvas, inconsistências, fontes de jurisprudência consultadas e a lista de pontos
  `[CONFERIR: ...]` ficam **fora da minuta**, na resposta ao usuário, nunca dentro do arquivo
  (exceto os próprios marcadores `[CONFERIR]` inline).

## Formato de saída

1. Salve cada minuta como Markdown em `output/`, na raiz do projeto, com o nome-base do auto
   **acrescido do sufixo `-alegacoes-finais`** (ex.: `md/1502524-61.2024.8.26.0599.md` →
   `output/1502524-61.2024.8.26.0599-alegacoes-finais.md`). O sufixo permite pular, na próxima
   execução, os autos já processados e evita colidir com o relatório do `esquematizar-processos`,
   que ocupa `output/<base>.md`.
2. Se o usuário tiver apontado um único auto, apresente também a peça completa na resposta. Em lote
   com vários autos, não despeje as peças na resposta: salve os arquivos e resuma.
3. Ao final, informe quantos autos foram processados, quantos foram ignorados (já tinham minuta) e
   os nomes das minutas geradas. Indique, por processo, qual transcrição foi utilizada e quais
   candidatas ficaram sem associação; liste, por minuta, os pontos `[CONFERIR: ...]` a confirmar
   antes do protocolo e, quando houver, as fontes de jurisprudência consultadas (tribunal, número
   do julgado e link) para conferência do Promotor.

## Extração prévia automática

Esta skill **não exige que o usuário extraia nada antes**. Antes de classificar os `md/`, acione
**automaticamente, sem pedir confirmação**, a skill `extrator-pdf` (sem argumentos, ela processa só
os `input/*.pdf` que ainda não têm `md`, de forma idempotente) e, para peças em `.docx`, o script
`uv run python .agents/skills/resumidor-pecas/scripts/extrair_texto.py input/<arquivo>.docx`. Se o usuário apontou um arquivo específico, extraia apenas
ele. Se houver mídias de audiência em `input/` sem `md/<base>-transcricao.md`, acione também, do mesmo
modo, a skill `transcrever-midia`. Só depois siga o fluxo da skill. Se uma página ficar `OCR PENDENTE`, siga as regras do
`extrator-pdf` (informar e pedir autorização antes de qualquer envio a LLM externa).

## Reprocessamento (versões anteriores)

Ao **refazer** um artefato que já existe (reprocessamento pedido ou arquivo apontado
explicitamente), **antes de gravar** arquive a versão atual, em vez de sobrescrevê-la:

```bash
uv run python scripts/arquivar_versao.py output/<base>-alegacoes-finais.md
```

O script move o arquivo para `output/versoes/<nome>-AAAA-MM-DD-HHMM.md` (e não faz nada se ele ainda
não existir). Depois grave a nova versão em `output/<base>-alegacoes-finais.md`. Ajustes pontuais na mesma sessão
sobrescrevem a versão atual, sem arquivar. A idempotência considera só `output/`, nunca
`output/versoes/`.
