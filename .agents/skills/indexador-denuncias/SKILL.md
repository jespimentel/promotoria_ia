---
name: indexador-denuncias
description: Indexa uma pasta de denúncias em .docx indicada pelo usuário, convertendo cada peça para .md em .agents/skills/denuncia/references/ e atualizando references/indice.md com um resumo padronizado de cada uma, para disclosure progressivo da skill denuncia. Skill de manutenção, fora do fluxo dos autos; só roda a pedido expresso e com a pasta de origem indicada.
---

# Indexador de denúncias

Skill de **manutenção**: alimenta a base de estilo da skill `denuncia`. Converte uma pasta de peças
de denúncia (`.docx`) em `.md` dentro de `.agents/skills/denuncia/references/` e mantém
`.agents/skills/denuncia/references/indice.md` com um resumo curto de cada peça. Quem consultar o acervo (a skill `denuncia`)
lê só o `indice.md`, escolhe as peças pertinentes e abre apenas os `.md` correspondentes.

```
.agents/skills/denuncia/references/
├── indice.md          ← resumos curtos de todas as peças (lido primeiro)
├── <nome da peça 1>.md
└── <nome da peça 2>.md
```

Esta skill **não** faz parte do pipeline `input/ → md/ → output/`: não lê `input/`, não grava em
`md/` nem em `output/`. As denúncias são casos reais e sigilosos, e a pasta `references/` da skill `denuncia` fica fora do Git.

## Regras gerais

- **Pasta de origem sempre indicada pelo usuário**, fora do repositório (ex.:
  `~/Documents/denuncias-novas`). Se ele não a indicou, **pergunte qual é e aguarde**; não procure
  `.docx` em outros lugares e nunca use `input/` como origem (as `.docx` dali pertencem ao fluxo do
  `resumidor-pecas`).
- Nunca alterar, mover ou apagar os `.docx` originais.
- Cada `.md` tem exatamente o mesmo nome do `.docx` (só troca a extensão), inclusive espaços duplos
  e acentos. Não "limpar" nomes.
- O `indice.md` usa cabeçalhos `### <nome exato do arquivo>.md`, idênticos aos nomes em
  `.agents/skills/denuncia/references/`. O nome `indice.md` é reservado: um `.docx` chamado "indice" deve ser renomeado.
- Tudo roda localmente com `uv run python`, a partir da raiz do projeto. O conteúdo das peças não
  sai da máquina: a leitura e o resumo são feitos por você, e os scripts usam só a biblioteca padrão.
- Arquivos temporários (resumos em preparação) ficam fora do repositório e da pasta do usuário, em
  um diretório temporário criado com
  `uv run python -c "import tempfile; print(tempfile.mkdtemp(prefix='indexador-'))"`.

## Passo 1. Confirmar a origem e o destino

1. Confirme que a pasta de origem existe, liste-a e informe: quantidade de `.docx` e se
   `.agents/skills/denuncia/references/indice.md` já existe.
2. Se o `indice.md` já existir, opere em **modo incremental** (só peças novas ou alteradas), salvo
   pedido expresso de refazer tudo (nesse caso use `--force` na conversão e apague as entradas
   antigas do índice somente se o usuário autorizar).

## Passo 2. Converter

```bash
uv run python .agents/skills/indexador-denuncias/scripts/docx2md.py "<pasta de origem>" .agents/skills/denuncia/references
```

Leia o relatório:

- **CONVERTIDO (resumir)**: peças novas ou alteradas; são as que irão para o Passo 3.
- **ERRO**: arquivo corrompido ou não é `.docx` de verdade. Registre e informe no final.
- **ATENCAO texto muito curto**: provável peça digitalizada como imagem ou vazia. Abra o `.md` e
  confira; se não houver texto útil, não resuma e informe o usuário.
