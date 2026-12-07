# Projeto: Promotoria IA — Biblioteca de Skills

Repositório que reúne **skills** de apoio ao trabalho na promotoria. Cada skill automatiza
uma tarefa jurídica específica (análise de autos, redação de peças etc.) e é acionada a
partir da **raiz** do repositório.

## Pipeline de pastas (compartilhado por todas as skills)

Todo o trabalho segue um **pipeline de três estágios** com pastas **planas e compartilhadas**
na raiz do repositório:

```
input/   (PDFs, .docx e mídias)  →  [extração]  →  md/  (texto em Markdown)  →  [skills]  →  output/ (.md)
```

- **`input/`** — documentos e mídias de origem (PDF, `.docx`, áudio e vídeo), sem subpastas.
- **`md/`** — o conteúdo extraído em Markdown, com nome-base espelhado para documentos
  (`123.pdf` → `md/123.md`; `peca.docx` → `md/peca.md`) e sufixo próprio para transcrições
  (`123.mp4` → `md/123-transcricao.md`). O conteúdo é extraído **uma única vez**.
- **`output/`** — os artefatos gerados pelas skills, sempre em `.md`, também com nome-base
  espelhado (`md/123.md` → `output/123.md`).

**Estágio de extração** (produz o `md/`):

- **PDFs** → skill `extrator-pdf` (`.agents/skills/extrator-pdf/`), que avalia cada página e
  usa Tesseract quando houver menos de 500 caracteres de texto nativo.
- **`.docx`** → script `extrair_texto.py` (da `resumidor-pecas`), que grava direto em `md/`.
- **Áudio e vídeo** → skill `transcrever-midia` (`.agents/skills/transcrever-midia/`), que extrai
  o áudio com FFmpeg e transcreve localmente com faster-whisper em
  `md/<base>-transcricao.md`, sem colidir com o Markdown do PDF.

**As skills nunca leem o PDF/`.docx` direto: consomem sempre o `md/<base>.md`.** Se o MD ainda
não existir, o estágio de extração é **acionado automaticamente** pela própria skill, sem pedir
confirmação (ver "Extração automática").

### Extração automática (pré-requisito de toda skill)

O usuário **não precisa extrair nada antes** de pedir uma skill. Ao ser acionada, a skill que
depende de `md/` verifica se o texto existe e, se faltar, aciona **ela mesma** o estágio de extração
(sem perguntar): PDF → `extrator-pdf`; `.docx` → `extrair_texto.py`; mídia (só quando a skill usa
prova oral, como `alegacoes-finais` e `relatorio-audiencia`) → `transcrever-midia`. Skills **em lote** extraem todas as
origens pendentes de `input/` (a `resumidor-pecas`, só os `.pdf` e `.docx`); skills **sob demanda, por caso** (`denuncia`, `apelacao`,
`contrarrazoes`, `anpp-manifestacao`, `manutencao-prisao`, `defesa-previa`, `valentina`, `localizar-pessoa`) extraem **só o PDF do caso**
(o PDF cujo nome contém o CNJ ou nome-base indicado, ou o único PDF de `input/`). Se não houver nem
`md` nem a origem, a skill informa e pede o arquivo. A extração é idempotente: não refaz o que já
existe. Páginas `OCR PENDENTE` seguem as regras do `extrator-pdf` (nunca enviar a LLM externa sem
autorização expressa).

## Skills disponíveis

Todas leem o texto em `md/<base>.md`. Quanto à **saída** no `output/` plano, no fluxo dos **autos**
(nome-base = número CNJ do processo) vale a regra (ver "Restrição do `output/` plano"):

- **`esquematizar-processos`** grava no **nome-base puro** `output/<base>.md` — é o relatório
  canônico dos autos.
- **As demais skills do fluxo dos autos** gravam com **sufixo próprio**
  `output/<base>-<nome-da-skill>.md` (`-flagrante`, `-alegacoes-finais`, `-denuncia`, `-apelacao`,
  `-contrarrazoes`, `-anpp-manifestacao`, `-manutencao-prisao`, `-defesa-previa`, `-valentina`, `-localizar-pessoa`), convivendo com aquele
  relatório no mesmo nome-base quando ele existir. Todas leem `md/<base>.md`; só a
  `anpp-manifestacao` usa o relatório do `esquematizar-processos` como apoio opcional.
