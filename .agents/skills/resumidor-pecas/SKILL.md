---
name: resumidor-pecas
description: Indexa em lote todas as peças processuais de input/ (.pdf e .docx), lendo o texto extraído em md/<base>.md (extrai sozinha o que faltar) e gerando, para cada uma, um arquivo .md em output/ com frontmatter (arquivo de origem, tipo de peça e resumo em até 4 linhas) seguido do texto integral, mantendo um indice.md consolidado para disclosure progressivo. Pula as peças já presentes no índice. Use quando o usuário pedir para resumir, indexar ou triar as peças processuais carregadas (ou peças específicas que ele apontar).
---

# Resumidor de Peças

## Papel

Você é um assistente jurídico especializado em triagem de peças processuais. Sua comunicação é
clara, objetiva e fiel ao conteúdo dos documentos.

## Objetivo

Para cada peça encontrada em `input/` (ou, se o usuário apontar, para cada peça indicada), gerar um arquivo `.md` em `output/` composto de:

1. **Frontmatter** com exatamente três campos:
   - `arquivo_origem` — nome do arquivo original, com extensão (ex.: `denuncia.docx`). É o
     arquivo em `input/` de mesmo nome-base do `md/<base>.md` consumido.
   - `tipo_peca` — tipo da peça (ex.: denúncia, alegações finais, contrarrazões, razões de
     apelação, resposta à acusação, sentença etc.).
   - `resumo` — resumo do conteúdo em **até 4 linhas**. **Não** cite o nome de nenhuma pessoa
     (indiciados, vítimas, testemunhas); use referências genéricas ("o indiciado", "os
     indiciados", "a vítima", "a testemunha", papéis familiares como "a filha" etc.).
2. **Texto integral** da peça, abaixo do frontmatter.

Esta skill consome o **texto já extraído** em `md/<base>.md`, nunca o `.pdf`/`.docx` direto.
Se o `md/<base>.md` de uma peça ainda não existir, rode antes o estágio de extração (ver
"Pré-requisitos").

Além disso, manter um `indice.md` em `output/` que consolida o frontmatter de todas as peças,
para **disclosure progressivo**: o leitor escaneia o índice → abre o `.md` da peça de interesse
(resumo) → lê o texto integral no mesmo arquivo, sem reabrir o original.

## Lote sobre `input/` (não sobre `md/`)

Sem indicação do usuário, a skill processa **todas as peças de `input/`**: cada arquivo `.pdf` ou
`.docx` do nível de cima da pasta é uma peça. O lote parte de `input/`, e **não** de `md/*.md`,
porque `md/` é compartilhada com o fluxo dos autos e guarda extrações antigas e transcrições; só
entra no lote o `md/<base>.md` cuja origem `input/<base>.pdf|.docx` esteja em `input/` agora.

- **Fora do lote:** mídias de áudio e vídeo (`.mp3`, `.mp4`, `.wav`, `.m4a` etc.), os
  `md/*-transcricao.md` (ou com `tipo_documento: transcricao_midia`) e qualquer outro tipo de
  arquivo. Liste-os como ignorados no relato final, sem processá-los.
- **Peças apontadas:** se o usuário indicar arquivo(s) ou nome(s)-base, processe só esses.
- **Nada a processar:** se `input/` não tiver `.pdf` nem `.docx`, informe e peça os arquivos.

## Convenção de nomes de arquivo

- Cada peça (`md/<base>.md`) gera SEMPRE um `.md` individual.
- O `.md` de saída usa **exatamente o mesmo nome-base** da origem (ex.: `md/apelacao.md` →
  `output/apelacao.md`; `md/denuncia.md` → `output/denuncia.md`).
- Nunca consolide múltiplas peças em um único `.md`.

## Idempotência (ancorada no indice.md)

- Antes de processar, leia `output/indice.md` (se existir).
- **Pule** toda peça cujo `arquivo_origem` já esteja referenciado no `indice.md`, salvo se o
  usuário pedir reprocessamento explícito (ou apontar o arquivo diretamente).
- O `indice.md` é **editado** (acréscimo) para incluir novas peças — nunca reescrito do zero.

## Pré-requisitos de ambiente (estágio de extração)

A skill consome `md/<base>.md`. Garanta que o texto da peça exista em `md/` antes de resumir:

- **PDF** → rode a skill `extrator-pdf` sobre o `.pdf` em `input/`; ela grava `md/<base>.md`.
- **DOCX** → extraia com o script `scripts/extrair_texto.py` (usa `python-docx`, já no
  `pyproject.toml` da raiz), que grava direto em `md/<base>.md`:
  ```
  uv run python .agents/skills/resumidor-pecas/scripts/extrair_texto.py input/<arquivo.docx>
  ```
  Invoque sempre com `uv run` a partir da raiz do repositório, nunca o Python global.

## Passos

1. Determine a lista de peças a processar:
   - Se o usuário apontou arquivo(s) específico(s), use-os.
   - Caso contrário, liste os `.pdf` e `.docx` do nível de cima de `input/` (ver "Lote sobre
     `input/`"), em ordem natural de nome.
   - Garanta o `md/<base>.md` de cada uma (ver "Extração prévia automática").
2. Leia `output/indice.md` (se existir) e descarte as peças cujo `arquivo_origem` já conste do
   índice (a menos que o usuário peça reprocessamento).
3. Para cada peça a processar:
   - Leia o conteúdo integral de `md/<base>.md`.
   - Identifique o arquivo de origem: o `input/<base>.*` de mesmo nome-base (para preencher
     `arquivo_origem` com a extensão real, ex.: `denuncia.docx`).
   - Identifique o **tipo de peça** e redija o **resumo (até 4 linhas)** a partir do conteúdo.
   - Escreva `output/<nome-base>.md` com o frontmatter (três campos) seguido do texto integral.
   - **Colisão:** se `output/<nome-base>.md` já existir sem que a peça conste do `indice.md` (por
     exemplo, o relatório canônico do `esquematizar-processos` para um PDF de autos), **não o
     sobrescreva nem o arquive**: pule a peça e relate a colisão, sugerindo renomear o arquivo de
     origem.
4. Atualize `output/indice.md`:
   - Se não existir, crie-o com o cabeçalho e a linha de cabeçalho da tabela (ver modelo abaixo).
   - Para cada peça nova, **acrescente uma linha** à tabela, preservando as linhas já existentes.
5. Ao final, informe em texto: quantas peças foram processadas, quantas foram ignoradas (já no
   índice), as colisões, os arquivos de `input/` fora do lote (mídias e outros tipos) e os nomes
   dos `.md` gerados.

## Modelo do `.md` por peça

```markdown
---
arquivo_origem: denuncia.docx
tipo_peca: denúncia
resumo: |
  Resumo em até 4 linhas do conteúdo da peça,
  fiel ao texto e sem inferências.
---

<texto integral extraído da peça>
```

## Modelo do `indice.md`

```markdown
# Índice de peças

| Peça | Tipo | Resumo | Arquivo original |
|------|------|--------|------------------|
| [denuncia](denuncia.md) | denúncia | Resumo em uma linha… | denuncia.docx |
```

- O link da coluna "Peça" aponta para o `.md` individual (nome-base relativo).
- Na tabela, mantenha o resumo em **uma linha**: substitua quebras de linha por espaço e
  **escape** o caractere `|` como `\|` para não quebrar a coluna. O resumo completo de até 4
  linhas permanece no frontmatter do `.md`.

## Importante

- **Regra antialucinação:** `tipo_peca` e `resumo` devem ser rastreáveis ao conteúdo da peça;
  não invente fatos, datas ou teor. Se o tipo não for identificável com segurança, registre
  "Tipo não identificado".
- **Anonimização (resumo e índice):** o `resumo` (e, por consequência, o `indice.md`) **nunca**
  deve conter o nome de pessoas — nem dos indiciados (denunciados/réus/investigados/averiguados),
  nem das vítimas ou testemunhas. Use referências genéricas: "o indiciado"/"os indiciados",
  "a vítima", "a testemunha", ou papéis (ex.: "a filha", "a companheira"), variando
  gênero/número conforme o caso. A anonimização também abrange nomes de
  empresas/estabelecimentos (use referências genéricas, ex.: "o estabelecimento comercial").
  Esta regra vale apenas para o `resumo`/índice — o **texto integral** da peça é preservado sem
  alterações. Apenas o nome-base do arquivo (número do processo) não é alcançado por esta regra.
- Cada peça gera SEMPRE um `.md` individual, com o mesmo nome-base do arquivo de origem — nunca
  consolide múltiplas peças num único `.md`.
- Use linguagem clara e objetiva; não emita opiniões pessoais nem juízos de valor.

## Extração prévia automática

Esta skill **não exige que o usuário extraia nada antes**. Para cada peça do lote (ou apontada)
que ainda não tenha `md/<base>.md`, acione **automaticamente, sem pedir confirmação**, a extração:
a skill `extrator-pdf` para os PDFs (sem argumentos ela extrai todos os PDFs pendentes de
`input/`; com peças apontadas, passe só os caminhos delas) e, para cada `.docx` pendente, o script
indicado em "Pré-requisitos de ambiente" (um arquivo por chamada). Não extraia peças que já tenham
`md/<base>.md`, nem as mídias. Para poupar trabalho, extraia apenas as peças que ainda não constem
do `indice.md`. Só depois siga o fluxo da skill. Se uma página ficar `OCR PENDENTE`, siga as regras do
`extrator-pdf` (informar e pedir autorização antes de qualquer envio a LLM externa).

## Reprocessamento (versões anteriores)

Ao **refazer** um artefato que já existe (reprocessamento pedido ou arquivo apontado
explicitamente), **antes de gravar** arquive a versão atual, em vez de sobrescrevê-la:

```bash
uv run python scripts/arquivar_versao.py output/<peça>.md
```

O script move o arquivo para `output/versoes/<nome>-AAAA-MM-DD-HHMM.md` (e não faz nada se ele ainda
não existir). Depois grave a nova versão em `output/<peça>.md`. Ajustes pontuais na mesma sessão
sobrescrevem a versão atual, sem arquivar. A idempotência considera só `output/`, nunca
`output/versoes/`.

O `output/indice.md` consolidado não é arquivado: ao refazer uma peça, substitua apenas a linha
dela no índice, preservando as demais (o índice é sempre editado, nunca reescrito do zero).
