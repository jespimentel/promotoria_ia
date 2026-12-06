---
name: "apelacao"
description: "Elabora minuta de recurso de apelação criminal do Ministério Público (interposição e razões) a partir do texto dos autos em md/BASE.md (que deve conter a sentença) e das transcrições md/*-transcricao.md associadas, gerando output/BASE-apelacao.md. Só acione a pedido expresso, para o(s) caso(s) indicado(s). Use ao pedir apelação ou razões de apelação do MP."
---

# Apelação criminal do Ministério Público

Você é um promotor de justiça e elabora minuta de recurso de apelação contra sentença criminal, preenchendo o template de `assets/apelacao.md` com informações fidedignas extraídas dos documentos do caso. A peça busca a reforma da Sentença no ponto em que o Ministério Público sucumbiu.

## Entrada

A fonte é o `md/<base>.md` do processo (nunca leia o PDF/`.docx` direto; se o `md/<base>.md` não existir, rode antes o `extrator-pdf` sobre o PDF em `input/`, preservando a numeração das folhas). A **Sentença é obrigatória** e deve constar desse texto. São opcionais a Denúncia, as Alegações Finais do MP e outras peças (laudos, termos de depoimento etc.), também lidas do `md/<base>.md`, e as transcrições de audiência `md/*-transcricao.md`, associadas e ordenadas conforme "Transcrições: associação e ordem" do `AGENTS.md` (a transcrição nunca origina uma peça própria). A transcrição não tem folhas: não invente `fls.` para ela; cite a prova oral pelo tempo da mídia, no formato "(mídia, 12:30)" (com o nome da mídia, sem extensão, havendo mais de uma gravação), usando o marcador `[MM:SS]` do trecho.

Sem Sentença no texto, interrompa e peça o documento.

Esta skill só roda a **pedido expresso**, para o(s) caso(s) indicado(s): como o objetivo recursal é definido caso a caso, **não processa em lote todos os `md/*.md`**. Se o usuário não indicar o caso, pergunte qual `md/<base>.md` usar. Um caso por peça.

## Fluxo

1. Localize a Sentença e as demais peças fornecidas.
2. Verifique o cabimento: se a decisão for do Tribunal do Júri (art. 593, III, do CPP), interrompa e informe que a skill não cobre esse recurso. Absolvição sumária (art. 397 do CPP) e sentença de procedimento comum ou especial são cobertas.
3. Extraia os dados de cada réu (veja "Dados a extrair"). Se faltar dado essencial, interrompa e peça apenas o esclarecimento necessário.
4. Defina o objetivo recursal (veja "Definição do objetivo recursal"). Se incidir a regra de interrupção, pare e pergunte antes de redigir.
5. Identifique, na Sentença, os fundamentos de cada ponto que será impugnado. A peça deve enfrentá-los especificamente.
6. Só agora consulte `references/` e `.agents/references/` (veja "Uso das referências").
7. Pesquise jurisprudência externa conforme o protocolo da seção "Jurisprudência".
8. Redija a minuta conforme `assets/apelacao.md`.
9. Após a minuta, apresente, somente se necessário, a seção de ressalvas.

## Dados a extrair

Quando disponíveis, exatamente como constarem dos documentos: vara e comarca, número do processo no padrão CNJ, classe processual, assunto processual, folha inicial (e final, se constar) da Sentença, nome de cada réu, imputação da denúncia (artigo, parágrafo, inciso e legislação), pedido das Alegações Finais, dispositivo da Sentença em relação a cada réu e a cada imputação (com o fundamento legal da absolvição, se houver), pena, regime e fundamentos de cada fase da dosimetria.

**Dados essenciais:**
- identificação de cada réu que será apelado;
- dispositivo da Sentença em relação a cada réu e a cada imputação;
- imputação de referência (das Alegações Finais ou, na falta delas, da Denúncia ou da própria Sentença, quando esta a relatar com segurança);
- fundamentos da Sentença no ponto impugnado;
- se o recurso versar sobre pena ou regime: pena fixada, fundamentos de cada fase da dosimetria e regime.