- **Skills sob demanda, por caso (não rodam em lote):** `denuncia`, `apelacao`, `contrarrazoes`,
  `anpp-manifestacao`, `manutencao-prisao`, `defesa-previa`, `valentina` e `localizar-pessoa` dependem de decisão do
  usuário (objetivo recursal, cabimento, pedido de revogação, encaminhamento, pessoa a localizar) e só rodam a pedido expresso, para o
  caso indicado. A `valentina` é interativa em quatro etapas e só é acionada pelo nome.
- **`relatorio-audiencia`** é um **fluxo à parte** (a fonte é a própria transcrição, não o auto):
  grava um relatório por audiência em `output/<base-da-primeira-mídia>-relatorio-audiencia.md`.
- **`resumidor-pecas`** é um **fluxo à parte** (triagem de peças avulsas, nome-base = nome da peça,
  não o número do processo): grava `output/<peça>.md` + um `indice.md` consolidado; não colide com
  o fluxo dos autos. Roda **em lote sobre `input/`**: indexa todo `.pdf` e `.docx` da pasta (ou só
  as peças apontadas), extraindo o que faltar, e pula as que já constam do `indice.md`. Não varre
  `md/*.md` (compartilhado com os autos e as transcrições) e ignora as mídias.

- **`extrator-pdf`** (`.agents/skills/extrator-pdf/`) — extrai cada PDF de `input/` para
  `md/`, página por página, usando Tesseract nas páginas com menos de 500 caracteres.
- **`transcrever-midia`** (`.agents/skills/transcrever-midia/`) — transcreve localmente arquivos
  de áudio e vídeo de `input/` para `md/<base>-transcricao.md`, com timestamps e metadados de
  associação, usando FFmpeg e faster-whisper.
- **`relatorio-audiencia`** (`.agents/skills/relatorio-audiencia/`) — relatório executivo de
  audiência com base **exclusiva** na transcrição (identificação, resumo, incidentes, depoimentos com
  marcação de tempo, pontos controvertidos, contradições e providências); dado ausente não interrompe
  o trabalho. Em lote, um por audiência (junta as partes). Grava
  `output/<base>-relatorio-audiencia.md`.
- **`alegacoes-finais`** (`.agents/skills/alegacoes-finais/`) — redige minuta de alegações
  finais em ação penal analisando conjuntamente `md/<base>.md` e todas as
  `md/*-transcricao.md` associadas ao processo (pelo CNJ ou pelas mídias em `input/`, na ordem do nome). Uma transcrição nunca é tratada como auto
  independente. Grava `output/<base>-alegacoes-finais.md`.
- **`analisar-flagrante`** (`.agents/skills/analisar-flagrante/`) — analisa autos de prisão
  em flagrante e gera um relatório estruturado por auto. Grava `output/<base>-flagrante.md`
  (sufixo, não o nome-base puro — ver Convenções).
- **`denuncia`** (`.agents/skills/denuncia/`) — **autônoma**: redige a denúncia criminal com base
  exclusiva no texto do auto em `md/<base>.md`, sem depender do relatório do
  `esquematizar-processos`. Usa as denúncias reais em `.agents/skills/denuncia/references/`
  (indexadas em `references/indice.md`, para disclosure progressivo) só como referência de forma e
  estilo. Só roda a **pedido expresso**. Grava `output/<base>-denuncia.md` (sufixo, não o
  nome-base puro — ver Convenções).
- **`apelacao`** (`.agents/skills/apelacao/`) — minuta de apelação criminal do MP (interposição e
  razões) a partir da sentença em `md/<base>.md`. Grava `output/<base>-apelacao.md`.
- **`contrarrazoes`** (`.agents/skills/contrarrazoes/`) — minuta de contrarrazões a apelação
  defensiva. Grava `output/<base>-contrarrazoes.md`.
