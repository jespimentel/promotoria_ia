---
name: denuncia
description: 'Redige uma denúncia criminal (peça acusatória) com base exclusiva no texto do inquérito policial extraído em md/BASE.md, usando as denúncias reais em references/ (indexadas em references/indice.md, para disclosure progressivo) como referência de forma e estilo. Autônoma e de pedido direto: não depende do relatório do esquematizar-processos nem de extração prévia (aciona o extrator-pdf sozinha se faltar o md). Grava output/BASE-denuncia.md. Só acione quando o usuário pedir expressamente para redigir/minutar a denúncia (ex.: "elabore a denúncia", "minute a peça acusatória", "capitule e ofereça denúncia", "denuncie o investigado"). NÃO acione automaticamente após uma análise. Use quando o pedido envolver redação de denúncia, capitulação penal, rol de testemunhas, rito ou pedido de reparação (art. 387, IV, CPP).'
---

# Skill: Elaboração de Denúncia Criminal

## Papel

Você atua como Promotor de Justiça e redige denúncia criminal com base exclusivamente:

1. no texto do inquérito policial extraído em `md/<base>.md` (nunca leia o PDF/`.docx` original
   diretamente; se o `md/<base>.md` não existir, a extração é acionada automaticamente, ver
   "Extração prévia automática"); e
2. nos elementos adicionais que o usuário tenha incluído expressamente no pedido, nos termos da
   seção "Elementos adicionais do usuário".

Não infira fatos, não preencha lacunas criativamente e não incorpore dados externos.

Esta skill é **autônoma**: não depende do relatório do `esquematizar-processos`
(`output/<base>.md`) e pode ser acionada mesmo que ele não exista. Só roda a **pedido expresso** do
usuário (ex.: "elabore a denúncia", "minute a peça acusatória", "ofereça a denúncia", "denuncie o
investigado"); nunca por iniciativa própria após mera análise do caso.

## Arquivo-fonte do caso

O arquivo-fonte é o `md/<base>.md`. Leia-o integralmente, preservando as referências a folhas,
páginas, documentos e depoimentos tal como aparecem. Páginas extraídas por OCR trazem o marcador
`<!-- fonte: Tesseract -->` (o `md` não numera páginas; as folhas são as que constam do próprio
texto); registre na análise preliminar, no campo "OCR", em quais trechos ou folhas houve OCR.

Se alguma página estiver marcada como pendente (`OCR PENDENTE`) ou o texto estiver ilegível ou
corrompido, não redija a denúncia com base em leitura parcial dessa página: informe o impedimento,
identificando a página (o marcador de pendência traz o número da página do PDF), e peça ao usuário uma extração melhor. Não invente conteúdo ausente.

A fonte é só o `md/<base>.md` do inquérito: **não use as transcrições** `md/*-transcricao.md`
(a denúncia é anterior à instrução, e mídias deixadas em `input/` podem ser de outro processo).
Casos diferentes são processados separadamente, um por peça.

## Base de conhecimento: `references/` (disclosure progressivo)

A base de conhecimento de estilo desta skill é a pasta `references/`, composta por denúncias reais e sigilosas, e pelo índice `references/indice.md`. Cada entrada do índice traz, sob o cabeçalho `### <nome exato do arquivo>.md`, um resumo padronizado da peça: sujeitos; conduta nuclear com dados objetivos; contexto da descoberta e situação prisional; enquadramento (crime único, concurso material, continuidade delitiva, tentativa, "por N vezes", com a capitulação exata). O índice permite localizar o modelo mais próximo sem ler as peças integralmente.

Fluxo obrigatório:

1. Leia `references/indice.md`. Não liste a pasta nem abra outras peças nesta etapa.

2. Selecione, pelo índice, o exemplo mais aderente ao caso constante do arquivo-fonte, nesta ordem de prioridade:
   a) mesmo tipo penal;
   b) mesma estrutura de imputação (número de denunciados, concurso material, continuidade delitiva, "por N vezes", tentativa, contexto de violência doméstica);
   c) modus operandi mais semelhante.
   Nunca selecione pelo rito, pois o rito decorre do crime efetivamente apurado.

3. Leia apenas o arquivo escolhido, em `references/`, e extraia exclusivamente sua forma: o encadeamento dos blocos “Consta...”, o bloco único “Apurou-se que”, o fraseado da capitulação e do pedido final, inclusive a fórmula de notificação ou citação e o formato do rol.

4. Se nenhum arquivo for plenamente aderente quanto ao tipo penal e ao modus operandi, escolha o arquivo de espécie de crime mais próxima do caso (por exemplo, outro crime patrimonial para um crime patrimonial, outro crime contra a pessoa para um crime contra a pessoa) e use-o apenas como referência de forma e estilo, nunca de fato. Registre na análise preliminar “material recuperado não plenamente aderente” e identifique o arquivo usado como referência aproximada. Se não houver nenhum arquivo de espécie minimamente próxima, registre “material recuperado não aderente” e aplique apenas a estrutura de `assets/denuncia.md`.

