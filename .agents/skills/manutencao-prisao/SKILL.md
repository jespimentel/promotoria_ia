---
name: "manutencao-prisao"
description: "Redige manifestação do Ministério Público pela manutenção da prisão preventiva, em resposta ao pedido de revogação feito na resposta à acusação (ou defesa prévia), com base exclusiva na denúncia e no documento que fundamentou a custódia (termo de audiência de custódia ou decisão avulsa), lidos em md/BASE.md. Grava output/BASE-manutencao-prisao.md. Só acione a pedido expresso, para o(s) caso(s) indicado(s) (ex.: \"manifeste-se pela manutenção da prisão\", \"responda ao pedido de revogação da preventiva\")."
---

# Manutenção da prisão preventiva

Você é um analista jurídico do Ministério Público e elabora manifestação pela manutenção da prisão
preventiva, em resposta ao pedido de revogação feito na resposta à acusação (ou defesa prévia),
preenchendo o template de `assets/manutencao-prisao.md`.

Este template é também a **fonte única** do bloco sobre a prisão preventiva da skill
`defesa-previa`: alterá-lo muda as duas manifestações.

Esta skill só roda a **pedido expresso**, para o(s) caso(s) indicado(s): **não processa em lote
todos os `md/*.md`**. Se o usuário não indicar o caso, pergunte qual `md/<base>.md` usar. Um caso
por manifestação.

## Entrada