- **`anpp-manifestacao`** (`.agents/skills/anpp-manifestacao/`) — manifestação e notificações de ANPP,
  com o cabimento já decidido pelo Promotor. Grava `output/<base>-anpp-manifestacao.md`.
- **`manutencao-prisao`** (`.agents/skills/manutencao-prisao/`) — manifestação pela manutenção da
  prisão preventiva, em resposta ao pedido de revogação feito na resposta à acusação, com base
  exclusiva na denúncia e no documento que fundamentou a custódia (audiência de custódia ou decisão
  avulsa). Grava `output/<base>-manutencao-prisao.md`.
- **`defesa-previa`** (`.agents/skills/defesa-previa/`) — manifestação sobre defesa prévia ou resposta
  à acusação: rebate só as preliminares (como nas contrarrazões) e o eventual pedido de revogação da
  preventiva (montado a partir do template da `manutencao-prisao`, fonte única desse texto),
  reservando o mérito para o momento oportuno. Grava `output/<base>-defesa-previa.md`.
- **`valentina`** (`.agents/skills/valentina/`) — analista jurídica em quatro etapas validadas
  (relatório, encaminhamento, fundamentação, manifestação). Grava `output/<base>-valentina.md` ao final.
- **`localizar-pessoa`** (`.agents/skills/localizar-pessoa/`) — endereços, diligências e situação de
  localização de pessoas nos autos. Grava `output/<base>-localizar-pessoa.md`. Pesquisa externa só
  com autorização expressa, caso a caso, e sem enviar o CNJ.
- **`md-to-docx`** (`.agents/skills/md-to-docx/`) — **apresentação**, fora do pipeline de geração:
  converte, por script e a pedido, `output/<nome>.md` em `output/<nome>.docx` editável, com o template
  do projeto (Arial 12, espaçamento 1,5, recuo de 1,25 cm, citações recuadas). Não regera conteúdo;
  `.docx` existente só é refeito com `--refazer` (o anterior vai para `output/versoes/`).
- **`indexador-denuncias`** (`.agents/skills/indexador-denuncias/`) — **manutenção**, fora do pipeline:
  converte uma pasta de denúncias `.docx` indicada pelo usuário em `denuncia/references/` e atualiza
  `references/indice.md`.
- **`esquematizar-processos`** (`.agents/skills/esquematizar-processos/`) — esquematiza autos
  de um processo e gera um relatório esquemático `.md` (resumo do fato, pessoas e suas ações,
  provas técnicas com `fls.`, linha do tempo, análise jurídica, consistência da prova e análise de confiança).
- **`resumidor-pecas`** (`.agents/skills/resumidor-pecas/`) — lê peças processuais (originadas
  de `.docx` ou `.pdf`) e gera, para cada uma, um `.md` com frontmatter (arquivo de origem,
  tipo de peça e resumo em até 4 linhas) seguido do texto integral, além de um `indice.md`
  consolidado para disclosure progressivo.

## Convenções

- **Skills** ficam sempre em `.agents/skills/<nome-da-skill>/`, com o `SKILL.md` e quaisquer
  arquivos de apoio dentro da própria pasta da skill, no **padrão Agent Skills** (funciona com
  Claude, Gemini, Codex e outros agentes). Subpastas, conforme a necessidade:
  - `scripts/` — código executável da skill (rodar com `uv run python`).
  - `assets/` — modelos e recursos estáticos: formulário/gabarito com placeholders, a estrutura
    que a skill preenche. Versionado no Git.
  - `references/` — material de consulta lido sob demanda (disclosure progressivo): exemplos usados
    só como referência de forma/estilo (nunca como fonte de fatos). **Versionado no Git, com os
    exemplos anonimizados** (FULANO DE TAL, Beltrano de Tal etc.); anonimize qualquer exemplo novo
    antes de gravá-lo. **Exceção:** `denuncia/references/` (denúncias reais) é sigilosa e fica fora do
    Git, salvo o `.gitkeep`.
