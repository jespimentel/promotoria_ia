---
name: md-to-docx
description: Converte artefatos Markdown de output/ (alegações finais, denúncia, apelação, contrarrazões, manifestações, relatórios) em .docx editável, usando o template do projeto (Arial 12, espaçamento 1,5, primeira linha de 1,25 cm, 12 pt entre parágrafos, citações recuadas) e o fecho com data e assinatura do Promotor. Conversão feita por script, sem passar o texto pelo contexto do modelo. Use quando o usuário pedir o arquivo Word/.docx de uma peça ou relatório já gerado.
---

# md-to-docx

Transforma `output/<nome>.md` em `output/<nome>.docx` **por script** (o texto não passa pelo
contexto do modelo). É uma etapa de **apresentação**, depois das skills que geram o `.md`: não
altera o conteúdo jurídico.

## Quando usar

Só a pedido ("gere o docx", "quero em Word", "converta a apelação"). Não roda automaticamente ao
fim das outras skills. Consome `output/*.md`, nunca `md/`.

## Como rodar

A partir da **raiz** do repositório:

```bash
uv run python .agents/skills/md-to-docx/scripts/md_para_docx.py output/<nome>.md
```

- Sem arquivo indicado: converte todo `output/*.md` (nível de cima, nunca `output/versoes/`) que
  ainda **não tenha** `.docx`.
- `--refazer`: reconverte um `.docx` já existente. O anterior é **arquivado** em
  `output/versoes/` (via `scripts/arquivar_versao.py`), porque o usuário pode já tê-lo editado.
  **Nunca** use `--refazer` sem o usuário pedir: sem a flag, o `.docx` existente é preservado.
- `--quebra-hr`: trata `---` como quebra de página. Use na **apelação** (separa a interposição das
  razões). Nos relatórios, em que `---` só divide seções, não use.
- `--sem-assinatura`: não aplica o fecho do template. Use em relatórios e resumos (não peças).

Ao final, informe quantos arquivos foram convertidos, quantos ignorados (já tinham `.docx`) e os
nomes gerados.

## O que o script faz

- Parte de `assets/template.docx`: o estilo **Normal** do template já define Arial 12, 1,5 entre
  linhas, 12 pt depois do parágrafo e recuo de 1,25 cm na primeira linha; o estilo **Quote**,
  o recuo e o corpo menor das citações. O script só escolhe o estilo de cada bloco.
- **Parágrafos:** justificados, com recuo de primeira linha. Sem recuo: endereçamento
  (`EXCELENTÍSSIMO...`, `Autos nº`), linhas terminadas em `:` e blocos de linhas
  curtas (mantidas com quebra de linha, como em `Egrégio Tribunal / Colenda Câmara`).
- **Cabeçalho:** havendo o vocativo `MM. Juiz:` no início da peça, tudo o que vem antes dele
  (`Proc. nº`, `Assunto:`, `Classe:`, `Vara Judicial:`) sai sem recuo; o recuo começa no próprio vocativo.
- **Títulos** (`#`) e linhas só em MAIÚSCULAS curtas (`RAZÕES DE APELAÇÃO`): negrito, sem recuo,
  centralizados (`#` nível 1 e maiúsculas) ou à esquerda.
- **Citações** (`> ...`): estilo Quote do template.
- **Listas** (`- item`): marcador `•` com recuo deslocado. Itens numerados (`1. texto`) são mantidos
  como parágrafos comuns, pois nas peças a numeração é do próprio texto.
- **Negrito, itálico e links:** preservados (link vira `texto (url)`). Código inline vira texto
  comum. Comentários HTML e frontmatter YAML são descartados.
- **Tabelas:** viram tabela do Word com bordas, fonte 10 pt e espaçamento simples.
- **Fecho:** se o `.md` terminar com `Cidade, data do protocolo.` e `Promotor de Justiça`, esses
  dois parágrafos são trocados pelo fecho do template (data à direita, nome e cargo centralizados).
  Se o `.md` não tiver esse fecho, nada é acrescentado.

## Limites e conferência

- O resultado é um ponto de partida **editável**: confira no Word a quebra de páginas, as tabelas
  largas e os trechos que o script tratou como título ou endereçamento.
- Citações recuadas só são reconhecidas quando o `.md` as marca com `>`. Se a peça gerada trouxer
  citação sem esse marcador, ela sai como parágrafo comum; ajuste no Word ou marque no `.md` e
  reconverta.
- Os placeholders `{{...}}` que sobrarem no `.md` seguem para o `.docx`: revise antes de usar.
- A data é a do template (`data do protocolo`): preencha no Word.