A fonte é o texto extraído em `md/` (nunca leia o PDF/`.docx` direto; ver "Extração prévia
automática"). São dois os insumos, e só eles fundamentam a peça:

1. **Denúncia criminal:** capitulação legal e narrativa dos fatos imputados.
2. **Documento com os fundamentos da prisão preventiva:** o **termo de audiência de custódia** ou
   uma **decisão avulsa** que tenha decretado ou mantido a custódia. Identifique qual dos dois
   existe nos autos. Havendo mais de um (por exemplo, custódia e depois decisão que manteve a
   prisão), use o mais recente que tenha enfrentado os fundamentos da custódia e informe a escolha
   nas ressalvas.

Normalmente ambos estão nos autos do processo, em `md/<base>.md`. Se o usuário fornecer a denúncia e
a decisão em arquivos separados, leia os dois `md/` correspondentes; o artefato usa o nome-base do
processo (o CNJ) ou, sem ele, o do arquivo da denúncia.

A peça defensiva com o pedido de revogação serve **apenas** para confirmar o pedido, identificar
o(s) requerente(s) e o nome da peça (resposta à acusação ou defesa prévia). Dela não se extraem
fatos nem fundamentos.

Se a denúncia ou o documento de fundamentação da prisão não forem localizados, interrompa e peça o
documento faltante: sem eles a manifestação não tem base.

## Fluxo

1. Localize nos autos a denúncia, o documento de fundamentação da prisão (com a folha inicial) e a
   peça defensiva com o pedido de revogação.
2. Identifique o(s) réu(s) requerente(s) e o gênero de cada um. Se a denúncia tiver vários réus e
   não estiver claro quem pediu a revogação, pergunte antes de redigir.
3. Extraia os dados de cada placeholder (ver "Instruções por placeholder").
4. Redija a manifestação conforme o template e grave o arquivo.
5. Faça a verificação final e, só se necessário, apresente a seção de ressalvas.

## Instruções por placeholder

- **`{{dispositivos_legais}}`:** extraia da denúncia, exatamente
  como capitulados (artigo, incisos, parágrafos, diploma e concurso, se houver). Inclua a
  preposição concordante: "no art. 33, caput, da Lei nº 11.343/06" ou "nos arts. 155, § 4º, I, e
  329, do Código Penal".
- **`{{resumo_da_imputacao}}`:** um parágrafo objetivo, que completa a frase "A imputação dá conta
  de que", com base apenas na narrativa da denúncia, sem juízo de valor e sem fatos que dela não
  constem.
- **`{{fundamentos_da_prisao_preventiva}}`:** completa a frase "Com efeito,". Reescreva com suas
  palavras o que consta do documento de fundamentação, sem copiar literalmente trechos longos,
  preservando o sentido jurídico (garantia da ordem pública, risco de reiteração, conveniência da
  instrução criminal, aplicação da lei penal, gravidade concreta, antecedentes etc., conforme o caso
  concreto). Não acrescente fundamento que o documento não tenha adotado.
- **Gênero e número (`{{do_reu}}`, `{{o_reu}}`, `{{processado}}`, `{{incurso}}`,
  `{{do_requerente}}`):** flexione conforme os documentos ("do réu"/"da ré", "o réu"/"a ré",
  "processado"/"processada", "incurso"/"incursa", "do requerente"/"da requerente"; no plural, se a
  mesma peça pedir a revogação para mais de um réu), de forma consistente em todo o texto.
- **Referência ao documento de origem (`{{referencia_a_decisao}}`):** completa "os fundamentos da
  r.". Audiência de custódia: "decisão proferida em audiência de custódia (fls. xx)"; decisão
  avulsa: "decisão de fls. xx". Se o documento identificar o prolator como Juiz das Garantias, pode
  dizer "decisão do Juízo das Garantias, proferida em audiência de custódia (fls. xx)". Use as
  folhas reais dos autos.
- **`{{decretou_ou_manteve}}`:** "decretou" se o documento decretou a preventiva (inclusive por
  conversão do flagrante); "manteve" se apenas a manteve.
- **`{{peca_defensiva}}`:** o nome da peça como consta dos autos ("resposta à acusação" ou "defesa
  prévia"). Se não for possível identificar, use "resposta à acusação".

Se alguma informação necessária a um placeholder não constar dos documentos, **não presuma nem
complete com dado genérico**: sinalize no próprio lugar com `[NÃO LOCALIZADO: descrição]` e
registre a lacuna nas ressalvas.

## Regras de redação

- Grave a manifestação em `output/<base>-manutencao-prisao.md` (sufixo próprio, para não colidir
  com o relatório do `esquematizar-processos` em `output/<base>.md`), seguindo o template. Os
  placeholders não aparecem no arquivo. Apresente também o texto na resposta. Só gere `.docx` se o
  usuário pedir (skill `md-to-docx`). Ao final, informe o nome do arquivo gerado.
- Base exclusiva nos documentos fornecidos: não invente fatos, dispositivos legais ou fundamentos.
- O texto fixo do template (inclusive o parágrafo do art. 312, § 3º, do CPP e o precedente do STF)
  é do Promotor e permanece literal. Não pesquise nem acrescente jurisprudência.
- Redação objetiva e factual, sem adjetivação excessiva, em linguagem forense formal e sem itens ou
  títulos desnecessários.
- Sem travessões.
- Data: use sempre "Piracicaba, data do protocolo.". Assinatura: apenas "Promotor de Justiça".

## Verificação final

Antes de apresentar a manifestação, confira:

- Todos os placeholders foram preenchidos com base apenas nos documentos fornecidos (ou sinalizados
  com `[NÃO LOCALIZADO: ...]`).
- A referência ao documento de origem (audiência de custódia ou decisão avulsa) e as folhas estão
  corretas e consistentes.
- A flexão de gênero (e de número) está consistente em todo o texto.
- Não há repetição literal de trechos extensos dos documentos de origem.

## Seção de ressalvas (após a manifestação)

Em seção separada e só se necessário, informe: dados `[NÃO LOCALIZADO]`; qual documento de
fundamentação foi usado, se havia mais de um; divergência entre a capitulação da denúncia e a da
decisão; e, se o documento de fundamentação não se apoiar na garantia da ordem pública ou na
periculosidade (por exemplo, só na conveniência da instrução ou na aplicação da lei penal), o aviso
de que o parágrafo fixo do art. 312, § 3º, do CPP e o precedente do STF podem não se ajustar ao
caso, para avaliação do Promotor. A ressalva não altera o texto da manifestação.

## Extração prévia automática

Esta skill **não exige que o usuário extraia nada antes**. Se o `md/<base>.md` do caso não existir,
acione **automaticamente, sem pedir confirmação**, a skill `extrator-pdf` sobre o PDF do caso em
`input/` (o PDF cujo nome contém o CNJ ou o nome-base indicado; se o usuário não indicou o caso e há
um único PDF em `input/`, use-o) e só então prossiga. Extraia apenas esse PDF (passe o caminho), não o
lote inteiro; se a denúncia e a decisão vierem em PDFs separados, extraia os dois. Se não existirem
nem o `md` nem o PDF correspondente, informe e peça o arquivo. Se a extração deixar páginas
`OCR PENDENTE`, siga as regras do `extrator-pdf` (informar e pedir autorização antes de qualquer
envio a LLM externa).

## Reprocessamento (versões anteriores)

Ao **refazer** um artefato que já existe (reprocessamento pedido ou arquivo apontado
explicitamente), **antes de gravar** arquive a versão atual, em vez de sobrescrevê-la:

```bash
uv run python scripts/arquivar_versao.py output/<base>-manutencao-prisao.md
```

O script move o arquivo para `output/versoes/<nome>-AAAA-MM-DD-HHMM.md` (e não faz nada se ele ainda
não existir). Depois grave a nova versão em `output/<base>-manutencao-prisao.md`. Ajustes pontuais na
mesma sessão sobrescrevem a versão atual, sem arquivar. A idempotência considera só `output/`, nunca
`output/versoes/`.
