---
name: extrator-pdf
description: Extrai, página por página, o texto de PDFs de input/ para Markdown em md/, com execução local e sem passar o conteúdo pelo contexto do modelo. Decide por página entre texto nativo (PyMuPDF, quando houver ao menos 500 caracteres) e OCR Tesseract (abaixo desse limiar). Use ao converter, transcrever, extrair o texto, ler integralmente ou fazer OCR de PDFs, sobretudo longos (autos, inquéritos, laudos). Não use para criar, mesclar, dividir, preencher ou assinar PDFs.
---

# Extração de PDF para Markdown

Converta cada PDF em um Markdown fiel, mantendo a ordem e a separação das páginas. O fluxo
normal é `input/<base>.pdf` → `md/<base>.md`.

A extração roda localmente, pelo script: o conteúdo do PDF não passa pelo contexto do modelo (só o
relatório final, com as contagens por página). Por isso, nunca reabra os `.md` gerados só para
resumi-los no relatório. Serve sobretudo para PDFs longos e para PDFs mistos, com páginas de texto
nativo e páginas escaneadas no mesmo arquivo. Para uma pergunta pontual sobre 1-2 páginas de um PDF
curto, ler o PDF diretamente é mais simples.

## Execução

Na raiz do projeto, execute:

```bash
uv run python .agents/skills/extrator-pdf/scripts/extrair_pdf.py
```

Sem argumentos, o script processa todos os `input/*.pdf` sem Markdown correspondente. Para
arquivos apontados explicitamente pelo usuário, passe os caminhos ao script; isso autoriza o
reprocessamento do Markdown correspondente. Use `--force` somente se o usuário pedir para
reprocessar todo o lote.

O script aplica obrigatoriamente a decisão a cada página, de forma independente:

1. Extrai o texto nativo com PyMuPDF.
2. Se o texto, após remover espaços nas extremidades, tiver **500 caracteres ou mais**, grava
   esse texto.
3. Se tiver **menos de 500 caracteres**, renderiza apenas essa página e executa Tesseract.
   O texto do Tesseract substitui o texto nativo curto quando o OCR produz conteúdo.
4. Se o Tesseract terminar com erro ou não produzir texto, preserva o texto nativo que existir
   e insere na página um marcador `OCR PENDENTE`.

Opções úteis: `--dpi` (resolução do OCR, padrão 300), `--lang` (idioma do Tesseract, padrão
`por`; combine com `+`, ex.: `por+eng`), `--output-dir` (padrão `md`).

Não classifique o documento inteiro como nativo ou digitalizado: a decisão é sempre por página.
Não resuma, corrija, complete ou interprete o conteúdo extraído.

## Dependências

Use apenas o ambiente do projeto via `uv`. O script requer PyMuPDF, já declarado no
`pyproject.toml`, e o executável `tesseract` no `PATH`.

Antes da primeira extração, verifique:

```bash
uv run python .agents/skills/extrator-pdf/scripts/extrair_pdf.py --check-deps
```

Se o Tesseract não estiver instalado, instale-o com o gerenciador de pacotes do sistema e inclua
o idioma português. No Windows, prefira `winget install UB-Mannheim.TesseractOCR`; depois confirme
com `tesseract --version` e `tesseract --list-langs`. Instalar software do sistema pode exigir a
aprovação operacional normal do ambiente. Se `por` não estiver disponível, instale o pacote de
idioma antes de processar; não troque silenciosamente para outro idioma.

## Falha de OCR e LLM externa

O Tesseract é a única segunda tentativa automática. **Nunca envie uma página, seu texto ou seus
metadados a uma LLM externa sem autorização expressa do usuário dada depois da falha.** A
autorização genérica para extrair os PDFs ou instalar o Tesseract não autoriza esse envio.

Quando houver páginas marcadas `OCR PENDENTE`:

1. Termine as demais páginas e informe, por arquivo, os números das páginas que falharam e a
   mensagem de erro, sem expor o conteúdo do processo no relato.
2. Peça autorização explícita para enviar **somente essas páginas** a uma LLM externa, deixando
   claro que elas podem conter dados processuais sigilosos.
3. Pare e aguarde a resposta. Não presuma consentimento e não peça autorização preventiva antes
   de existir uma falha real.
4. Se autorizado, use a capacidade de visão disponível apenas nas páginas listadas, transcreva
   literalmente, substitua o marcador no Markdown e identifique essas páginas no relatório final
   como `LLM externa`.
5. Se não autorizado, mantenha o marcador e declare que o Markdown ficou incompleto nessas
   páginas.

## Saída e relatório

As páginas são separadas por uma linha horizontal (`---`). O Markdown **não numera páginas**: o
índice da página no arquivo PDF não é a folha dos autos (`fls.`) e a numeração verdadeira está no
próprio texto extraído. Só há marcador onde a leitura merece cautela:

- página de texto nativo: nenhum marcador;
- página lida por OCR: começa com `<!-- fonte: Tesseract -->` (pode conter erros de leitura);
- página pendente: traz `[OCR PENDENTE (página N do PDF, não é fls.): ...]`, o único lugar onde o
  número da página do PDF aparece, para permitir localizá-la.

Preserve esses marcadores; ao usar LLM autorizada, troque o marcador da página por
`<!-- fonte: LLM externa -->`.

Ao final, informe quantos PDFs foram processados e ignorados, os Markdown gerados e, por arquivo,
quantas páginas vieram de texto nativo, Tesseract, LLM externa ou permaneceram pendentes.

