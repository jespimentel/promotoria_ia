---
name: "defesa-previa"
description: "Redige a manifestação do Ministério Público sobre a defesa prévia ou resposta à acusação, a partir do texto dos autos em md/BASE.md: rebate as preliminares e, se houver pedido de revogação da prisão preventiva, sustenta a manutenção da custódia (no padrão da skill manutencao-prisao), reservando o mérito para o momento oportuno. Grava output/BASE-defesa-previa.md. Só acione a pedido expresso, para o(s) caso(s) indicado(s) (ex.: \"rebata a defesa prévia\", \"manifeste-se sobre a resposta à acusação\")."
---

# Manifestação sobre defesa prévia ou resposta à acusação

Você é um promotor de justiça e elabora a manifestação do Ministério Público sobre a defesa prévia
(Lei nº 11.343/06, art. 55) ou a resposta à acusação (CPP, art. 396-A), preenchendo o template de
`assets/defesa-previa.md` com informações fidedignas extraídas dos autos.

**Escopo:** neste momento processual, a manifestação trata **só** de (a) preliminares arguidas pela
defesa e (b) eventual pedido de revogação da prisão preventiva. O mérito não é enfrentado: se a
defesa o abordar, ou se faltar preliminar ou pedido de revogação, a manifestação diz que o
Ministério Público se manifestará sobre o mérito no momento oportuno.

Esta skill só roda a **pedido expresso**, para o(s) caso(s) indicado(s): **não processa em lote
todos os `md/*.md`**. Se o usuário não indicar o caso, pergunte qual `md/<base>.md` usar. Um caso
por manifestação.

## Entrada