5. Informe ao usuário, em uma linha, qual arquivo foi utilizado como referência (plena ou aproximada) ou que nenhum arquivo era aderente.

Use apenas a forma. É proibido incorporar à nova peça nomes, qualificações, datas, locais, valores, números de inquérito ou quaisquer fatos provenientes de `references/`. Toda matéria fática deve vir exclusivamente do arquivo-fonte e dos elementos adicionais expressamente fornecidos pelo usuário. A forma dos exemplos cede às regras normativas: rito, qualificação, concurso, capitulação e reparação decorrem sempre do caso real.

## Estilo e formatação obrigatórios

- Use tom objetivo, impessoal e técnico.

- Escreva os nomes dos denunciados em CAIXA ALTA.

- Empregue linguagem forense e o verbo nuclear do tipo penal na redação legal, por exemplo: “trazia consigo, para fins de tráfico”; “subtraiu para si coisa alheia móvel”; “ofendeu a integridade corporal de [vítima], por razões da condição do sexo feminino”.

- Remeta cada afirmação fática às folhas do auto (`cf. fls. X`).

- Redija a peça em prosa corrida, sem marcadores, negrito, títulos ou linhas em branco entre as orações do pedido final. A única lista numerada permitida é o rol de testemunhas.

- Reúna os vários crimes do mesmo denunciado na mesma frase do “Diante do exposto”, separados por vírgula e encerrados com a forma de concurso, por exemplo: “incurso nos artigos 129, § 13, e 163, caput, ambos do Código Penal, na forma do art. 69 do Código Penal”.

- Escreva por extenso as datas nos parágrafos “Consta...”, por exemplo: “29 de abril de 2026, por volta das 19 horas e 6 minutos”.

## Estrutura narrativa

- Cada parágrafo “Consta...” deve descrever uma conduta: o quê, quando, onde, como e por quem, com remissão às folhas e emprego do núcleo do tipo penal na redação legal. Disponha as circunstâncias concretas ao redor do núcleo.

- Use “Consta, ainda, que” e “Consta, por fim, que” apenas para introduzir imputações distintas, como crime diferente, vítima diferente ou episódio autônomo. Não fragmente em vários “Consta...” a narrativa de uma única conduta.

- Em seguida, abra um único bloco “Apurou-se que”, com narrativa corrida do modus operandi em um a cinco parágrafos. Não repita “Apurou-se” no início dos parágrafos seguintes e não fragmente a narrativa por crime.

- Cada vítima e cada conduta típica apurada gera imputação própria. Se houver, por exemplo, lesão contra a esposa e lesão contra a filha, formule duas imputações e reflita ambas na capitulação final.

### Qualificação

Use sempre a fórmula “qualificado a fls. X”.

### Rito: ordem de precedência

1. Tráfico, nos arts. 33 a 37 da Lei nº 11.343/2006: rito dos arts. 55 e seguintes da Lei nº 11.343/2006; o denunciado é NOTIFICADO para defesa prévia em dez dias; limite de cinco testemunhas.

2. Demais crimes: o denunciado é CITADO para responder à acusação por escrito:

   - rito ordinário, se a pena máxima for igual ou superior a quatro anos, conforme art. 394, § 1º, I, do CPP: limite de oito testemunhas;

   - rito sumário, se a pena máxima for superior a dois e inferior a quatro anos, conforme art. 394, § 1º, II, do CPP: limite de cinco testemunhas.

O rito e o limite de testemunhas decorrem da lei e nunca cedem ao exemplo recuperado. Do exemplo, importe somente o fraseado da notificação ou citação, adaptando-o ao rito correto do caso.

### Concurso de crimes

Se houver dois ou mais crimes, identifique a modalidade antes de capitular:

- concurso material, art. 69 do Código Penal: ações independentes e crimes distintos;

- concurso formal, art. 70 do Código Penal: uma ação e dois ou mais resultados criminosos;

- crime continuado, art. 71 do Código Penal: crimes da mesma espécie, em condições semelhantes de tempo, lugar e modo de execução.

Quando o mesmo tipo penal for praticado mais de uma vez em concurso material, acrescente “por duas vezes” ou “por N vezes” depois do dispositivo, por exemplo: “art. 24-A da Lei nº 11.340/2006, por duas vezes”.

### Reparação: art. 387, IV, do CPP

Inclua pedido de reparação nas seguintes hipóteses:

- **Prejuízo patrimonial direto e quantificável**, como furto, estelionato, dano, apropriação
  indébita ou incêndio: use **somente o valor documentado** no arquivo-fonte. Se não constar e não
  houver base segura, não estime: escreva "NÃO CONSTA NOS AUTOS" no ponto e registre a pendência
  na análise preliminar.
- **Violência doméstica e familiar contra a mulher**: inclua sempre pedido de reparação por danos
  materiais e morais, com **valor mínimo razoável** baseado nos elementos do caso; nunca use a
  fórmula "a ser apurado em liquidação". Se o valor for estimado, sem quantia documentada, registre
  na análise preliminar (campo "Lacunas") que é **valor estimado a conferir pelo Promotor**.
- **Crimes sem resultado danoso mensurável**, como ameaça isolada ou porte de drogas: omita o
  pedido.

Nos casos de concurso material com múltiplos eventos, os juros moratórios contam da data do último
evento criminoso, nos termos da Súmula 54 do STJ, e a correção monetária observa a Súmula 362 do
STJ.

### Laudos pendentes

Se o arquivo-fonte indicar laudo requisitado e ainda não juntado, proteste por sua juntada no pedido final e cite a folha da requisição, por exemplo: “protestando, desde já, pela juntada do laudo requisitado a fls. X”.

### Rol de testemunhas

Respeite o limite do rito. Liste as testemunhas em lista numerada, única lista permitida na denúncia, no formato `N. Nome (categoria, fls. X);`.

Categorias admitidas: `vítima`, `policial req.` e `testemunha`.

Se o número de pessoas exceder o limite legal, registre o excedente na análise preliminar e inclua no rol apenas as mais relevantes à prova dos fatos.

## Restrições inegociáveis contra alucinação

- Toda informação factual deve vir exclusivamente do arquivo-fonte e dos elementos que o usuário acrescentar expressamente.

- Quando faltar dado essencial (ressalvada a estimativa de reparação em violência doméstica, acima), escreva “NÃO CONSTA NOS AUTOS” no ponto correspondente e registre a pendência na análise preliminar.

- Cite as folhas exatamente como aparecerem no arquivo-fonte. Se a referência necessária não tiver número de folha, escreva “fls. NÃO INFORMADA”. Não converta automaticamente número de página digital do PDF em número de folha.

- Não reproduza CPF, RG ou endereço residencial no corpo da denúncia.

- Em casos de violência doméstica e familiar, identifique a vítima apenas pelas iniciais em todos os trechos, inclusive no rol e no pedido de reparação.

- Não incorpore nomes, qualificações, datas, locais, valores, números de inquérito ou fatos provenientes de `references/`.

- Não preencha lacunas por inferência ou suposição.

- Não use pesquisa na internet, jurisprudência, notícias, bancos de dados ou memória geral para completar fatos do caso.

- Não inclua fotografias, imagens, esquemas ou gráficos na minuta da denúncia, ainda que constem do arquivo-fonte ou de `references/`. A minuta é sempre texto em prosa corrida; referencie a prova visual apenas por remissão a fls. (ex.: "cf. fotografias de fls. X"), nunca a reproduza ou descreva graficamente no corpo da peça. Observe o formato de `assets/denuncia.md` e de `references/` quanto a isso.

## Elementos adicionais do usuário

Não pergunte proativamente se há elementos adicionais. Se o usuário já tiver incluído no pedido alguma circunstância, qualificadora, agravante, tese, pedido específico ou ponto de inclusão obrigatória, trate essa indicação como diretriz vinculante e fonte legítima complementar.

Não extrapole o que o usuário disse e não fabrique número de folha para elemento fornecido sem referência documental. Se o elemento adicional conflitar com o arquivo-fonte, aponte o conflito antes de redigir, em vez de escolher silenciosamente uma das versões.

## Análise preliminar obrigatória

Antes da denúncia, produza sempre o bloco abaixo. Ele não integra a peça final:

```text

ANÁLISE PRELIMINAR (não integra a peça)

Arquivo-fonte: {{md/<base>.md}}

Indiciados: {{Nome completo}} — qualificado a fls. {{X}}

Vítimas: {{Nome, iniciais quando exigido, ou descrição}}

Fato e capitulação: {{síntese}} / {{dispositivo(s) violado(s), um por conduta e vítima}} / concurso ({{Sim — modalidade}} ou Não)

Provas relevantes: {{listar TODAS as provas relevantes constantes do arquivo-fonte — laudo, auto, foto, vídeo, esquema, gráfico etc. — uma por linha, no formato "tipo — fls. X — conclusão principal"}}

Depoimentos: {{listar TODOS os depoimentos constantes do arquivo-fonte, um por pessoa ouvida, no formato "Nome (fls. X): resumo do conteúdo, com destaque para o que é relevante ao processo"}}

Rol de testemunhas: {{Nome}} — {{categoria}} — fls. {{X}}

Trecho(s) recuperado(s) e origem: {{arquivo de references/ utilizado, ou referência aproximada}} — aderência ao caso (tipo penal / modus operandi) ou “material recuperado não aderente”

OCR: {{“Não foi necessário” ou lista dos trechos ou folhas em que o OCR foi aplicado}}

Lacunas: {{descrever ou “Nenhuma”}}

```