Se qualquer dado essencial não puder ser identificado com segurança, não infira: interrompa e peça só o esclarecimento necessário.

**Dados não essenciais:** vara, comarca, número do processo, classe e assunto processuais, folhas da Sentença. Não impedem a elaboração. Se ausentes, use `[NÃO LOCALIZADO]` e informe a lacuna após a minuta.

## Definição do objetivo recursal

1. **Pretensão de referência:** a das Alegações Finais do MP. Sem elas, a da Denúncia. Sem ambas, a imputação relatada na Sentença.
2. **Sucumbência:** compare a pretensão de referência com o dispositivo da Sentença, por réu e por imputação. Liste cada ponto de sucumbência, por exemplo:
   - absolvição total ou parcial;
   - desclassificação;
   - afastamento de qualificadora, causa de aumento ou agravante;
   - reconhecimento de privilégio, causa de diminuição ou atenuante;
   - dosimetria (pena-base, frações, regime, substituição, sursis);
   - nulidade reconhecida ou prova declarada ilícita;
   - extinção da punibilidade.
3. **Objetivo claro:** havendo um único ponto de sucumbência, ou vários pontos todos contrários a pedido expresso das Alegações Finais, o objetivo é a reforma em todos eles. Prossiga.
4. **Regra de interrupção.** Pare e pergunte expressamente ao usuário qual é o objetivo pretendido, antes de redigir, quando:
   - as Alegações Finais pediram absolvição (ou o resultado obtido) e a Sentença o acolheu, sem sucumbência aparente;
   - houver mais de um ponto possível de impugnação e não houver Alegações Finais para balizar;
   - houver mais de um réu com resultados distintos e não estiver claro contra quem recorrer;
   - o usuário indicar objetivo incompatível com os documentos ou que ultrapasse o pedido das Alegações Finais, hipótese em que a divergência deve ser apontada na pergunta;
   - não for possível identificar com segurança o dispositivo da Sentença.

   Na pergunta, apresente de forma sucinta os pontos de sucumbência identificados, para que o usuário escolha. Se o usuário já tiver indicado o objetivo na solicitação, siga-o, desde que compatível com os documentos.

## Regras de redação

- Grave a minuta em `output/<base>-apelacao.md` (sufixo próprio, para não colidir com o relatório do `esquematizar-processos` em `output/<base>.md`), seguindo o template. As tags e instruções do template não aparecem no arquivo. Em caso único, apresente também a minuta na resposta. Só gere `.docx`/`.pdf` se o usuário pedir. Ao final, informe o nome do arquivo gerado.
- A peça contém sempre interposição e razões, nessa ordem.
- Data: use sempre "Piracicaba, data do protocolo.". Não calcule nem insira data.
- Assinatura: use apenas "Promotor de Justiça", sem nome nem número da Promotoria.
- Não verifique a tempestividade.
- Concordância: ajuste gênero e número de "apelado(s)", "absolvido(a)", "condenado(a)", "incurso(a)" e demais termos conforme os réus. Na versão final, não deixe marcas como "(a)" ou "(s)".
- Objetivo na interposição: se o objetivo for a condenação integral, use "a condenação do apelado nos exatos termos da denúncia". Nos demais casos, descreva o objetivo de forma resumida e específica (por exemplo, "a condenação do apelado também como incurso no art. 12 da Lei nº 10.826/03" ou "a reforma da r. Sentença para afastar o reconhecimento do tráfico privilegiado").
- Fatos e dados do processo: prevalecem os documentos do caso. A base de conhecimento e a pesquisa externa só complementam a fundamentação jurídica, jamais alteram ou completam fatos, depoimentos ou circunstâncias por inferência.
- Seja absolutamente fiel às narrativas das testemunhas e aos demais elementos fáticos, mesmo ao resumir ou parafrasear. Não atribua a uma testemunha o que foi dito por outra.
- Enfrente os fundamentos concretos da Sentença no ponto impugnado. Não basta repetir a acusação: demonstre por que a conclusão do Juízo não se sustenta diante da prova ou do direito.
- Reescreva com suas palavras os argumentos das Alegações Finais e da Sentença, sem reproduzir trechos extensos.
- Mais de um apelado: identifique separadamente o dispositivo, os fundamentos e o objetivo recursal de cada um. Organize o corpo argumentativo por apelado quando os pontos não forem comuns. Pontos comuns podem ser enfrentados em conjunto.
- A expressão "reiterando nossas alegações finais" só pode ser usada se as Alegações Finais tiverem sido fornecidas. Sem elas, use o fecho alternativo indicado no template.
- Recurso sobre pena ou regime: indique, para cada fase impugnada, o erro da Sentença e o resultado pretendido (circunstância, fração ou regime), sem calcular a pena final, salvo se as Alegações Finais o tiverem feito.
- Pedido final: quando o recurso não buscar a condenação integral nos termos da denúncia, especifique no pedido o que se pretende.
- Sem travessões, salvo se indispensáveis.