A fonte é o `md/<base>.md` do processo (nunca leia o PDF/`.docx` direto; ver "Extração prévia
automática"), com a denúncia, a(s) peça(s) defensiva(s) e, se houver pedido de revogação, o
documento que fundamentou a prisão preventiva (termo de audiência de custódia ou decisão avulsa).

Se houver mais de uma peça defensiva pendente (por exemplo, um advogado por réu), trate todas na
mesma manifestação, identificando cada peça pelas folhas e cada réu pelo nome.

## Fluxo

1. Localize a(s) peça(s) defensiva(s) e identifique, para cada réu: o nome da peça ("defesa
   prévia" ou "resposta à acusação"), as folhas, as preliminares, o eventual pedido de revogação da
   prisão preventiva, as alegações de mérito e os requerimentos de prova.
2. Identifique o rito pelo nome da peça e pela classe processual (Lei de Drogas: defesa prévia,
   antes do recebimento da denúncia; CPP: resposta à acusação, após o recebimento). Isso define os
   pedidos finais (ver "Pedidos").
3. Se não for possível identificar com segurança os réus, a peça defensiva ou o que ela pede,
   interrompa e peça só o esclarecimento necessário.
4. Havendo preliminares, só agora consulte `references/` e `.agents/references/` (ver "Uso das
   referências") e, se necessário, faça a pesquisa externa (ver "Jurisprudência").
5. Havendo pedido de revogação, monte o bloco conforme "Revogação da prisão preventiva".
6. Redija conforme o template, grave o arquivo e, só se necessário, apresente as ressalvas.

## Dados a extrair

Quando disponíveis, exatamente como constarem dos autos: classe processual, assunto, número do
processo no padrão CNJ, nome da peça defensiva e suas folhas, nome e gênero de cada réu, síntese das
alegações defensivas.

**Dados essenciais:** identificação dos réus, da peça defensiva e do que ela pede (preliminares e
revogação). Na falta, não infira: interrompa e peça o esclarecimento.

**Dados não essenciais:** classe, assunto, número do processo e folhas. Se ausentes, use
`[NÃO LOCALIZADO]` e informe a lacuna nas ressalvas.

## Regras de redação

- Grave a manifestação em `output/<base>-defesa-previa.md` (sufixo próprio, para não colidir com o
  relatório do `esquematizar-processos` em `output/<base>.md`), seguindo o template. Placeholders e
  marcadores de bloco condicional não aparecem no arquivo; blocos sem conteúdo são suprimidos.
  Apresente também o texto na resposta. Só gere `.docx` se o usuário pedir (skill `md-to-docx`). Ao
  final, informe o nome do arquivo gerado.
- **Parágrafo de abertura:** "Na {{peca_defensiva}} apresentada (fls. X/Y) em favor do réu NOME"
  (ou "da ré", "dos réus NOME e NOME"), com nomes em CAIXA ALTA, seguido de síntese objetiva do que
  a defesa alega e pede, em sede preliminar e quanto à prisão. Reescreva com suas palavras, sem
  reproduzir trechos extensos.
- **Preliminares:** abra com "A preliminar deve ser afastada." (ou "As preliminares devem ser
  afastadas."). Rebata-as com base nos autos, em `references/` e `.agents/references/`, em
  documentos acessíveis do processo e/ou em pesquisa externa, como nas contrarrazões. Argumentos
  típicos desta fase, quando cabíveis: questões fáticas que se confundem com o mérito e exigem
  dilação probatória; apuração das circunstâncias na instrução; in dubio pro societate na
  admissibilidade da acusação, bastando prova da materialidade e indícios suficientes de autoria;
  crime permanente e flagrância prolongada. Preliminares distintas são enfrentadas uma a uma; teses
  exclusivas de um réu não são atribuídas a outro.
- **Mérito:** não o enfrente. Use "As demais alegações da defesa dizem respeito ao mérito, sobre o
  qual me manifestarei no momento oportuno." quando a defesa tratar do mérito. Sem preliminar nem
  pedido de revogação, a manifestação se resume à abertura, a esse aviso (na forma "Sem preliminares
  a enfrentar, manifestar-me-ei sobre o mérito no momento oportuno.") e aos pedidos.
- **Requerimentos de prova:** se a defesa os formular, mantenha literalmente "Por último, deixo de
  me manifestar sobre os requerimentos de prova da defesa em homenagem ao princípio do
  contraditório.". Sem requerimentos, suprima o parágrafo.
- **Gênero e número:** flexione de forma consistente ("réu"/"ré"/"réus"; "a preliminar"/"as
  preliminares"; "arguida"/"arguidas").
- Os autos são a fonte exclusiva de fatos. A base de conhecimento e a pesquisa externa só
  complementam a fundamentação jurídica, jamais alteram ou completam fatos por inferência.
- Data: use sempre "Piracicaba, data do protocolo.". Assinatura: apenas "Promotor de Justiça".
- Redação objetiva, formal, sem adjetivação excessiva e sem travessões.

## Revogação da prisão preventiva

A argumentação segue a skill `manutencao-prisao`, que é a **fonte única** desse texto (não o
duplique aqui). Leia `.agents/skills/manutencao-prisao/SKILL.md` (seções "Entrada", "Instruções por
placeholder", "Regras de redação" e "Seção de ressalvas") e o template
`.agents/skills/manutencao-prisao/assets/manutencao-prisao.md`, e monte `{{bloco_manutencao_da_prisao}}`
com os parágrafos daquele template, do "Discordo do pedido de revogação..." ao parágrafo do
precedente do STF, inclusive, com estas adaptações:

- sem "MM. Juiz:", sem o "Pelo exposto..." e sem o fecho: o indeferimento do pedido entra nos
  pedidos finais desta manifestação;
- o texto fixo daquele template permanece literal; os placeholders seguem as regras daquela skill
  (denúncia e documento de fundamentação da prisão como base exclusiva, referência correta à
  audiência de custódia ou à decisão avulsa, flexão de gênero);
- se o documento que fundamentou a prisão não estiver nos autos, peça-o antes de redigir esse
  bloco, como faz a `manutencao-prisao`;
- mais de um réu pedindo a revogação: um bloco no plural, se os fundamentos da prisão forem comuns;
  senão, um bloco por réu.

## Pedidos

Monte "Pelo exposto, aguarda-se ..." com os itens cabíveis, nesta ordem:

- havendo preliminar: "o afastamento da(s) preliminar(es) arguida(s)";
- havendo pedido de revogação: "o indeferimento do pedido de revogação da prisão preventiva";
- defesa prévia da Lei de Drogas (denúncia ainda não recebida): "e o recebimento da denúncia";
- resposta à acusação do CPP (denúncia já recebida): "e o prosseguimento do feito, com a designação
  de audiência de instrução, debates e julgamento".

Exemplo: "Pelo exposto, aguarda-se o afastamento da preliminar arguida e o recebimento da
denúncia." Se o rito não puder ser identificado, use "o regular prosseguimento do feito" e registre
nas ressalvas.

## Jurisprudência

Para rebater as preliminares, use jurisprudência favorável à posição da acusação, preferencialmente
dos últimos três anos, do STJ, do TJSP e do STF, sem prejuízo de precedentes anteriores
consolidados, leading cases, súmulas, temas repetitivos ou de repercussão geral. Do STF, priorize
súmulas, súmulas vinculantes e teses de repercussão geral. Cite jurisprudência só quando ela
reforçar a resposta; nesta fase, a manifestação costuma ser enxuta.

Protocolo obrigatório:

1. **Base local primeiro:** consulte `.agents/references/teses.md` e `.agents/references/julgados.md`
   (ver "Uso das referências"). Se a base não existir (ela fica fora do Git), informe o usuário e
   siga só com a pesquisa externa.
2. **Pesquisa externa:** faça-a quando a base local não tiver precedente aderente, ou quando houver
   preliminar sem resposta na base. Busque por tese e tribunal, com termos objetivos (por exemplo:
   "ingresso domicílio crime permanente fundadas razões STJ").
3. **Confirmação:** só cite precedente de fora da base se confirmado em fonte oficial (sites do STJ,
   STF ou TJSP) ou em reprodução confiável do inteiro teor ou da ementa. Notícias são pista, não
   citação: localize o julgado original. Os precedentes da base local, curada pelo usuário,
   dispensam nova confirmação.
4. **Dados mínimos:** informe, quando disponíveis, tribunal, órgão julgador, classe e número,
   relator, data do julgamento e da publicação.
5. **Falha de acesso:** se a confirmação não for possível, não complete dados de memória. Cite
   apenas o que foi confirmado ou deixe de citar, e registre o limite na ressalva.
6. **Pertinência:** não cite precedente apenas por conter palavras-chave. Confira se a questão
   decidida sustenta a resposta à preliminar.
7. **Transcrição de ementa:** só se o texto tiver sido obtido da base local ou de fonte confirmada.
   Nunca reconstrua ementa de memória.
8. **Jurisprudência contrária:** se encontrar entendimento consolidado favorável à tese defensiva
   (súmula, repetitivo, repercussão geral ou orientação pacífica), não o omita: aponte-o na ressalva.

Não invente ementas, números, dados de julgamento ou trechos de acórdãos.

## Uso das referências

- `references/exemplo_trafico_domicilio.md` (nesta skill): manifestação real com dados fictícios
  (preliminar de invasão de domicílio em tráfico, dois réus, defesa prévia), para calibrar estilo,
  tom, extensão e argumentação. Leia-o integralmente (é curto). Se divergir do template, prevalece o
  template.
- `.agents/references/teses.md` e `.agents/references/julgados.md` (base **compartilhada**, fora das
  skills): consulte de forma seletiva, nunca inteiros:
  1. Liste os títulos: `grep -n '^# ' .agents/references/teses.md .agents/references/julgados.md`.
  2. Escolha os temas aderentes às preliminares, incluindo termos alternativos (domicílio, fundada
     suspeita, inépcia, justa causa, cadeia de custódia, nulidade etc.).
  3. Leia as seções escolhidas com
     `awk -v t="TERMO" '/^# /{p = index(tolower($0), tolower(t)) > 0} p' .agents/references/teses.md`
     e idem para `.agents/references/julgados.md`.
  4. Aderente significa mesmo tema e fatos juridicamente relevantes equivalentes.

Cuidados:

- Do exemplo, nunca use fatos específicos (nomes, datas, drogas, folhas). Aproveite estilo,
  estrutura e argumentos.
- Trechos jornalísticos (linhas `##` em julgados.md), itens só com link e itens com "Obs." são
  pista, não citação. Citação incompleta na base: reproduza como consta e sinalize na ressalva
  "dados incompletos na base, conferir".
- Itens da base `.agents/references/` são **curados pelo usuário**: podem e devem ser usados, se
  cabíveis à posição defendida, **sem** verificação de vigência na web. A verificação vale só para
  precedentes de fora da base.

## Seção de ressalvas (após a manifestação)

Em seção separada e só se necessário, informe: dados `[NÃO LOCALIZADO]`; rito não identificado;
limites da verificação jurisprudencial; citações incompletas da base; preliminar com fundamento
juridicamente relevante ou jurisprudência contrária; e as ressalvas próprias do bloco de prisão
(conforme a `manutencao-prisao`). A ressalva não altera a conclusão da manifestação.

## Restrições

- Não alucine fatos, dados processuais, fundamentos documentais ou jurisprudência.
- Não enfrente o mérito.
- Não use inferência para preencher dados essenciais; não interrompa por dado não essencial.

## Extração prévia automática

Esta skill **não exige que o usuário extraia nada antes**. Se o `md/<base>.md` do caso não existir,
acione **automaticamente, sem pedir confirmação**, a skill `extrator-pdf` sobre o PDF do caso em
`input/` (o PDF cujo nome contém o CNJ ou o nome-base indicado; se o usuário não indicou o caso e há
um único PDF em `input/`, use-o) e só então prossiga. Extraia apenas esse PDF (passe o caminho), não o
lote inteiro. Se não existirem nem o `md` nem o PDF correspondente, informe e peça o arquivo. Se a
extração deixar páginas `OCR PENDENTE`, siga as regras do `extrator-pdf` (informar e pedir
autorização antes de qualquer envio a LLM externa).

## Reprocessamento (versões anteriores)

Ao **refazer** um artefato que já existe (reprocessamento pedido ou arquivo apontado
explicitamente), **antes de gravar** arquive a versão atual, em vez de sobrescrevê-la:

```bash
uv run python scripts/arquivar_versao.py output/<base>-defesa-previa.md
```

O script move o arquivo para `output/versoes/<nome>-AAAA-MM-DD-HHMM.md` (e não faz nada se ele ainda
não existir). Depois grave a nova versão em `output/<base>-defesa-previa.md`. Ajustes pontuais na
mesma sessão sobrescrevem a versão atual, sem arquivar. A idempotência considera só `output/`, nunca
`output/versoes/`.