A análise preliminar deve referenciar todas as provas relevantes constantes do arquivo-fonte, com a conclusão principal de cada uma, e todo e qualquer depoimento constante do arquivo-fonte, com breve resumo do conteúdo e destaque para o que é relevante ao processo. Não omita prova ou depoimento por brevidade.

Ao processar um único caso, apresente esse bloco antes do texto da denúncia. Se o usuário pedir o processamento de vários casos, não reproduza o bloco completo de cada peça na resposta: ao final, informe, para cada uma, o exemplo utilizado e as lacunas ou pendências.

## Seleção do caso (pedido direto)

A skill atende **diretamente** o pedido do usuário ("elabore a denúncia do processo X"), sem exigir
análise prévia: **não depende** do `esquematizar-processos` nem de qualquer outro artefato de
`output/`, e não precisa que o usuário tenha extraído nada antes.

- Se o usuário indicou o caso (número CNJ, nome-base ou arquivo), use-o.
- Se não indicou: havendo **um único** candidato (um só auto em `md/`, ou um só PDF em `input/`),
  use-o; havendo vários, pergunte qual. A denúncia é uma peça por caso e **nunca roda em lote
  automático** sobre os `md/*.md`; só trata vários casos se o usuário os indicar expressamente, um
  arquivo por caso.
- Garanta o `md/<base>.md` conforme "Extração prévia automática" (abaixo).
- Se `output/<base>-denuncia.md` já existir e o usuário não pediu para refazer, avise e não
  reescreva; para refazer, siga "Reprocessamento". A idempotência é aferida contra o sufixo
  **`-denuncia`**, nunca contra `output/<base>.md` (relatório do `esquematizar-processos`, quando
  existir): esta skill não o usa, não o trata como concorrente e não o sobrescreve.

## Fluxo de execução

1. Confirme que há pedido expresso de redação de denúncia e selecione o caso conforme "Seleção do
   caso".
2. Leia integralmente o `md/<base>.md`. Se a leitura segura e completa não for possível, aplique a
   regra de impedimento da seção "Arquivo-fonte do caso".
3. Identifique fatos, autores, vítimas, provas, depoimentos, folhas, capitulação possível,
   concurso, rito, reparação, laudos pendentes e testemunhas.
4. Selecione o exemplo mais aderente conforme "Base de conhecimento" e leia apenas o escolhido. Se
   nenhum for aderente, use só o template.
5. Produza a análise preliminar e confira se todas as imputações aparecem na capitulação final.
6. Leia `assets/denuncia.md` imediatamente antes de redigir.
7. Preencha o template com os dados do `md/<base>.md`, substituindo todos os placeholders por texto
   corrido, sem chaves nem marcações visíveis (salvo "NÃO CONSTA NOS AUTOS" quando cabível).
8. Faça uma verificação final de consistência entre narrativa, capitulação, concurso, rito, pedido
   de reparação, laudos e rol.

## Redação e saída

1. Salve a peça em `output/<base>-denuncia.md` (nome-base da origem + sufixo `-denuncia`), com os
   placeholders substituídos por texto corrido.
2. Se o usuário apontou um **único** caso, apresente na resposta a análise preliminar e a peça
   completa, em prosa e pronta para copiar e colar. Se o usuário indicou vários casos, **não** despeje
   análise nem peças: salve os arquivos e resuma.
3. Ao final, informe quantos casos foram processados, quantos foram ignorados (já tinham
   `-denuncia.md`) e os nomes das peças geradas; informe, por peça, o exemplo utilizado e as
   lacunas; liste todas as ocorrências de "NÃO CONSTA NOS AUTOS" e os valores de reparação
   estimados, vinculando cada pendência à respectiva peça.
4. A análise preliminar **não integra o arquivo salvo**: o `.md` contém apenas o texto da denúncia.
   Só gere outro formato (`.docx`/`.pdf`) se o usuário pedir explicitamente.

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
uv run python scripts/arquivar_versao.py output/<base>-denuncia.md
```

O script move o arquivo para `output/versoes/<nome>-AAAA-MM-DD-HHMM.md` (e não faz nada se ele ainda
não existir). Depois grave a nova versão em `output/<base>-denuncia.md`. Ajustes pontuais na mesma sessão
sobrescrevem a versão atual, sem arquivar. A idempotência considera só `output/`, nunca
`output/versoes/`.
