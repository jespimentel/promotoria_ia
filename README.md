# Promotoria IA — Biblioteca de Skills

Biblioteca de **skills** no padrão aberto [Agent Skills](https://agentskills.io), de apoio ao
trabalho na promotoria, usável com Claude Code, Gemini CLI/Antigravity, Codex (OpenAI) e outros
agentes. Cada skill automatiza uma tarefa jurídica específica (esquematizar autos, analisar
flagrantes, redigir denúncia, alegações finais, apelação, contrarrazões, manifestação de ANPP,
localizar pessoas) a partir de um **pipeline comum** de extração do texto dos documentos.

O texto de cada documento é extraído **uma única vez** (com OCR ou transcrição local, quando
necessário) e reaproveitado por todas as skills, o que economiza tokens e centraliza o
reconhecimento de texto.

> ⚠️ **Sigilo processual.** As pastas de dados (`input/`, `md/`, `output/`) e os `references/`
> reais das skills **não** vão para o GitHub (ver [Sigilo e versionamento](#sigilo-e-versionamento)).
> O repositório compartilha as skills, nunca autos ou peças.

## Sumário

1. [Instalação](#instalação)
2. [Como usar](#como-usar)
3. [Skills disponíveis](#skills-disponíveis)
4. [Pipeline de pastas](#pipeline-de-pastas)
5. [Prova oral: mídias e transcrições](#prova-oral-mídias-e-transcrições)
6. [Lote, idempotência e versões](#lote-idempotência-e-versões)
7. [Convenção de nomes de saída](#convenção-de-nomes-de-saída)
8. [Gerar o .docx](#gerar-o-docx)
9. [Privacidade: quando a skill pede autorização](#privacidade-quando-a-skill-pede-autorização)
10. [Atualizar as bases de conhecimento](#atualizar-as-bases-de-conhecimento)
11. [Uso com Claude Code, Gemini e Codex](#uso-com-claude-code-gemini-e-codex)
12. [Transcrição: modelo e desempenho](#transcrição-modelo-e-desempenho)
13. [Estrutura do repositório](#estrutura-do-repositório)
14. [Ambiente Python, testes e manutenção](#ambiente-python-testes-e-manutenção)
15. [Sigilo e versionamento](#sigilo-e-versionamento)

## Instalação

Vale para Mac e Windows (e Linux). Faça uma vez por máquina.

1. **Instale o `uv`**, que gere o ambiente Python do projeto:
   - Mac: `brew install uv` (ou `curl -LsSf https://astral.sh/uv/install.sh | sh`);
   - Windows: `winget install astral-sh.uv`.
2. **Instale os executáveis do sistema** usados na extração:
   - Mac: `brew install ffmpeg tesseract tesseract-lang`;
   - Windows: `winget install Gyan.FFmpeg` e o Tesseract (UB-Mannheim,
     `winget install UB-Mannheim.TesseractOCR`) **com o idioma português**.
3. **Clone e prepare o ambiente:**

   ```bash
   git clone https://github.com/jespimentel/promotoria_ia.git
   cd promotoria_ia
   uv sync
   uv run python scripts/setup.py
   ```

   O `uv sync` cria o `.venv/` da máquina (não o sincronize por nuvem). O `setup.py` cria o vínculo
   `.claude/skills` (necessário só para o Claude Code) e confere se `ffmpeg`, `ffprobe` e
   `tesseract` estão no `PATH`.
4. **Instale o agente** que vai usar (Claude Code, Gemini CLI ou Codex) e abra a **raiz do
   repositório** como pasta de trabalho. Veja [Uso com Claude Code, Gemini e Codex](#uso-com-claude-code-gemini-e-codex).
5. **Leve as bases sigilosas**, se você já as tiver em outra máquina: as denúncias de modelo
   (`denuncia/references/`) e a base de teses e julgados (`.agents/references/`) não vêm pelo Git. Copie-os por disco criptografado ou pasta
   privada. Sem eles as skills funcionam, mas sem os exemplos de estilo.

Na primeira transcrição de mídia, os pesos do Whisper (uns 1,5 GB) são baixados uma vez; ver
[Transcrição: modelo e desempenho](#transcrição-modelo-e-desempenho).

**Atualizar uma máquina já instalada:** depois de cada `git pull`, rode `uv sync` e
`uv run python scripts/setup.py`. O `setup.py` refaz o vínculo `.claude/skills` se ele tiver
sumido e, numa máquina com a estrutura antiga (`.claude/skills` como pasta comum), migra sozinho
as peças de modelo para `.agents/skills/*/references/`, guardando a pasta antiga num backup
`.claude/skills-antigo-*` (fora do Git), que você apaga depois de conferir.

## Como usar

1. Coloque os documentos do caso em `input/` (PDF dos autos, `.docx` de peças, áudio e vídeo da
   audiência), sem subpastas. Use o **número CNJ no nome do PDF** (por exemplo,
   `input/1502524-61.2024.8.26.0599.pdf`): ele vira o nome-base de toda a cadeia.
2. Peça ao agente, em linguagem natural, o que quer. Ele reconhece o pedido e aciona a skill certa.
   **Não é preciso extrair nada antes**: a skill extrai o que faltar (PDF, `.docx` ou mídia).
3. O resultado sai em `output/`, em Markdown. Confira, ajuste e, se quiser, peça o `.docx`.

As skills **nunca leem o PDF ou o `.docx` diretamente**: trabalham sobre o texto extraído em
`md/`. Por isso a primeira skill de um caso demora mais (extração e, se for o caso, OCR); as
seguintes reaproveitam o texto.

### Exemplos de pedido

**Skills em lote** (sem apontar arquivo, processam todos os autos pendentes de `md/`):

> Esquematize todos os processos.
>
> Analise todos os autos de flagrante.
>
> Faça o relatório da audiência.
>
> Elabore as alegações finais de todos os processos.

**Skills por caso** (rodam só a pedido, para o caso indicado; se houver mais de um candidato, a
skill pergunta qual):

> Elabore a denúncia do processo 1502524-61.2024.8.26.0599.
>
> Elabore a apelação do processo 1502524-61.2024.8.26.0599: a sentença absolveu o réu do porte de arma.
>
> Elabore as contrarrazões à apelação da defesa no processo 1502524-61.2024.8.26.0599.
>
> Monte a manifestação de ANPP do processo 1502524-61.2024.8.26.0599, audiência em 10/03, às 14h.
>
> Localize o réu FULANO DE TAL nos autos 1502524-61.2024.8.26.0599.
>
> Valentina, analise o processo 1502524-61.2024.8.26.0599.

A **Valentina** só é acionada quando chamada pelo nome e trabalha em quatro etapas, cada uma
validada por você no chat: relatório, encaminhamento, fundamentação e manifestação final.

**Peças avulsas, `.docx` e manutenção:**

> Resuma e indexe as peças de `input/`.
>
> Resuma e indexe só a peça `input/sentenca.pdf`.
>
> Gere o docx das alegações finais do processo 1502524-61.2024.8.26.0599.
>
> Indexe as denúncias da pasta `~/Documents/denuncias-novas`.

**Extração isolada** (opcional, por exemplo para adiantar o OCR ou a transcrição de uma
audiência longa):

> Extraia o texto de todos os PDFs de `input/` para `md/`.
>
> Transcreva localmente os áudios e vídeos de `input/`.

**Refazer** um artefato que já existe: peça o reprocessamento ou aponte o arquivo. A versão
anterior é arquivada em `output/versoes/` antes de a nova ser gravada.

> Refaça as alegações finais do `md/1502524-61.2024.8.26.0599.md`.

## Skills disponíveis

### Estágio de extração (produz o `md/`)

| Skill | O que faz | Saída |
|---|---|---|
| [`extrator-pdf`](.agents/skills/extrator-pdf/) | Extrai o PDF página a página; usa Tesseract OCR nas páginas com menos de 500 caracteres de texto nativo. | `md/<base>.md` |
| [`transcrever-midia`](.agents/skills/transcrever-midia/) | Transcreve localmente áudio e vídeo (FFmpeg + faster-whisper, modelo `medium`), com marcação de tempo `[MM:SS]`. | `md/<base>-transcricao.md` |

Os `.docx` são extraídos pelo script `extrair_texto.py` (da `resumidor-pecas`), que grava em
`md/<base>.md`.

### Relatório de audiência (fonte: a transcrição)

| Skill | O que faz | Saída |
|---|---|---|
| [`relatorio-audiencia`](.agents/skills/relatorio-audiencia/) | Relatório executivo de cada audiência, só com o que está na transcrição: identificação, resumo, incidentes, depoimentos com marcação de tempo, pontos controvertidos, contradições e providências. Junta as partes de uma mesma audiência; dado ausente vira "Não consta na transcrição". | `output/<base-da-primeira-mídia>-relatorio-audiencia.md` |

### Fluxo dos autos, em lote (nome-base = número CNJ)

| Skill | O que faz | Saída |
|---|---|---|
| [`esquematizar-processos`](.agents/skills/esquematizar-processos/) | Relatório esquemático: resumo do fato, pessoas e ações, provas técnicas (com `fls.`), linha do tempo, análise jurídica, consistência da prova e análise de confiança. É o **relatório canônico** dos autos. | `output/<base>.md` |
| [`analisar-flagrante`](.agents/skills/analisar-flagrante/) | Relatório de auto de prisão em flagrante, por indiciado (ocorrência, prova material, tratamento policial, lesões, antecedentes). | `output/<base>-flagrante.md` |
| [`alegacoes-finais`](.agents/skills/alegacoes-finais/) | Minuta de alegações finais, analisando os autos e as transcrições da audiência associadas. | `output/<base>-alegacoes-finais.md` |

### Fluxo dos autos, por caso (só a pedido expresso, nunca em lote)

| Skill | O que faz | Saída |
|---|---|---|
| [`denuncia`](.agents/skills/denuncia/) | Denúncia criminal com base exclusiva no inquérito, no estilo das suas denúncias de modelo. Autônoma: não depende do esquematizar. | `output/<base>-denuncia.md` |
| [`apelacao`](.agents/skills/apelacao/) | Apelação do MP (interposição e razões) a partir da sentença; pergunta o objetivo recursal quando ele não for claro. | `output/<base>-apelacao.md` |
| [`contrarrazoes`](.agents/skills/contrarrazoes/) | Contrarrazões à apelação defensiva. | `output/<base>-contrarrazoes.md` |
| [`anpp-manifestacao`](.agents/skills/anpp-manifestacao/) | Manifestação e notificações de ANPP, com o cabimento já decidido por você. Usa o relatório do esquematizar como apoio, se existir. | `output/<base>-anpp-manifestacao.md` |
| [`manutencao-prisao`](.agents/skills/manutencao-prisao/) | Manifestação pela manutenção da preventiva, contra o pedido de revogação da resposta à acusação, com base só na denúncia e na decisão de custódia (ou decisão avulsa). | `output/<base>-manutencao-prisao.md` |
| [`defesa-previa`](.agents/skills/defesa-previa/) | Manifestação sobre defesa prévia ou resposta à acusação: rebate as preliminares e o pedido de revogação da preventiva (no texto da `manutencao-prisao`); o mérito fica para o momento oportuno. | `output/<base>-defesa-previa.md` |
| [`valentina`](.agents/skills/valentina/) | Analista jurídica em quatro etapas validadas; acionada só pelo nome. | `output/<base>-valentina.md` |
| [`localizar-pessoa`](.agents/skills/localizar-pessoa/) | Endereços, diligências e situação de localização de pessoas nos autos. Pesquisa externa só com autorização. | `output/<base>-localizar-pessoa.md` |

### Fora do fluxo dos autos

| Skill | O que faz | Saída |
|---|---|---|
| [`resumidor-pecas`](.agents/skills/resumidor-pecas/) | Triagem de **todas as peças de `input/`** (`.pdf` e `.docx`; ou só as que você indicar): um `.md` por peça, com frontmatter (origem, tipo, resumo anonimizado) e texto integral, mais um `indice.md` consolidado. Pula as peças já indexadas e ignora as mídias. | `output/<peça>.md` + `output/indice.md` |
| [`md-to-docx`](.agents/skills/md-to-docx/) | Apresentação: converte por script um `.md` de `output/` em `.docx` editável, com o template do projeto. | `output/<nome>.docx` |
| [`indexador-denuncias`](.agents/skills/indexador-denuncias/) | Manutenção: converte uma pasta de denúncias `.docx` em modelos da skill `denuncia` e atualiza o índice. | `.agents/skills/denuncia/references/` |

## Pipeline de pastas

Todo o trabalho segue três estágios, com pastas **planas e compartilhadas** na raiz:

```
input/                         md/                      output/
(PDFs, .docx e mídias)   →   (texto em Markdown)   →   (.md gerados, e .docx a pedido)
  origem          extração (uma vez)          skills
```

- **`input/`**: documentos e mídias de origem (PDF, `.docx`, áudio e vídeo), sem subpastas.
- **`md/`**: o texto extraído, com nome-base espelhado para documentos (`123.pdf` → `md/123.md`;
  `peca.docx` → `md/peca.md`) e sufixo próprio para transcrições (`123.mp4` →
  `md/123-transcricao.md`).
- **`output/`**: os artefatos gerados pelas skills, com nome-base espelhado (ver
  [Convenção de nomes de saída](#convenção-de-nomes-de-saída)).

**Extração automática.** Ao ser acionada, a skill verifica se o texto existe em `md/` e, se faltar,
extrai sozinha, sem perguntar. As skills em lote extraem todas as origens pendentes de `input/`. As
skills por caso extraem só o PDF do caso (aquele cujo nome contém o CNJ indicado, ou o único PDF de
`input/`). Mídias só são transcritas automaticamente pela `alegacoes-finais` e pela
`relatorio-audiencia`; para as demais skills que usam prova oral, peça a transcrição antes. A extração nunca refaz o que já existe.

O Markdown extraído **não numera páginas**: o índice da página no PDF não é a folha dos autos. As
skills citam as `fls.` que constam do próprio texto e nunca inventam numeração. Páginas lidas por
OCR trazem o marcador `<!-- fonte: Tesseract -->` (podem ter erros de leitura).

## Prova oral: mídias e transcrições

As skills de peça que usam prova oral (`alegacoes-finais`, `apelacao`, `contrarrazoes` e
`valentina`) leem as transcrições `md/*-transcricao.md` junto com os autos. A `denuncia` não as
usa: trabalha só com o inquérito. Uma transcrição **nunca** é tratada como auto: não entra nos
lotes. A exceção é a `relatorio-audiencia`, que relata a própria audiência a partir da
transcrição, sem ler os autos.

**Como organizar as mídias.** Deixe em `input/` **só as mídias do processo em andamento**, com nomes
que indiquem a **ordem de gravação**, por exemplo `audiencia_1_V.mp4`, `audiencia_2_V.mp4` (uma
audiência pode ter várias partes, e o processo, mais de uma audiência). O número CNJ no nome
(`1502524-61.2024.8.26.0599-audiencia-1.mp4`) é opcional, mas deixa a associação inequívoca.

**Como a skill associa a transcrição ao processo:**

- com CNJ no nome da mídia (ou no frontmatter `processo_cnj`), a transcrição pertence àquele processo;
- sem CNJ, ela só é considerada enquanto a mídia de origem **continuar em `input/`**. Havendo um
  único auto em elaboração, todas as transcrições candidatas são associadas a ele, sem perguntar;
  havendo mais de um, a skill pergunta antes;
- transcrições sem CNJ cuja mídia já saiu de `input/` são de trabalhos anteriores: não são usadas,
  e a skill as lista como não utilizadas.

**Ordem e citação.** As transcrições são lidas em ordem natural do nome da mídia (`_2` antes de
`_10`), como uma sequência contínua: um depoimento pode começar no fim de uma parte e continuar na
seguinte. A marcação `[MM:SS]` recomeça em cada arquivo. Nas peças, a prova oral é citada pelo
tempo, nunca por `fls.`: "(mídia, 12:30)" quando há uma só gravação, ou "(mídia audiencia_1_V,
12:30)" quando há várias.

> Elabore as alegações finais considerando os autos e a mídia correspondente.

## Lote, idempotência e versões

O pipeline tem **dois estágios idempotentes**:

- **Extração (input → md):** pula origens que já tenham `md/` correspondente.
- **Skill (md → output):** as skills **em lote** (`esquematizar-processos`, `analisar-flagrante`,
  `alegacoes-finais`) processam todos os autos de `md/` que ainda não têm a **sua própria** saída,
  gerando **um artefato por processo** (nunca consolidam vários processos num só) e excluindo as
  transcrições. Cada skill afere a idempotência contra o nome que ela mesma grava, nunca contra o
  relatório `output/<base>.md` do esquematizar. As skills **por caso** só processam o que você
  indicar; a `resumidor-pecas` indexa em lote os `.pdf` e `.docx` de `input/` que ainda não estão
  no `output/indice.md`.

**Refazer** exige pedido explícito ou apontar o arquivo. Nesse caso a skill move a versão atual
para `output/versoes/<nome>-AAAA-MM-DD-HHMM.<ext>` (via `scripts/arquivar_versao.py`) e grava a
nova; o artefato vigente fica sempre em `output/`. Ajustes pontuais na mesma sessão sobrescrevem
a versão atual, sem gerar novas versões. A pasta `output/versoes/` também guarda os `.docx`
substituídos pela `md-to-docx`.

## Convenção de nomes de saída

Como `output/` é **plano**, o espaço de nomes é único. No fluxo dos autos:

- **apenas o `esquematizar-processos`** grava no nome-base puro, `output/<base>.md`;
- **todas as demais** gravam com **sufixo próprio**, `output/<base>-<sufixo>.md`.

Assim, todos os artefatos de um mesmo processo coexistem:

```
output/<base>.md                       ← esquematizar-processos (relatório canônico)
output/<base>-flagrante.md             ← analisar-flagrante
output/<base>-alegacoes-finais.md      ← alegacoes-finais
output/<base>-denuncia.md              ← denuncia
output/<base>-apelacao.md              ← apelacao
output/<base>-contrarrazoes.md         ← contrarrazoes
output/<base>-anpp-manifestacao.md     ← anpp-manifestacao
output/<base>-manutencao-prisao.md     ← manutencao-prisao
output/<base>-defesa-previa.md         ← defesa-previa
output/<base>-valentina.md             ← valentina
output/<base>-localizar-pessoa.md      ← localizar-pessoa
output/<mídia>-relatorio-audiencia.md  ← relatorio-audiencia (nome da primeira mídia)
output/<nome>.docx                     ← md-to-docx (a pedido, a partir de qualquer .md acima)
```

A `resumidor-pecas` usa o nome da própria peça (`output/<peça>.md`, mais `output/indice.md`). Evite
dar a uma peça avulsa o mesmo nome-base de um processo.

## Gerar o .docx

A [`md-to-docx`](.agents/skills/md-to-docx/) converte por script, sem passar o texto pelo modelo,
um `.md` de `output/` em `.docx` editável, a partir de `assets/template.docx` (Arial 12,
espaçamento 1,5, recuo de 1,25 cm na primeira linha, citações recuadas). Só roda a pedido.

> Gere o docx da apelação do processo 1502524-61.2024.8.26.0599.

Ou, direto pelo terminal:

```bash
uv run python .agents/skills/md-to-docx/scripts/md_para_docx.py output/<nome>.md
```

- **Fecho e assinatura:** quando a peça termina com "Piracicaba, data do protocolo." e "Promotor de
  Justiça" (como as minutas das skills), esses dois parágrafos são trocados pelo fecho do template,
  **com o nome e o cargo do Promotor**. Para usar outra assinatura, edite o fecho em
  `assets/template.docx`.
- `--quebra-hr`: trata `---` como quebra de página. Use na apelação (separa interposição e razões).
- `--sem-assinatura`: não aplica o fecho. Use em relatórios e resumos.
- `--refazer`: reconverte um `.docx` existente, arquivando o anterior em `output/versoes/` (você
  pode tê-lo editado). Sem a flag, o `.docx` existente é preservado.
- A data fica como "data do protocolo"; confira no Word quebras de página, tabelas largas e
  eventuais `{{placeholders}}` remanescentes.

## Privacidade: quando a skill pede autorização

Tudo roda localmente, exceto o próprio agente de IA que você usa. Três situações exigem sua
autorização expressa, caso a caso:

- **OCR que falhou** (`OCR PENDENTE`): o `extrator-pdf` termina as demais páginas, informa quais
  falharam e **pergunta** se pode enviar só essas páginas a uma LLM externa. Sem autorização, o
  Markdown fica incompleto nesses pontos e as skills avisam.
- **Pesquisa externa de pessoa** (`localizar-pessoa`): só depois de analisar os autos a skill propõe
  a pesquisa, mostrando os termos exatos, e espera sua resposta. Nunca envia o CNJ, números de
  inquérito ou B.O., nomes de vítimas, CPF ou endereços.
- **Transcrição**: o áudio é processado localmente pelo faster-whisper e nunca é enviado a serviço
  externo. A internet só é usada para baixar os pesos do modelo na primeira vez.

A pesquisa de jurisprudência (alegações finais, apelação, contrarrazões, defesa prévia, valentina) consulta
primeiro a base local e só vai à web para o que faltar, buscando por tema jurídico (por exemplo,
"insignificância munição contexto outro crime STJ"), não por dados do processo.

## Atualizar as bases de conhecimento

As skills de redação aprendem estilo e jurisprudência de bases que você mantém. As denúncias de
modelo e a base de teses e julgados são **sigilosas e ficam só na sua máquina** (fora do Git); as
demais peças de modelo vão para o Git, anonimizadas.

### Denúncias de modelo (`.agents/skills/denuncia/references/`)

São denúncias **reais** suas, usadas pela `denuncia` apenas como referência de forma e estilo
(nunca como fonte de fatos). A pasta tem uma peça `.md` por denúncia e um `indice.md` com um resumo
de 3 a 4 frases de cada uma (sujeitos, conduta nuclear, contexto e prisão, enquadramento). A skill
lê só o índice, escolhe o modelo mais próximo do caso e abre apenas aquela peça.

**Adicionar ou atualizar denúncias**

1. Junte as novas denúncias em `.docx` numa pasta **fora do repositório** (por exemplo,
   `~/Documents/denuncias-novas`). Não use `input/`, que é do fluxo dos autos e das peças avulsas.
2. Peça ao agente, indicando a pasta:

   > Indexe as denúncias da pasta `~/Documents/denuncias-novas`.

   A skill [`indexador-denuncias`](.agents/skills/indexador-denuncias/) converte cada `.docx` em
   `.md` (mesmo nome, só trocando a extensão), grava em `denuncia/references/`, redige o resumo de
   cada peça nova e atualiza o `indice.md`. Ela pergunta a pasta se você não a indicar e nunca
   altera nem apaga as `.docx` originais.
3. A rodada é **incremental**: só entram peças novas ou alteradas. Para **atualizar** uma peça já
   indexada, coloque a `.docx` revisada com o **mesmo nome** (ela é reconvertida e resumida de novo
   quando for mais recente que o `.md`). Para **refazer tudo**, peça isso expressamente.
4. Confira por amostragem duas ou três entradas do `indice.md` contra as peças (capitulação,
   quantidades), como a própria skill faz ao final.

**Remover um modelo:** apague o `.md` da peça em `denuncia/references/` e, no `indice.md`, o bloco
dela (o cabeçalho `### <nome>.md` e o parágrafo logo abaixo). Não apague o `indice.md`. A
indexação, quando rodar de novo, também descarta entradas sem peça correspondente; o comando abaixo
faz só essa limpeza, com uma pasta de entradas vazia:

```bash
mkdir vazio   # pasta temporária vazia, na raiz do projeto
uv run python .agents/skills/indexador-denuncias/scripts/montar_indice.py .agents/skills/denuncia/references vazio
rmdir vazio
```

**Cuidados:** o nome `indice` é reservado (uma `.docx` chamada "indice" precisa ser renomeada);
só `.docx` é aceito (`.doc`, `.odt`, `.rtf` e `.pdf` são ignorados; converta antes); peça
digitalizada como imagem, sem texto, é sinalizada e não é resumida. Prefira variedade de tipos
penais a quantidade.

### Outras peças de modelo (versionadas, manutenção manual)

Estas pastas vão para o Git e não têm skill de indexação; edite-as à mão, sempre com dados
**anonimizados ou fictícios** (FULANO DE TAL, Beltrano de Tal etc.):

| Pasta | Conteúdo | Como acrescentar um modelo |
|---|---|---|
| `.agents/skills/alegacoes-finais/references/` | Alegações finais de modelo + `indice.md` | Grave o `.md` da peça e acrescente ao `indice.md` uma seção `## <arquivo>.md` com crime, réus, objeto, prova oral, fundamentação, antecedentes, pedido e traços de estilo, no padrão das entradas existentes. |
| `.agents/skills/apelacao/references/` | Dois exemplos de apelação | A skill lê os arquivos citados por nome no `SKILL.md` (seção "Uso das referências"); para um novo exemplo, grave o `.md` e acrescente o nome nessa seção. |
| `.agents/skills/contrarrazoes/references/` | Dois exemplos de contrarrazões | Idem: grave o `.md` e cite-o na seção "Uso das referências" do `SKILL.md`. |
| `.agents/skills/defesa-previa/references/` | Um exemplo de manifestação sobre defesa prévia | Idem. |
| `.agents/skills/anpp-manifestacao/references/` | `exemplos-preambulo.md` e `cabimento-anpp.md` | Acrescente um novo `## Exemplo N: ...` ao `exemplos-preambulo.md`. |

### Teses e jurisprudência (`.agents/references/teses.md` e `julgados.md`)

Base **compartilhada** pelas skills `alegacoes-finais`, `apelacao`, `contrarrazoes`, `defesa-previa` e `valentina`,
em **uma cópia só** (não duplique dentro das skills). É **sigilosa e fica fora do Git**
(`.agents/references/` está no `.gitignore`): num clone novo a pasta vem vazia e você precisa
gerar os dois arquivos. Sem eles, as skills avisam e seguem só com a pesquisa externa.

**A fonte é o Google Keep.** Os arquivos são uma cópia, gerada por você, das suas notas do Keep
(uma nota por tema). Para criar ou **atualizar** a base:

1. No Keep, selecione todas as notas da base (as de teses ou as de julgados) e use **Copiar para
   o Documentos Google**: as notas selecionadas viram **um documento único**.
2. No Google Docs, baixe o documento em Markdown (**Arquivo → Fazer download → Markdown (.md)**).
3. Salve como `.agents/references/teses.md` ou `.agents/references/julgados.md` (UTF-8),
   **substituindo** o arquivo anterior.
4. Confira a estrutura (padrão e comandos abaixo). A conversão herda formatação do Keep e do Docs
   (títulos em negrito, linhas só com link etc.) e pode exigir ajuste manual.

Como cada exportação substitui o arquivo inteiro, **edições feitas direto no `.md` se perdem na
próxima atualização**: faça as mudanças duradouras no Keep.

**Como as skills leem:** os arquivos são grandes (cerca de 630 KB), então nunca são lidos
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
3. Crie a nota no Keep (o título da nota vira o título `# **Tema**`) e refaça a exportação. Para
   uso imediato, você pode acrescentar a seção também no `.md`, sabendo que a próxima exportação a
   substitui. Linhas `##`
   dentro de `julgados.md` são tratadas como trecho jornalístico (pista, não citação); linhas
   `Obs.:` ou itens só com link também **não** valem como citação.
4. **Não complete de memória** relator, número ou data. Se o dado faltar, deixe a entrada incompleta
   e assinale `Obs.: dados incompletos, conferir`: a skill vai sinalizá-la ao usuário.
5. **Vigência é responsabilidade sua, não das skills.** As skills usam seus teses e julgados, se
   cabíveis à posição defendida na peça, **sem** conferir a vigência na web, mesmo que o item seja
   antigo, sem data ou divirja de outro da base. Só precedentes que vierem **de fora** da base são
   verificados em fonte oficial. Para **tirar um item de uso**, remova-o ou marque-o com
   `Obs.: superado por ...` (itens com `Obs.` são tratados como pista, não como citação).
6. Confira que a estrutura continua legível pelas skills:

   ```bash
   grep -c '^# ' .agents/references/teses.md .agents/references/julgados.md
   awk -v t="TERMO" '/^# /{p = index(tolower($0), tolower(t)) > 0} p' .agents/references/teses.md | head
   ```

7. Não faça commit da base (ela é ignorada pelo Git) nem a copie para dentro das pastas das
   skills. O backup é o próprio Keep.

Se preferir, peça ao agente: "localize este julgado", informando o número do processo; ele deve
buscá-lo em fonte oficial e devolver só o que confirmar, no padrão acima, para você colar no Keep.

## Uso com Claude Code, Gemini e Codex

A fonte de verdade é neutra quanto ao provedor:

- `AGENTS.md`: instruções comuns a todos os agentes;
- `.agents/skills/`: as skills, no padrão Agent Skills.

Os demais arquivos são apenas pontes finas. **Edite somente `AGENTS.md` e `.agents/skills/`**; não
mantenha cópias paralelas.

**Claude Code (CLI, desktop ou extensão do VS Code).** Lê o `CLAUDE.md` (que contém só
`@AGENTS.md`) e as skills em `.claude/skills`, um vínculo local (symlink no Mac/Linux, junction no
Windows) para `../.agents/skills`, criado por `uv run python scripts/setup.py` e **não versionado**.
Acione a skill descrevendo a tarefa ou pelo nome, com barra: `/esquematizar-processos`,
`/denuncia` etc. Se as skills não aparecerem, rode o `setup.py` de novo.

**Gemini CLI / Antigravity.** Lê o `GEMINI.md` (que contém só `@AGENTS.md`) e descobre
`.agents/skills/` diretamente, sem vínculo.

**Codex (extensão ou CLI).** Lê `AGENTS.md` na raiz e descobre `.agents/skills/` sozinho (abra a
pasta do projeto como raiz do workspace). Invoque uma skill pelo nome (`$esquematizar-processos`, ou
`/skills` para listar) ou descrevendo a tarefa. Pontos de atenção:

- O `AGENTS.md` fica abaixo do limite padrão de leitura do Codex (32 KiB); se crescer além disso,
  ele é truncado. Mantenha-o enxuto e leve o detalhe para as skills.
- No sandbox padrão (`workspace-write`), o Codex grava em `input/`, `md/` e `output/` sem problema,
  mas **sem rede**: a primeira transcrição (download dos pesos do Whisper) e a pesquisa externa
  exigem liberar a rede ou rodar uma vez fora do sandbox.
- Confirme que `uv`, `ffmpeg` e `tesseract` estão no `PATH` do ambiente em que o Codex executa
  (`uv run python scripts/setup.py` confere).

## Transcrição: modelo e desempenho

A [`transcrever-midia`](.agents/skills/transcrever-midia/) usa por padrão o modelo **`medium`** do
Whisper, na CPU, com quantização `int8`: o mesmo comando funciona em Mac (inclusive Apple Silicon)
e em Windows, sem GPU. Ele erra menos que o `small` em nomes próprios, números e termos jurídicos e
usa uns 2 GB de RAM (16 GB bastam).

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
  cuDNN). No Mac não há aceleração por GPU neste fluxo; `--vad-filter` ignora silêncios e ganha tempo.
- **Formato:** cada trecho começa por `[MM:SS]` (`[H:MM:SS]` a partir de 1 hora), o início do trecho
  na mídia, usado para **citar e conferir** a prova oral; não é folha (`fls.`).
- **Confira na mídia** nomes de pessoas e lugares, números e termos técnicos antes de usá-los numa
  peça: modelos diferentes divergem em cerca de 12% das palavras, e os erros se concentram nesses
  itens.

## Estrutura do repositório

```
.
├── input/                 # origens (PDF/.docx/áudio/vídeo): sigiloso, fora do Git (só o .gitkeep)
├── md/                    # texto extraído: sigiloso, fora do Git (só o .gitkeep)
├── output/                # artefatos gerados: sigiloso, fora do Git (só o .gitkeep)
│   └── versoes/           # versões anteriores arquivadas ao refazer um artefato
├── .agents/
│   ├── skills/            # fonte única das skills
│   │   ├── extrator-pdf/            # extração página a página + Tesseract OCR
│   │   ├── transcrever-midia/       # transcrição local com FFmpeg + faster-whisper
│   │   ├── esquematizar-processos/  analisar-flagrante/  alegacoes-finais/
│   │   ├── denuncia/  apelacao/  contrarrazoes/  anpp-manifestacao/
│   │   ├── manutencao-prisao/  defesa-previa/  valentina/  localizar-pessoa/
│   │   ├── relatorio-audiencia/     # relatório executivo a partir da transcrição
│   │   ├── resumidor-pecas/         # inclui o script de extração de .docx
│   │   ├── md-to-docx/              # inclui assets/template.docx
│   │   └── indexador-denuncias/
│   └── references/        # teses.md e julgados.md (base compartilhada, sigilosa, fora do Git)
├── .claude/
│   └── skills -> ../.agents/skills   # vínculo local (setup.py), fora do Git
├── scripts/
│   ├── setup.py           # configuração local (vínculo + checagem de ffmpeg/tesseract)
│   └── arquivar_versao.py # move a versão anterior de um artefato para output/versoes/
├── tests/                 # testes automatizados (unittest)
├── AGENTS.md              # instruções comuns do repositório
├── CLAUDE.md              # ponte (@AGENTS.md)
├── GEMINI.md              # ponte (@AGENTS.md)
├── pyproject.toml         # dependências (uv); uv.lock fixa as versões
├── .python-version        # versão do Python usada pelo uv
├── .gitattributes         # finais de linha (LF) e arquivos binários
└── README.md
```

Cada skill vive em `.agents/skills/<nome>/`, com seu `SKILL.md` e, conforme a necessidade:

- **`scripts/`**: código da skill, executado com `uv run python`;
- **`assets/`**: modelos com placeholders, a estrutura que a skill preenche (versionado);
- **`references/`**: material de consulta lido sob demanda (exemplos usados só como referência de
  forma e estilo, nunca como fonte de fatos). Versionado, com os exemplos **anonimizados**; a
  exceção é `denuncia/references/` (denúncias reais), sigilosa e fora do Git.

## Ambiente Python, testes e manutenção

O projeto usa [`uv`](https://docs.astral.sh/uv/). As dependências estão no `pyproject.toml`:
`pymupdf` (extrator-pdf), `python-docx` (extração de `.docx` e md-to-docx) e `faster-whisper`
(transcrever-midia). FFmpeg e Tesseract são executáveis do sistema e precisam estar no `PATH`.

- Executar scripts: `uv run python <caminho-do-script> ...` (o `uv run` cria e sincroniza o `.venv/`
  automaticamente). Nunca use o Python global nem crie `.venv` manualmente.
- Adicionar dependência: `uv add <pacote>`.
- Rodar os testes: `uv run python -m unittest discover -s tests`.
- Conferir dependências de cada etapa: `uv run python .agents/skills/extrator-pdf/scripts/extrair_pdf.py --check-deps`
  e `uv run python .agents/skills/transcrever-midia/scripts/transcrever_midia.py --check-deps`.

**Criar uma skill nova:** pasta em `.agents/skills/<nome>/` com `SKILL.md`; ela consome
`md/<base>.md` e grava em `output/`. No fluxo dos autos, use sufixo próprio
(`output/<base>-<nome>.md`), pois o nome-base puro é reservado ao esquematizar. Registre-a no
`AGENTS.md` e neste README.

## Sigilo e versionamento

São **dados sigilosos** e ficam fora do GitHub (ignorados pelo `.gitignore`, exceto os `.gitkeep`
que preservam a estrutura de pastas):

- `input/`, `md/` e `output/` (inclusive `output/versoes/`): autos de entrada, texto extraído e
  peças e relatórios gerados;
- `.agents/skills/denuncia/references/`: as denúncias reais usadas como referência de estilo;
- `.agents/references/`: a base de teses e julgados (`teses.md`, `julgados.md`), gerada a partir
  das suas notas do Google Keep.

Essas entradas do `.gitignore` permitem **compartilhar as skills** via GitHub sem expor dados de
processos: não as remova. Como esses dados não vão pelo Git, leve-os entre máquinas por disco
criptografado ou pasta privada e **mantenha backup** das denúncias de modelo (`denuncia/references/`; a base de
teses e julgados se refaz a partir do Keep). Levar o `md/` evita refazer
OCR e transcrição.

Os modelos versionados (`assets/`) contêm dados institucionais da unidade: o fecho do
`md-to-docx/assets/template.docx` (nome e cargo do Promotor) e os contatos do modelo de ANPP.
Revise-os antes de compartilhar o repositório com outra unidade.
