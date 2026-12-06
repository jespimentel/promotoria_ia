"""Arquiva a versão anterior de um artefato de output/ antes de refazê-lo.

Uso: uv run python scripts/arquivar_versao.py output/<arquivo>.md [outro.md ...]

Move cada arquivo para output/versoes/<nome>-AAAA-MM-DD-HHMM.<ext>, preservando-o. Se o arquivo
não existir, não faz nada (primeira geração). Só aceita arquivos diretamente em output/ (nível
de cima), nunca em subpastas. Funciona em Mac, Linux e Windows.
"""

import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "output"
VERSOES = SAIDA / "versoes"


def arquivar(caminho: Path) -> Path | None:
    alvo = (Path.cwd() / caminho).resolve() if not caminho.is_absolute() else caminho.resolve()
    if alvo.parent != SAIDA.resolve():
        sys.exit(f"ERRO: {caminho} não está diretamente em output/. Nada foi movido.")
    if not alvo.is_file():
        print(f"SEM VERSÃO ANTERIOR {caminho.name}: nada a arquivar.")
        return None
    VERSOES.mkdir(exist_ok=True)
    carimbo = datetime.now().strftime("%Y-%m-%d-%H%M")
    destino = VERSOES / f"{alvo.stem}-{carimbo}{alvo.suffix}"
    n = 2
    while destino.exists():  # duas rodadas no mesmo minuto
        destino = VERSOES / f"{alvo.stem}-{carimbo}-{n}{alvo.suffix}"
        n += 1
    alvo.replace(destino)
    print(f"ARQUIVADO {alvo.name} -> output/versoes/{destino.name}")
    return destino


def main() -> int:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for arg in sys.argv[1:]:
        arquivar(Path(arg))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