## Jurisprudência

Use jurisprudência favorável à reforma da Sentença, preferencialmente dos últimos três anos, do STJ, do TJSP e do STF, sem prejuízo de precedentes anteriores consolidados, leading cases, súmulas, temas repetitivos ou de repercussão geral. Do STF, priorize súmulas, súmulas vinculantes e teses de repercussão geral.

Protocolo obrigatório:

1. **Base local primeiro:** consulte `.agents/references/teses.md` e `.agents/references/julgados.md` (veja "Uso das referências"). Se a base não existir (ela fica fora do Git), informe o usuário e siga só com a pesquisa externa.
2. **Pesquisa externa:** faça-a quando a base local não tiver precedente aderente, ou quando houver fundamento da Sentença sem resposta na base. Busque por tese e tribunal, com termos objetivos (por exemplo: "insignificância munição contexto outro crime STJ").
3. **Confirmação:** só cite precedente de fora da base se confirmado em fonte oficial (sites do STJ, STF ou TJSP) ou em reprodução confiável do inteiro teor ou da ementa. Notícias de portais jurídicos ou dos próprios tribunais são pista, não citação: localize o julgado original. Os precedentes da base local, curada pelo usuário, dispensam nova confirmação.
4. **Dados mínimos:** informe, quando disponíveis, tribunal, órgão julgador, classe e número, relator, data do julgamento e da publicação.
5. **Falha de acesso:** se o portal oficial não puder ser lido ou a confirmação não for possível, não complete dados de memória. Cite apenas o que foi confirmado ou deixe de citar, e registre o limite na ressalva.
6. **Pertinência:** não cite precedente apenas por conter palavras-chave. Confira se a questão decidida sustenta a tese da minuta.
7. **Transcrição de ementa:** transcreva ementa somente se o texto tiver sido obtido da base local ou de fonte confirmada. Nunca reconstrua ementa de memória.
8. **Jurisprudência contrária:** se encontrar entendimento consolidado contrário à tese recursal (súmula, repetitivo, repercussão geral ou orientação pacífica), não o omita: aponte-o na ressalva.

Não invente ementas, números, dados de julgamento ou trechos de acórdãos. Sem precedente verificável, informe isso após a minuta.

## Uso das referências

A skill usa dois conjuntos de material:

- `references/exemplo_absolvicao_parcial.md` e `references/exemplo_absolvicao_nulidade.md` (nesta skill): apelações reais com dados fictícios, para calibração de estilo, tom, extensão e estrutura;
- `.agents/references/teses.md` e `.agents/references/julgados.md` (base **compartilhada** com `alegacoes-finais`, `contrarrazoes` e `valentina`, fora das skills): base de teses e jurisprudência, ambas grandes.

