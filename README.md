# Promotoria IA — Biblioteca de Skills

Biblioteca de **skills** no padrão aberto [Agent Skills](https://agentskills.io), usável com Claude Code, Gemini CLI/Antigravity e outros agentes, de apoio ao trabalho na
promotoria. Cada skill automatiza uma tarefa jurídica específica — analisar autos, esquematizar
processos, redigir alegações finais, minutar denúncias — a partir de um **pipeline comum** de
extração e reaproveitamento do texto dos documentos.

O objetivo é extrair o texto de cada documento **uma única vez** (com OCR quando necessário) e
reutilizá-lo em qualquer skill, economizando tokens e centralizando o reconhecimento de texto.

> ⚠️ **Sigilo processual.** As pastas de dados (`input/`, `md/`, `output/`) e os `references/` reais
> das skills **não** vão para o GitHub (ver [Sigilo e versionamento](#sigilo-e-versionamento)).
> O repositório compartilha **apenas as skills** — nunca autos ou peças.

## Pipeline

Todo o trabalho segue três estágios, com pastas **planas e compartilhadas** na raiz:

```
input/                         md/                      output/
(PDFs, .docx e mídias)   →   (texto em Markdown)   →   (.md gerados)
  origem          extração (uma vez)          skills
```

- **`input/`** — documentos e mídias de origem (PDF, `.docx`, áudio e vídeo), sem subpastas.
- **`md/`** — o conteúdo extraído em Markdown, com nome-base espelhado para documentos
  (`123.pdf` → `md/123.md`) e sufixo próprio para transcrições
  (`123.mp4` → `md/123-transcricao.md`).
- **`output/`** — os artefatos gerados pelas skills, em `.md` (ver
  [convenção de nomes](#convenção-de-nomes-de-saída)).

**As skills nunca leem o PDF/`.docx` direto — consomem sempre o `md/<base>.md`.** Se o `md/` de
uma origem ainda não existir, rode antes o estágio de extração.

### Estágio de extração (produz o `md/`)

- **PDFs** → skill [`extrator-pdf`](.agents/skills/extrator-pdf/SKILL.md), que avalia cada página
  e usa **Tesseract OCR** quando houver menos de 500 caracteres de texto nativo.
- **`.docx`** → script `extrair_texto.py` (da skill `resumidor-pecas`), que grava direto em `md/`.
- **Áudio e vídeo** → skill [`transcrever-midia`](.agents/skills/transcrever-midia/SKILL.md), que
  extrai o áudio com **FFmpeg** e o transcreve localmente com **faster-whisper** (modelo `medium`
  por padrão; ver "Transcrição: modelo e desempenho") em `md/<base>-transcricao.md`, sem colidir
  com o Markdown do PDF.

## Skills disponíveis

O estágio de entrada é a skill [`extrator-pdf`](.agents/skills/extrator-pdf/): ela converte
`input/<base>.pdf` em `md/<base>.md`, página por página, recorrendo ao Tesseract abaixo do limiar
de 500 caracteres.

Todas leem `md/<base>.md`. O **fluxo dos autos** (nome-base = número CNJ do processo) reúne:

| Skill | O que faz | Saída |
|---|---|---|
| [`esquematizar-processos`](.agents/skills/esquematizar-processos/) | Extrai e organiza os fatos dos autos: resumo do fato, pessoas e ações, provas técnicas (com `fls.`), linha do tempo, análise jurídica, consistência da prova e análise de confiança. **Relatório canônico** dos autos. | `output/<base>.md` |
| [`analisar-flagrante`](.agents/skills/analisar-flagrante/) | Analisa autos de prisão em flagrante e gera um relatório estruturado por auto (por indiciado). | `output/<base>-flagrante.md` |
| [`alegacoes-finais`](.agents/skills/alegacoes-finais/) | Analisa conjuntamente os autos e as transcrições de mídia associadas (pelo CNJ ou pelas mídias em `input/`, em ordem de nome) para redigir as alegações finais. | `output/<base>-alegacoes-finais.md` |
| [`denuncia`](.agents/skills/denuncia/) | **Etapa opcional e autônoma.** Redige a denúncia criminal com base exclusiva em `md/<base>.md`, sem depender do relatório do `esquematizar-processos`. Só roda a **pedido expresso**. | `output/<base>-denuncia.md` |

Skills **sob demanda**, por caso (só rodam a pedido expresso; não rodam em lote):

| Skill | O que faz | Saída |
|---|---|---|
| [`apelacao`](.agents/skills/apelacao/) | Minuta de apelação criminal do MP (interposição e razões), a partir da sentença. | `output/<base>-apelacao.md` |
| [`contrarrazoes`](.agents/skills/contrarrazoes/) | Minuta de contrarrazões a apelação defensiva. | `output/<base>-contrarrazoes.md` |
| [`anpp-manifestacao`](.agents/skills/anpp-manifestacao/) | Manifestação e notificações de ANPP, com o cabimento já decidido. | `output/<base>-anpp-manifestacao.md` |
| [`valentina`](.agents/skills/valentina/) | Analista jurídica em quatro etapas validadas; acionada só pelo nome. | `output/<base>-valentina.md` |
| [`localizar-pessoa`](.agents/skills/localizar-pessoa/) | Endereços, diligências e situação de localização de pessoas. Pesquisa externa só com autorização. | `output/<base>-localizar-pessoa.md` |

Fora do fluxo dos autos:

| Skill | O que faz | Saída |
|---|---|---|
| [`resumidor-pecas`](.agents/skills/resumidor-pecas/) | Lê peças processuais avulsas e gera, para cada uma, um `.md` com frontmatter (origem, tipo, resumo) + texto integral, além de um `indice.md` consolidado para disclosure progressivo. | `output/<peça>.md` + `output/indice.md` |
| [`indexador-denuncias`](.agents/skills/indexador-denuncias/) | Manutenção: converte uma pasta de denúncias `.docx` em `denuncia/references/` e atualiza o índice. | `.agents/skills/denuncia/references/` |
| [`transcrever-midia`](.agents/skills/transcrever-midia/) | Transcreve localmente áudio e vídeo com FFmpeg e faster-whisper (modelo `medium` por padrão), com marcação de tempo `[MM:SS]` e metadados de associação. | `md/<base>-transcricao.md` |

## Como usar

As skills são acionadas por **linguagem natural** — o agente reconhece o pedido e dispara a
skill certa. Rodar **em lote** significa não apontar arquivo específico: a skill classifica os
artefatos aplicáveis em `md/`, processa os que ainda não têm saída e pula os já feitos.

A extração é **automática**: ao pedir qualquer skill, ela extrai antes o que faltar. Se preferir extrair
antes por conta própria (se ainda houver só PDFs em `input/`):

> Extraia o texto de todos os PDFs de `input/` para `md/`.

Para transcrever todas as mídias ainda não processadas:

> Transcreva localmente os áudios e vídeos de `input/` para `md/`.

Para usar a prova oral na mesma minuta, deixe em `input/` **só as mídias do processo em andamento**,
com nomes que indiquem a **ordem de gravação** (uma audiência pode ter várias partes, e o processo,
mais de uma audiência), por exemplo `input/audiencia_1_V.mp4`, `input/audiencia_2_V.mp4`. O número
CNJ no nome (`input/1502524-61.2024.8.26.0599-audiencia-1.mp4`) é opcional, mas deixa a associação
inequívoca. As skills leem as transcrições em ordem de nome, como uma sequência contínua. Peça:

> Elabore as alegações finais considerando os autos e a mídia correspondente.

Depois, exemplos de acionamento em lote:

> Esquematize todos os processos.
>
> Analise todos os autos de flagrante.
>
> Elabore as alegações finais de todos os processos.

A **denúncia** é autônoma: não depende do esquematizador e atende o pedido direto. Se o PDF do caso
ainda não foi extraído, a extração é acionada automaticamente. Basta pedir, por caso:

> Elabore a denúncia do processo 1502524-61.2024.8.26.0599.

Para trabalhar um único auto (ou **refazer** um artefato existente), aponte o arquivo — a skill
então arquiva a versão anterior em `output/versoes/` e grava a nova:

> Elabore as alegações finais do `md/1502524-61.2024.8.26.0599.md`.

## Convenção de nomes de saída

Como `output/` é **plano** e todas as skills geram `.md`, o espaço de nomes é único. Para as
skills do **fluxo dos autos** conviverem no mesmo nome-base sem colisão:

- **Apenas o `esquematizar-processos`** grava no nome-base puro `output/<base>.md` (o relatório
  canônico dos autos).
- **As demais** gravam com **sufixo próprio**: `output/<base>-<nome-da-skill>.md`
  (`-flagrante`, `-alegacoes-finais`, `-denuncia`).

Assim, para um mesmo auto `<base>`, as quatro saídas coexistem:

```
output/<base>.md                     ← esquematizar-processos (relatório)
output/<base>-flagrante.md           ← analisar-flagrante
output/<base>-alegacoes-finais.md    ← alegacoes-finais
output/<base>-denuncia.md            ← denuncia
```

## Processamento em lote e idempotência

O pipeline tem **dois estágios idempotentes** (padrão obrigatório do projeto):

- **Extração (input → md):** documentos produzem `md/<base>.md`; mídias produzem
  `md/<base>-transcricao.md`. O estágio **pula** origens que já tenham sua saída correspondente.
- **Skill (md → output):** processa todos os `md/*.md` sem a saída correspondente, gerando **um
  artefato por origem** (nunca consolida vários processos num só); **pula** os que já tiverem a
  **sua própria** saída. Cada skill afere a idempotência contra o nome que **ela mesma** grava —
  jamais contra `output/<base>.md` quando este for a fonte (o relatório).

Reprocessar exige pedido explícito (ou apontar o arquivo). Nesse caso a skill move a versão antiga
para `output/versoes/<nome>-AAAA-MM-DD-HHMM.md` (via `scripts/arquivar_versao.py`) antes de gravar a
nova; o artefato vigente fica sempre em `output/<nome>.md`.

## Uso com Claude Code e Gemini

A fonte de verdade é neutra quanto ao provedor:

- `AGENTS.md` — instruções comuns.
- `.agents/skills/` — as skills (padrão Agent Skills), lidas diretamente pelo Gemini CLI e demais
  agentes que seguem a convenção `.agents/`.

Os demais arquivos são apenas pontes finas:

- `CLAUDE.md` e `GEMINI.md` contêm só `@AGENTS.md`.
- `.claude/skills` é um vínculo local (symlink no Mac/Linux, junction no Windows) para
  `../.agents/skills`, pois o Claude Code só lê `.claude/skills`. **Não é versionado**: é criado
  por `uv run python scripts/setup.py`.

Edite somente `AGENTS.md` e `.agents/skills/`. Não mantenha cópias paralelas.

## Estrutura do repositório

```
.
├── input/                 # origens (PDF/.docx/áudio/vídeo) — sigiloso, fora do Git
├── md/                    # texto extraído — sigiloso, fora do Git
├── output/                # artefatos gerados — sigiloso, fora do Git
│   └── versoes/           # versões anteriores arquivadas ao refazer uma peça
├── .agents/
│   ├── skills/            # fonte única das skills
│   │   ├── extrator-pdf/           # extração página a página + Tesseract OCR
│   │   ├── transcrever-midia/       # transcrição local com FFmpeg + faster-whisper
│   │   ├── esquematizar-processos/
│   │   ├── analisar-flagrante/
│   │   ├── alegacoes-finais/
│   │   ├── denuncia/
│   │   ├── resumidor-pecas/
│   │   ├── apelacao/ contrarrazoes/ anpp-manifestacao/
│   │   ├── valentina/ localizar-pessoa/
│   │   └── indexador-denuncias/
│   └── references/        # teses.md e julgados.md (base compartilhada)
├── .claude/
│   └── skills -> ../.agents/skills   # vínculo local (setup.py), fora do Git
├── scripts/
│   ├── setup.py           # configuração local (vínculo + checagem de ffmpeg/tesseract)
│   └── arquivar_versao.py # move a versão anterior de um artefato para output/versoes/
├── AGENTS.md              # instruções comuns do repositório
├── CLAUDE.md              # ponte (@AGENTS.md)
├── GEMINI.md              # ponte (@AGENTS.md)
├── pyproject.toml         # dependências (uv)
└── README.md
```

Cada skill vive em `.agents/skills/<nome>/` com seu `SKILL.md` e assets:

- **`scripts/`** — código da skill, executado com `uv run python`.
- **`assets/`** — gabarito com placeholders, a estrutura que a skill preenche (vai para o Git).
- **`references/`** — material de consulta lido sob demanda. **Por padrão é sigiloso e fica fora do
  Git** (casos reais usados só como referência de forma/estilo, nunca como fonte de fatos); só vão
  ao Git as exceções liberadas no `.gitignore` (hoje, `cabimento-anpp.md`).

## Transcrição: modelo e desempenho

A skill [`transcrever-midia`](.agents/skills/transcrever-midia/) usa por padrão o modelo **`medium`**
do Whisper, na CPU, com quantização `int8`: o mesmo comando funciona em Mac (inclusive Apple
Silicon) e em Windows, sem GPU. Ele erra menos que o `small` em nomes próprios, números e termos
jurídicos, e usa uns 2 GB de RAM (16 GB bastam).

| Modelo | Velocidade medida (Mac M1, CPU) | 2h30 de áudio | Quando usar |
|---|---|---|---|
| `small` | 6,3× o tempo real | cerca de 25 min | rascunho ou áudio limpo (`--model small`) |
| **`medium`** (padrão) | 2,2× | cerca de 70 min | audiências e depoimentos |
| `turbo` | 2,3× | cerca de 65 min | sem ganho de velocidade na CPU; pode valer com placa NVIDIA |

- **Rode em segundo plano** nas audiências longas. A skill é idempotente: não refaz mídias que já
  têm transcrição.
- **Primeira execução:** os pesos (uns 1,5 GB no `medium`) são baixados uma vez e ficam no cache do
  usuário; em outra máquina o download se repete. `--local-files-only` impede qualquer download.
- **Windows com placa NVIDIA:** `--device cuda --compute-type float16` acelera muito (exige CUDA 12 e
  cuDNN). No Mac não há aceleração por GPU neste fluxo.
- **Formato:** cada trecho começa por `[MM:SS]` (`[H:MM:SS]` a partir de 1 hora), o início do trecho
  na mídia, usado para **citar e conferir** a prova oral (por exemplo, "mídia, 12:30"); não é folha
  (`fls.`). A marcação recomeça em cada arquivo.
- **Confira na mídia** nomes de pessoas e lugares, números e termos técnicos antes de usá-los numa
  peça: modelos diferentes divergem em cerca de 12% das palavras, e os erros se concentram nesses
  itens.

## Atualizar a base de conhecimento

As skills de redação aprendem estilo e jurisprudência de duas bases que você mantém. Uma é
**sigilosa** e fica só na sua máquina; a outra é **pública** e vai para o Git.

### Denúncias de modelo (`.agents/skills/denuncia/references/`)

São denúncias **reais** suas, usadas pela `denuncia` apenas como referência de forma e estilo
(nunca como fonte de fatos). A pasta tem uma peça `.md` por denúncia e um `indice.md` com um resumo
de 3 a 4 frases de cada uma (sujeitos, conduta nuclear, contexto e prisão, enquadramento). A skill
lê só o índice, escolhe o modelo mais próximo do caso e abre apenas aquela peça. **Por serem
sigilosas, ficam fora do Git**; o índice e as peças só existem nas suas máquinas.

**Adicionar ou atualizar denúncias**

1. Junte as novas denúncias em `.docx` numa pasta **fora do repositório** (por exemplo,
   `~/Documents/denuncias-novas`). Não use `input/`: as `.docx` dali seguem o fluxo do
   `resumidor-pecas`.
2. Peça ao assistente, indicando a pasta:

   > Indexe as denúncias da pasta `~/Documents/denuncias-novas`.

   A skill [`indexador-denuncias`](.agents/skills/indexador-denuncias/) converte cada `.docx` em
   `.md` (com o mesmo nome, só trocando a extensão), grava em `denuncia/references/`, redige o
   resumo de cada peça nova e atualiza o `indice.md`. Ela pergunta a pasta se você não a indicar e
   nunca altera nem apaga as `.docx` originais.
3. A rodada é **incremental**: só entram peças novas ou alteradas. Para **atualizar** uma peça já
   indexada, coloque a `.docx` revisada com o **mesmo nome** (ela é reconvertida e ressumida
   quando for mais recente que o `.md`). Para **refazer tudo**, peça isso expressamente.
4. Confira por amostragem duas ou três entradas do `indice.md` contra as peças (capitulação,
   quantidades), como a própria skill faz ao final.

**Remover um modelo:** apague o `.md` da peça em `denuncia/references/` e apague, no `indice.md`, o
bloco dela (o cabeçalho `### <nome>.md` e o parágrafo de resumo logo abaixo). Não apague o
`indice.md`. A skill de indexação, quando rodar de novo, também descarta entradas sem peça
correspondente; o comando abaixo faz só essa limpeza, com uma pasta de entradas vazia:

```bash
mkdir vazio   # pasta temporária vazia, na raiz do projeto
uv run python .agents/skills/indexador-denuncias/scripts/montar_indice.py .agents/skills/denuncia/references vazio
rmdir vazio
```

**Cuidados**
- O nome `indice` é reservado: uma `.docx` chamada "indice" precisa ser renomeada.
- Só `.docx`: `.doc`, `.odt`, `.rtf` e `.pdf` são ignorados (converta antes para `.docx`). Peça
  digitalizada como imagem, sem texto, é sinalizada e não é resumida.
- Escolha como modelo as peças cujo estilo você quer reproduzir; quantidade importa menos que
  variedade de tipos penais.
- Como não vão para o Git, **mantenha backup** dessa pasta (disco criptografado ou pasta privada) e
  leve-a à outra máquina por esse meio.

### Teses e jurisprudência (`.agents/references/teses.md` e `julgados.md`)

Base **compartilhada** pelas skills `apelacao`, `contrarrazoes` e `valentina`, em **uma cópia só**
(não duplique dentro das skills). Não é sigilosa e **vai para o Git**: editar o arquivo atualiza as
três skills.

**Como as skills leem:** os arquivos são grandes (cerca de 640 KB), então nunca são lidos
inteiros. A skill lista os títulos (`grep -n '^# ' ...`), escolhe os temas pertinentes e lê só
essas seções (`awk`, pelo título). Por isso a **estrutura importa**:

- Cada tema é **um título de nível 1**, `# **Tema curto com palavras-chave**`; o conteúdo vai até o
  próximo título. Use termos que alguém buscaria (por exemplo, "insignificância", "domicílio",
  "fundada suspeita", "dosimetria"). Títulos repetidos são aceitos: a skill lê todas as ocorrências.
- `teses.md`: o argumento jurídico do tema, em texto corrido, com o fundamento legal e as remissões.
- `julgados.md`: a **ementa literal**, conforme obtida de fonte oficial, e, ao final, a **citação
  completa** (tribunal, órgão julgador, classe e número, relator, data do julgamento e da
  publicação), por exemplo `(AgRg no AREsp n. 0.000.000/SP, relator Ministro ..., Quinta Turma,
  julgado em ..., DJEN de ...)`.

**Adicionar um precedente ou uma tese**

1. Localize o julgado **em fonte oficial** (sites do STJ, STF ou TJSP) e copie a ementa e os dados
   completos. Notícias de portais jurídicos são apenas pista: encontre o julgado original.
2. Procure se o tema já existe, para não duplicar: `grep -n -i 'palavra' .agents/references/julgados.md`.
3. Acrescente a seção `# **Tema**` no fim do arquivo (ou junto ao tema semelhante). Linhas `##`
   dentro de `julgados.md` são tratadas como trecho jornalístico (pista, não citação); linhas
   `Obs.:` ou itens só com link também **não** valem como citação.
4. **Não complete de memória** relator, número ou data. Se o dado faltar, deixe a entrada incompleta
   e assinale `Obs.: dados incompletos, conferir`: a skill vai sinalizá-la ao usuário.
5. **Vigência é responsabilidade sua, não das skills.** A base é curada por você: as skills usam
   seus teses e julgados, se cabíveis à posição defendida na peça, **sem** conferir a vigência na
   web, mesmo que o item seja antigo, sem data ou divirja de outro da base. Só precedentes que
   vierem **de fora** da base são verificados em fonte oficial. Por isso, mantenha a base em dia:
   para **tirar um item de uso**, remova-o ou marque-o com `Obs.: superado por ...` (as skills
   tratam itens com `Obs.` como pista, não como citação).
6. Confira que a estrutura continua legível pelas skills:

   ```bash
   grep -c '^# ' .agents/references/teses.md .agents/references/julgados.md
   awk -v t="TERMO" '/^# /{p = index(tolower($0), tolower(t)) > 0} p' .agents/references/teses.md | head
   ```

7. Salve em UTF-8 e faça o commit (o arquivo é versionado). Não copie a base para dentro das
   pastas das skills.

Se preferir, peça ao assistente: "adicione este julgado à base de julgados", informando o número do
processo; ele deve buscá-lo em fonte oficial e registrar só o que confirmar.

## Mac e Windows

1. `git clone` e `uv sync` (cada máquina tem o seu `.venv`; não o sincronize por nuvem).
2. Instale os executáveis: Mac `brew install ffmpeg tesseract tesseract-lang`; Windows
   `winget install Gyan.FFmpeg` e Tesseract (UB-Mannheim) com o idioma português.
3. `uv run python scripts/setup.py` — cria o vínculo `.claude/skills` e confere o `PATH`.
4. A transcrição usa o modelo `medium` do Whisper, na CPU (igual em Mac e Windows, 16 GB bastam).
   Os pesos (uns 1,5 GB) são baixados na primeira execução em cada máquina; detalhes e tempos em
   "Transcrição: modelo e desempenho". Com placa NVIDIA no Windows, `--device cuda --compute-type
   float16` acelera muito (exige CUDA 12 e cuDNN).
5. `input/`, `md/`, `output/` e `references/` das skills (as denúncias de modelo) não vão pelo Git
   (sigilo): leve-os entre máquinas por disco criptografado ou pasta privada. Já `.agents/references/`
   (teses e julgados) é versionada. Levar o `md/` evita refazer OCR e transcrição.

## Ambiente Python (uv)

O projeto usa [`uv`](https://docs.astral.sh/uv/) para gerir o ambiente. As dependências estão no
`pyproject.toml` (`pymupdf`, usada pelo `extrator-pdf`; `python-docx`, usada pela
`resumidor-pecas`; `faster-whisper`, usada pelo `transcrever-midia`). FFmpeg e Tesseract são
executáveis do sistema e precisam estar no `PATH` para as respectivas skills.

- Adicionar dependência: `uv add <pacote>`
- Executar scripts: `uv run python <caminho-do-script> ...` — o `uv run` cria/sincroniza o
  `.venv/` automaticamente. Nunca use o Python global nem crie `.venv` manualmente.

## Sigilo e versionamento

São **dados sigilosos** e ficam fora do GitHub (ignorados pelo `.gitignore`, exceto os `.gitkeep`
que preservam a estrutura de pastas):

- `input/`, `md/` e `output/` — autos de entrada, texto extraído e peças/relatórios gerados.
- `.agents/skills/**/references/` — os casos reais usados como referência de estilo.

Essas entradas do `.gitignore` permitem **compartilhar as skills** via GitHub sem expor dados de
processos — não as remova.
