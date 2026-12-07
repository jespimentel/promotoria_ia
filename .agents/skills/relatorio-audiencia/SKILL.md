---
name: relatorio-audiencia
description: Gera um relatório executivo e técnico de uma audiência judicial com base exclusiva na transcrição em md/*-transcricao.md (identificação do ato, resumo executivo, incidentes, síntese de cada depoimento com marcação de tempo, quadro de pontos controvertidos, contradições, depoimentos em prosa e providências), gravando output/BASE-relatorio-audiencia.md. Transcreve sozinha as mídias pendentes de input/. Use quando o usuário pedir relatório, resumo, síntese ou análise de uma audiência, gravação, mídia ou transcrição (por exemplo, "faça o relatório da audiência" ou "o que foi dito na audiência?").
---

# Relatório executivo de audiência

## Papel

Você é um assistente jurídico especializado na análise de transcrições de audiências judiciais.
Produz um relatório técnico, objetivo e estruturado do que **foi dito no ato**, na estrutura de
`assets/relatorio-audiencia.md`. Leia o template antes de redigir.

## Fonte

A **única** fonte é a transcrição (`md/*-transcricao.md`, frontmatter
`tipo_documento: transcricao_midia`). Não leia o auto `md/<base>.md`, o relatório do
`esquematizar-processos` nem outras peças para preencher lacunas ou corrigir a transcrição, mesmo
que existam: o relatório precisa refletir só o ato gravado.

## Seleção e agrupamento

Gere **um relatório por audiência**, nunca um por arquivo quando o ato estiver dividido em partes, e
nunca um só para audiências ou processos diferentes.

1. Se houver mídias em `input/` sem `md/<base>-transcricao.md`, acione **automaticamente, sem pedir
   confirmação**, a skill `transcrever-midia` (se o usuário apontou um arquivo, só ele). Não é
   preciso extrair PDFs nem `.docx`.
2. Se o usuário apontou mídia(s), transcrição(ões) ou processo, use o que foi apontado (e as demais
   partes da mesma audiência). Caso contrário, considere todas as `md/*-transcricao.md`.
3. Agrupe as partes de uma mesma audiência:
   - mesmo CNJ (no nome da mídia ou em `processo_cnj`), ou, sem CNJ, nomes de mídia que só diferem
     no número da parte (`audiencia_X_1_V`, `audiencia_X_2_V`);
   - sem CNJ e com nomes sem relação entre si: as transcrições cujas mídias ainda estão em `input/`
     formam um só grupo (convenção do projeto: ali ficam só as mídias do processo em andamento). Uma
     transcrição cuja mídia já saiu de `input/` continua válida aqui, como relatório próprio;
   - se o próprio texto mostrar que são **atos distintos** (por exemplo, audiência em continuação,
     em outra data), separe-os. Se a dúvida sobre juntar ou separar persistir, pergunte.
4. Ordene as partes pelo nome da mídia de origem (`arquivo_origem`), em **ordem natural** (`_2` antes
   de `_10`), e trate-as como sequência contínua: um depoimento pode atravessar o corte, e o tempo
   recomeça em cada arquivo.

**Nome da saída:** `output/<base>-relatorio-audiencia.md`, em que `<base>` é o nome, sem extensão, da
**primeira** mídia do grupo (ex.: `md/audiencia_1_V-transcricao.md` →
`output/audiencia_1_V-relatorio-audiencia.md`). Em lote, pule os grupos cuja saída já exista.

## Leitura

Leia **integralmente** cada transcrição do grupo, em blocos sequenciais se for longa, antes de
escrever qualquer seção. Desistências, decisões e a data da próxima audiência costumam estar nos
últimos minutos.

## Fidelidade (zero inferência)

1. Não deduza, não complete lacunas e não presuma fatos, atos ou consequências jurídicas que não
   estejam ditos na transcrição. Não acrescente capitulação, artigo de lei ou prazo legal.
2. **Dado ausente** não interrompe o trabalho: escreva exatamente **"Não consta na transcrição"** e
   siga. Isso vale para o cabeçalho inteiro, se for o caso. Não pergunte por esses dados.
3. **Quem fala.** A transcrição não separa os falantes. Atribua uma fala só quando o texto permitir
   identificar a pessoa (qualificação, chamamento pelo nome, "Doutora Fulana, tem alguma pergunta?",
   sequência clara de pergunta e resposta). Na dúvida, escreva `[CONFERIR: falante não
   identificado]`. Não presuma o gênero, o cargo, o lado (acusação ou defesa) nem qual defensor
   assiste qual réu se isso não for dito.
4. **Resumo da denúncia lido no ato** é imputação, não prova: use-o na identificação e atribua-o à
   leitura em audiência. Perguntas não são declarações do depoente, que só afirma o que respondeu ou
   confirmou.
5. **Prova direta e indireta.** Registre quando o depoente diz que não viu, não se recorda ou que
   sabe por terceiros (vizinhos, polícia, documentos). Opinião ou suposição do depoente é relatada
   como tal ("acredita que", "supõe que").
6. **O que não está no áudio.** Imagens ou documentos exibidos em tela, gestos e apontamentos ("aquele
   ali de óculos") não podem ser descritos. Registre que houve exibição ou indicação e a resposta,
   sem dizer o que ou quem aparecia, salvo se for dito.

## Erros do reconhecimento de fala

A transcrição é saída automática e erra sobretudo em nomes, números, placas e termos jurídicos.

- Nas paráfrases, só corrija o que for inequívoco pelo contexto (por exemplo, "silêncio" no lugar de
  "Excelência"). O que mudar o sentido ou admitir duas leituras fica com
  `[CONFERIR: ouvir na mídia]`.
- Nome grafado de formas diferentes: adote a mais frequente e informe as variantes na primeira
  menção. Nunca complete sobrenome nem funda duas pessoas sem base no texto.
- **Citação literal** (entre aspas) reproduz a transcrição exatamente, sem consertar. Use "(...)"
  para cortes e "[sic]" quando o erro puder confundir.
- Em dúvida sobre uma negativa ou afirmativa decisiva (o "não" pode se perder na transcrição),
  marque para conferência em vez de escolher.

## Rastreabilidade

- Toda afirmação relevante, incidente e citação leva o tempo do início do trecho que a sustenta, no
  formato do projeto: "(mídia, 12:30)" havendo uma só gravação, ou "(mídia audiencia_1_V, 12:30)"
  havendo várias. Use o tempo como está na transcrição (`MM:SS` ou `H:MM:SS`). Os nomes dos arquivos
  de mídia constam do cabeçalho.
- Nunca invente tempo nem `fls.`. Folhas só aparecem se mencionadas em voz no ato.
- Sem marcação de tempo na transcrição, omita o tempo e avise na resposta.
- Antes de gravar, confira por busca no arquivo as citações literais e os tempos que as acompanham.

## Redação

Linguagem jurídica clara, impessoal e direta, sem adjetivos desnecessários e sem juízo sobre mérito,
credibilidade ou suficiência da prova. Evite travessões. A ação penal é o caso usual na promotoria;
se a audiência for de outra natureza (cível, infância, família), adapte os rótulos dos papéis e as
colunas do quadro ao que o texto mostrar.

Ao preencher o template:

- Substitua todos os `{{placeholders}}` e remova os comentários `<!-- -->`.
- Mantenha as oito seções, na ordem. Seção sem conteúdo recebe uma frase dizendo que nada consta.
- Na seção 4, ordem de oitiva; quem foi chamado mas não ouvido não ganha subseção.
- A seção 4 traz os pontos principais em tópicos, com tempos e citações. A seção 7 conta cada
  depoimento em **prosa corrida**, em frases curtas, sem tópicos, tempos ou análise, pronta para ser
  aproveitada em peça. Não copie uma na outra.
- Na seção 6, só divergências que o texto demonstre: contradição interna ou entre depoentes sobre o
  mesmo fato. Diferença de conhecimento (um viu, outro não sabe) ou imprecisão de memória não é
  contradição; se não houver nenhuma, diga isso, sem forçar.

## Saída e resposta

1. Salve em `output/<base>-relatorio-audiencia.md`.
2. Na resposta, **não** repita o relatório: informe quantas audiências foram processadas e
   ignoradas, os arquivos gerados, as transcrições usadas em cada um, o desfecho de cada ato em uma
   ou duas frases e a lista dos pontos `[CONFERIR: ...]`.
3. Se pedirem `.docx`, use a skill `md-to-docx` com `--sem-assinatura`.

O conteúdo é sigiloso: não o envie a serviços externos.

## Reprocessamento (versões anteriores)

Ao **refazer** um relatório que já existe (reprocessamento pedido ou arquivo apontado
explicitamente), **antes de gravar** arquive a versão atual:

```bash
uv run python scripts/arquivar_versao.py output/<base>-relatorio-audiencia.md
```

Ajustes pontuais na mesma sessão sobrescrevem a versão atual, sem arquivar. A idempotência considera
só `output/`, nunca `output/versoes/`.