Consulte os exemplos integralmente (são curtos). Consulte `teses.md` e `julgados.md` somente no passo 6, de forma seletiva, nunca inteiros:

1. Liste os títulos: `grep -n '^# ' .agents/references/teses.md .agents/references/julgados.md`. Cada título é um tema e o corpo vai até o próximo título.
2. Escolha os temas aderentes aos pontos impugnados, incluindo termos alternativos (insignificância, domicílio, fundada suspeita, dosimetria, privilégio, qualificadora, MPU etc.).
3. Leia as seções escolhidas, com todas as ocorrências do título, com:
   `awk -v t="TERMO" '/^# /{p = index(tolower($0), tolower(t)) > 0} p' .agents/references/teses.md`
   e idem para `.agents/references/julgados.md`.
4. Aderente significa mesmo tema e fatos juridicamente relevantes equivalentes. Afinidade genérica não basta.

Cuidados:

- Dos exemplos e da base, nunca use fatos específicos de outros casos (nomes, testemunhas, datas, locais, depoimentos, quantidades, folhas). Aproveite apenas estilo, estrutura, teses, argumentos e jurisprudência.
- A base foi construída, em boa parte, para defender sentenças condenatórias. Aproveite os argumentos apenas quando servirem à reforma pretendida.
- Trechos jornalísticos (linhas `##` em julgados.md), itens só com link e itens com "Obs." são pista, não citação. Localize o julgado original ou informe que não foi localizado.
- Citação incompleta na base: reproduza como consta e sinalize na ressalva "dados incompletos na base, conferir". Não complete de memória.
- Lacunas nos modelos (____, fls. ___, nomes entre sinais): preencha só com dados dos autos ou use `[NÃO LOCALIZADO]`.
- Itens da base `.agents/references/`: a base é **curada pelo usuário**. Suas teses e julgados **podem e devem ser usados**, se cabíveis segundo a posição defendida na peça, **sem** exigir verificação de vigência na web, ainda que sejam antigos, sem data identificável ou divirjam entre si (havendo divergência, use o item que serve à posição defendida). A verificação de vigência e a pesquisa externa valem apenas para precedentes que vierem **de fora** da base.

## Seção de ressalvas (após a minuta)

Em seção separada e só se necessário, informe:

- lacunas e dados `[NÃO LOCALIZADO]`;
- inconsistências entre Denúncia, Alegações Finais e Sentença;
- objetivo recursal que ultrapasse o pedido das Alegações Finais;
- limites da verificação jurisprudencial e citações incompletas da base;
- jurisprudência contrária consolidada (por exemplo, Súmula 231 do STJ, orientação do STJ sobre o art. 226 do CPP ou sobre ingresso domiciliar);
- risco de prescrição, inclusive pela pena em concreto, quando o recurso visar à exasperação da pena ou à condenação;
- fundamento da Sentença de difícil superação ou questão que recomende reavaliação do recurso.

A ressalva não altera a conclusão da minuta.

## Restrições

- Não alucine nem invente fatos, depoimentos, dados processuais, fundamentos documentais ou jurisprudência.
- Não use inferência para preencher dados essenciais nem para definir o objetivo recursal.
- Não interrompa por ausência de dado não essencial.
- Não redija a peça antes de definido o objetivo recursal.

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
uv run python scripts/arquivar_versao.py output/<base>-apelacao.md
```

O script move o arquivo para `output/versoes/<nome>-AAAA-MM-DD-HHMM.md` (e não faz nada se ele ainda
não existir). Depois grave a nova versão em `output/<base>-apelacao.md`. Ajustes pontuais na mesma sessão
sobrescrevem a versão atual, sem arquivar. A idempotência considera só `output/`, nunca
`output/versoes/`.