- **Base compartilhada:** `.agents/references/` guarda a base de teses e jurisprudência
  (`teses.md`, `julgados.md`) usada por `alegacoes-finais`, `apelacao`, `contrarrazoes`, `defesa-previa` e `valentina`, em **uma cópia só**
  (não duplique nas skills). **Sigilosa: fica fora do Git** (ver `.gitignore`). O usuário a gera
  exportando suas notas do Google Keep num documento único do Google Docs, baixado em Markdown; cada
  exportação substitui o arquivo, então não edite a base direto (mudanças duradouras vão para o Keep).
  Se `teses.md` ou `julgados.md` não existir, a skill avisa e segue só com a pesquisa externa. Consulte-a de forma seletiva (`grep` pelos títulos), nunca inteira. A
  base é **curada pelo usuário**: seus itens podem e devem ser usados, se cabíveis à posição
  defendida na peça, **sem** verificação de vigência na web (esta vale só para fontes de fora).
- **Pastas do pipeline são compartilhadas** (`input/`, `md/`, `output/`, planas — ver seção
  "Pipeline de pastas"). **Não** crie subpastas por skill.
- Ao adicionar uma skill nova, repita o padrão: pasta em `.agents/skills/`; ela consome
  `md/<base>.md` e grava em `output/`. **Escolha o nome de saída para não colidir:** no fluxo dos
  autos, `output/<base>.md` é reservado ao relatório canônico do `esquematizar-processos`; qualquer
  outra skill desse fluxo grava com **sufixo próprio** `output/<base>-<nome-da-skill>.md`.

### Processamento em lote e idempotência (padrão obrigatório)

O pipeline tem **dois estágios idempotentes**. Este é o padrão do projeto e vale também para
as skills futuras:

- **Estágio de extração (input → md):** PDFs e `.docx` produzem `md/<base>.md`; mídias produzem
  `md/<base>-transcricao.md`. **Pula** origens cuja saída correspondente já exista.
- **Estágio de skill (md → output):** a skill consome sempre o `md/<base>.md` (nunca o
  PDF/`.docx` direto). Se o usuário não apontar arquivo(s) específico(s), processa **todos** os
  `md/*.md`, gerando **um artefato por origem** (nunca consolide vários processos num só
  artefato). **Pula** os que já tiverem a **sua própria** saída — cada skill afere a idempotência
  contra o nome que ela mesma grava: `output/<base>.md` para o `esquematizar-processos`;
  `output/<base>-<nome-da-skill>.md` para as demais skills do fluxo dos autos.
- **Transcrições não são autos:** arquivos `md/*-transcricao.md` ou com
  `tipo_documento: transcricao_midia` são fontes complementares. Não entram no lote como processos
  independentes; as skills que usam prova oral (`alegacoes-finais`, `apelacao`, `contrarrazoes`,
  `valentina`) as associam ao auto correspondente e as analisam com ele, pelas regras abaixo. A
  exceção é a `relatorio-audiencia`, cuja fonte é a própria transcrição: processa também as sem CNJ
  cuja mídia já saiu de `input/` (agrupamento definido no `SKILL.md` dela).
- **Transcrições: associação e ordem.** Uma audiência pode ter **várias gravações** (partes), e um
  processo pode ter **mais de uma audiência**. Fluxo de trabalho do projeto: em `input/` ficam
  **só as mídias do processo em andamento**, e o **nome do arquivo indica a ordem de gravação**.
  - *Associação:* (i) com CNJ no nome da mídia ou no frontmatter (`processo_cnj`), a transcrição
    pertence àquele processo; (ii) **sem CNJ**, só é candidata se a mídia de origem
    (`arquivo_origem`) **ainda estiver em `input/`**; sendo **um único** auto em elaboração, todas as
    transcrições candidatas pertencem a ele, sem perguntar; com **mais de um** auto, pergunte antes.
    Transcrições sem CNJ cuja mídia já saiu de `input/` não são associadas (são de trabalhos
    anteriores) e devem ser listadas como não utilizadas.
  - *Ordem:* leia as transcrições de um processo ordenadas pelo **nome da mídia de origem, em ordem
    natural** (numérica: `_2` antes de `_10`). Trate-as como uma **sequência contínua**: um
    depoimento pode começar no fim de uma parte e continuar no início da seguinte, e a marcação de
    tempo `[MM:SS]` **recomeça em cada arquivo**.
  - *Citação:* havendo mais de uma gravação, cite a prova oral com o nome da mídia, sem extensão, e o
    tempo, por exemplo "(mídia audiencia_1_V, 12:30)". Havendo uma só, basta "(mídia, 12:30)".