- **IGNORADO**: `.doc`/`.odt`/`.rtf`/`.pdf`. Se houver `soffice`/`libreoffice` na máquina, ofereça
  converter para `.docx` antes (`soffice --headless --convert-to docx --outdir <tmp> <arquivo>`);
  senão, apenas liste no relatório final.

## Passo 3. Redigir os resumos

Para cada arquivo marcado **CONVERTIDO (resumir)**, em ordem alfabética, leia a peça e redija **um
parágrafo de 3 a 4 frases**, com esta sequência fixa:

1. **Sujeitos**: "Réu único." / "Ré única." / "Dois indiciados em concurso." / "Casal de
   indiciados...". Acrescente a qualificação relevante ao fato, se houver (ex.: "empregada
   diarista", "mãe da vítima", "comerciante de veículos", indiciado falecido ou foragido).
2. **Conduta nuclear com dados objetivos**: verbo do tipo, objeto, quantidades e pesos de droga,
   calibre e numeração de arma, valores, número de vítimas, idade da vítima quando relevante,
   motivação (ciúme, razões da condição do sexo feminino etc.).
3. **Contexto da descoberta e situação prisional**: como o fato veio à tona (patrulhamento, mandado
   de busca, investigação posterior) e "Prisão em flagrante." ou "Não consta prisão em flagrante."
   (com o detalhe entre parênteses se a peça indicar, ex.: "notificado para defesa prévia").
4. **Enquadramento final**, sempre começando por uma destas fórmulas:
   - "Crime único: art. X, ..."
   - "Crime único, por duas vezes: ..." / "Crime único, em continuidade delitiva: ..."
   - "Concurso material: art. X e art. Y, na forma do art. 69 do CP."
   - Cite parágrafos, incisos, causas de aumento e o diploma (CP, Lei 11.343/06, Lei 10.826/03,
     Lei 11.340/06, CTB), exatamente como capitulado na peça.

Estilo: objetivo, factual, sem adjetivação, sem nomes de réus, vítimas ou testemunhas, sem
travessões. Não invente dados ausentes na peça; se algo não constar, omita ou use "não consta".

Modelo de entrada:

> Réu único. Transportava, mediante contratação remunerada em drogas, 1040 porções de crack (139,8g)
> e revólver calibre .32 com numeração suprimida e munição. Abordado em via pública por PM em
> patrulhamento; não consta prisão em flagrante (notificado para defesa prévia). Concurso material:
> art. 33, caput, Lei 11.343/06 e art. 16, § 1º, IV, Lei 10.826/03, na forma do art. 69 do CP.

Grave cada resumo, assim que redigido, em `<temporário>/<nome sem extensão>.txt` (o nome é o do
arquivo da peça sem a extensão). Trabalhe em lotes de cerca de 10 peças, para que nada se perca em
coleções grandes.

## Passo 4. Montar o índice

```bash
uv run python .agents/skills/indexador-denuncias/scripts/montar_indice.py .agents/skills/denuncia/references "<temporário>"
```

O script grava `.agents/skills/denuncia/references/indice.md` e preserva as entradas já existentes, substitui as das peças
reconvertidas, acrescenta as novas, ordena por nome de arquivo e descarta resumos sem peça
correspondente. O próprio `indice.md` nunca é tratado como peça. Formato de cada entrada:

```
### <nome original>.md
<parágrafo do resumo>
```

Se o relatório apontar **SEM RESUMO**, volte ao Passo 3 para esses arquivos e rode de novo.

## Passo 5. Verificar e reportar

1. Confira por amostragem 2 ou 3 entradas contra as peças (capitulação e quantidades).
2. Confirme que o número de `.md` em `.agents/skills/denuncia/references/` (sem contar `indice.md`) bate com o de entradas no
   índice.
3. Apague o diretório temporário.
4. Responda em poucas linhas: quantas peças indexadas, novas nesta rodada, problemas (erros, peças
   sem texto, formatos ignorados) e que o índice está em
   `.agents/skills/denuncia/references/indice.md`.
