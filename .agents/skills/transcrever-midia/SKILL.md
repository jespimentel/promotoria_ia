---
name: transcrever-midia
description: Transcreve localmente arquivos de áudio e vídeo de input/ (como MP3, MP4, ASF, WAV, M4A, WMA, MOV e MKV) para Markdown com sufixo -transcricao em md/, extraindo o áudio com FFmpeg e reconhecendo a fala com faster-whisper. Use ao transcrever gravações ou preparar a prova oral para análise conjunta com os autos, sem enviar o conteúdo a serviços externos.
---

# Transcrição local de mídia

Converta cada mídia em uma transcrição Markdown com marcação de tempo. O fluxo normal é
`input/<base>.<extensão>` → `md/<base>-transcricao.md`. O sufixo é obrigatório para que uma mídia
e um PDF com o mesmo nome-base coexistam (`input/123.pdf` → `md/123.md`; `input/123.mp4` →
`md/123-transcricao.md`).

## Execução

Na raiz do projeto, execute:

```bash
uv run python .agents/skills/transcrever-midia/scripts/transcrever_midia.py
```

Sem argumentos, o script processa todas as mídias reconhecidas em `input/` que ainda não tenham
`md/<base>-transcricao.md`. Para arquivos apontados explicitamente, passe seus caminhos; nesse
caso, a transcrição correspondente pode ser refeita. Use `--force` somente quando o usuário pedir
o reprocessamento de todo o lote.

O padrão usa o modelo `medium`, idioma português, CPU e quantização `int8`: funciona igual em Mac
(inclusive Apple Silicon) e Windows, sem GPU e sem instalar nada além do ambiente `uv`. O `medium`
erra menos em nomes próprios, números e termos jurídicos que o `small`, o que importa porque a
transcrição alimenta peças. Ele usa uns 2 GB de RAM (cabe folgado em 16 GB), mas é mais lento.
Medido em um Mac M1 (CPU, `int8`, trecho de 2 minutos de audiência): `small` 6,3 vezes o tempo real,
`medium` 2,2 vezes e `turbo` 2,3 vezes; ou seja, 2h30 de áudio levam uns 25 minutos no `small` e
uns 70 minutos no `medium`. Rode em segundo plano em audiências longas. Em Windows a duração
depende do processador.

Na primeira execução com cada modelo, os pesos são baixados uma vez para o cache local da máquina
(uns 1,5 GB no `medium`); em outra máquina, o download se repete. Para impedir qualquer download,
use `--local-files-only`. Ajustes comuns:

```bash
# Mais rápido, com menor precisão (rascunho ou áudio limpo)
uv run python .agents/skills/transcrever-midia/scripts/transcrever_midia.py --model small

# Alternativa ao medium (large-v3-turbo): na CPU não é mais rápido que o medium (medido no M1);
# vale experimentar com placa NVIDIA, onde é bem mais rápido. Tem granularidade de trechos mais fina
uv run python .agents/skills/transcrever-midia/scripts/transcrever_midia.py --model turbo

# Ignorar silêncios (ganha tempo e reduz trechos inventados em silêncio)
uv run python .agents/skills/transcrever-midia/scripts/transcrever_midia.py --vad-filter

# Windows ou Linux com placa NVIDIA (CUDA 12 e cuDNN instalados; não se aplica a Mac)
uv run python .agents/skills/transcrever-midia/scripts/transcrever_midia.py --device cuda --compute-type float16

# Detectar o idioma automaticamente
uv run python .agents/skills/transcrever-midia/scripts/transcrever_midia.py --language auto
```

Qualquer que seja o modelo, **nomes de pessoas e lugares, números e termos técnicos devem ser
conferidos na mídia** antes de entrar numa peça: modelos diferentes divergem em cerca de 12% das
palavras no mesmo trecho, e os erros se concentram justamente nesses itens.

Em Mac não há aceleração por GPU neste fluxo (o `faster-whisper` usa só a CPU); o ganho de
velocidade vem de modelo menor e de `--vad-filter`. O modelo `large-v3` não é recomendado sem GPU
NVIDIA.

Antes da primeira execução, verifique o ambiente:

```bash
uv run python .agents/skills/transcrever-midia/scripts/transcrever_midia.py --check-deps
```

## Privacidade e dependências

- O FFmpeg extrai uma faixa PCM mono de 16 kHz em uma pasta temporária local.
- O `faster-whisper` faz a inferência local. O áudio e a transcrição não são enviados a uma API.
- Na primeira utilização de um modelo, seus pesos são baixados da Hugging Face. Depois disso,
  `--local-files-only` impede qualquer tentativa de download e exige que o modelo já esteja em cache.
- O script requer os executáveis `ffmpeg` e `ffprobe` no `PATH` e a dependência Python
  `faster-whisper`, declarada no `pyproject.toml`.

Não envie a mídia, trechos de áudio, transcrições ou metadados a serviços externos. Se a
transcrição local falhar, relate a falha e preserve o arquivo original.

## Saída e rastreabilidade

Cada saída contém `tipo_documento: transcricao_midia`, o `processo_cnj` extraído do nome da mídia
quando disponível, metadados da origem e um trecho por linha, iniciado pelo tempo em que ele começa
na mídia, no formato compacto `[MM:SS]` (`[H:MM:SS]` a partir de 1 hora). O tempo serve de
localizador para **citar e conferir** o trecho na mídia (equivale, para a prova oral, ao que a folha
é para os autos); não é folha (`fls.`). Transcrições antigas podem trazer o formato longo
`[HH:MM:SS.mmm → HH:MM:SS.mmm]`; o início do intervalo tem o mesmo uso. O texto é a saída literal do reconhecedor: não resuma, corrija,
complete ou interprete o conteúdo durante a extração.

Como `input/` e `md/` são planos, duas mídias com o mesmo nome-base (por exemplo, `reuniao.mp3` e
`reuniao.mp4`) colidem em `md/reuniao-transcricao.md`. O script detecta a colisão e não escolhe
uma origem silenciosamente. O MD de um PDF nunca é destino desta skill.

## Várias gravações e várias audiências

Uma audiência pode estar em várias mídias (partes) e um processo pode ter mais de uma audiência.
O fluxo do projeto é: deixar em `input/` **só as mídias do processo em andamento**, com **nomes que
indicam a ordem de gravação** (por exemplo `audiencia_1_V.mp4`, `audiencia_2_V.mp4`). A skill
transcreve cada mídia separadamente (`md/<base>-transcricao.md`, com a marcação de tempo
recomeçando em cada arquivo), e as skills de peça as leem em **ordem natural de nome**, como
sequência contínua, associando-as ao auto conforme "Transcrições: associação e ordem" do
`AGENTS.md`.

O número CNJ no nome da mídia é **opcional**, mas torna a associação inequívoca mesmo com vários
processos em `md/` (por exemplo, `1502524-61.2024.8.26.0599-audiencia-1.mp4`). Sem CNJ, a mídia só
é associada enquanto permanecer em `input/`. A transcrição é fonte complementar e nunca deve ser
tratada como auto independente.

Ao final, informe quantas mídias foram processadas, ignoradas e falharam, além dos Markdown
gerados. Uma falha em um arquivo não deve impedir o restante do lote.