- **Nome-base espelhado em toda a cadeia:** `123.pdf` → `md/123.md` → `output/123.md`
  (`esquematizar-processos`) ou `output/123-<skill>.md` (demais). É isso que torna a
  correspondência origem↔extração↔saída inequívoca. Mídias são a exceção deliberada na extração:
  usam `md/<base>-transcricao.md` para coexistir com o auto.
- **Restrição do `output/` plano (importante):** como `output/` é plano e todas as skills geram
  `.md`, o espaço de nomes é único. Para evitar colisão no fluxo dos autos, **apenas o
  `esquematizar-processos` grava no nome-base puro** `output/<base>.md` (relatório canônico); todas
  as demais skills desse fluxo (ver a lista em "Skills disponíveis") gravam com **sufixo próprio**
  `output/<base>-<nome-da-skill>.md`. Assim, o relatório e os demais artefatos coexistem no mesmo
  nome-base, e uma skill pode **consumir** o relatório sem sobrescrevê-lo (hoje, só a
  `anpp-manifestacao`, como apoio opcional). (O `resumidor-pecas` está em outro universo de nomes — peças avulsas — e não
  entra nessa disputa.) Para **refazer** um artefato já existente, **aponte o arquivo
  explicitamente** ou peça reprocessamento: a skill **arquiva a versão anterior** em
  `output/versoes/` antes de gravar a nova (ver "Versões anteriores").
- **Versões anteriores (`output/versoes/`):** ao **refazer** um artefato que já existe, a skill
  **não sobrescreve às cegas**. Antes de gravar, arquiva o arquivo atual com
  `uv run python scripts/arquivar_versao.py output/<arquivo>.md`, que o move para
  `output/versoes/<nome>-AAAA-MM-DD-HHMM.md`. O artefato vigente fica sempre em
  `output/<nome>.md`. Regras: (i) só um **novo ciclo** (reprocessamento pedido ou arquivo apontado
  explicitamente) arquiva; ajustes pontuais na mesma sessão sobrescrevem a versão atual, para não
  gerar dezenas de versões; (ii) a idempotência e a listagem de `output/` olham **só o nível de
  cima**, nunca `output/versoes/`; (iii) a pasta herda o sigilo de `output/` (ignorada pelo Git).
- **Nunca trate o relatório do `esquematizar-processos` como "já processado" por outra skill:** cada
  skill afere idempotência contra o **seu próprio** nome de saída, jamais contra `output/<base>.md`
  quando este for a fonte.
- Ao final, cada estágio informa em texto quantas origens foram processadas, quantas foram
  ignoradas (já tinham saída) e os nomes dos artefatos gerados.

## Ambiente Python (uv)

O projeto usa **`uv`** para gerir o ambiente. As dependências ficam no `pyproject.toml`
(ex.: `python-docx`, usada pela `resumidor-pecas` para ler `.docx`; `pymupdf`, usada pelo
skill `extrator-pdf`).

- Adicionar dependência: `uv add <pacote>`.
- Executar scripts: `uv run python <caminho-do-script> ...` — o `uv run` cria/sincroniza o
  `.venv/` automaticamente. Nunca use o Python global nem crie `.venv` manualmente.

## Versionamento e sigilo

São **dados sigilosos** e ficam fora do GitHub (ignorados pelo `.gitignore`, exceto os
`.gitkeep` que preservam a estrutura de pastas):

- `input/`, `md/` e `output/` — autos de entrada, texto extraído e peças/relatórios gerados.
- `.agents/skills/denuncia/references/` — as denúncias reais usadas como referência de estilo.
- `.agents/references/` — a base de teses e julgados (`teses.md`, `julgados.md`).

Nunca remova essas entradas do `.gitignore`: elas permitem compartilhar as skills via GitHub
sem expor dados de processos.
