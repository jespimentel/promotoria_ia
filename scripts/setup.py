"""Configuração local do projeto (Mac/Linux/Windows).

Uso: uv run python scripts/setup.py

- Cria o vínculo `.claude/skills` -> `.agents/skills` (symlink em Mac/Linux; junction no Windows,
  que não exige admin nem modo desenvolvedor). Gemini e Codex leem `.agents/skills` direto.
- Verifica se ffmpeg, ffprobe e tesseract estão no PATH.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ORIGEM = RAIZ / ".agents" / "skills"
LINK = RAIZ / ".claude" / "skills"


def criar_vinculo() -> None:
    if not ORIGEM.is_dir():
        sys.exit(f"ERRO: {ORIGEM} não existe.")
    LINK.parent.mkdir(exist_ok=True)
    if LINK.is_symlink() or (os.name == "nt" and LINK.exists() and _e_junction(LINK)):
        if LINK.resolve() == ORIGEM.resolve():
            print("OK: .claude/skills já aponta para .agents/skills.")
            return
        print("Vínculo existente aponta para outro lugar; recriando.")
        _remover(LINK)
    elif LINK.exists():
        sys.exit(
            "ERRO: .claude/skills existe e não é um vínculo (talvez uma cópia ou um arquivo de "
            "texto deixado pelo git). Remova-o manualmente e rode de novo."
        )
    if os.name == "nt":
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(LINK), str(ORIGEM)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"ERRO ao criar junction: {r.stderr or r.stdout}")
    else:
        LINK.symlink_to(os.path.relpath(ORIGEM, LINK.parent), target_is_directory=True)
    print("CRIADO: .claude/skills -> .agents/skills.")


def _e_junction(p: Path) -> bool:
    return bool(getattr(p, "is_junction", lambda: False)())


def _remover(p: Path) -> None:
    if os.name == "nt":
        os.rmdir(p)  # remove só o vínculo, nunca o conteúdo
    else:
        p.unlink()


def verificar_executaveis() -> None:
    faltam = [n for n in ("ffmpeg", "ffprobe", "tesseract") if not shutil.which(n)]
    for n in ("ffmpeg", "ffprobe", "tesseract"):
        print(f"{'OK     ' if n not in faltam else 'AUSENTE'}: {n}")
    if faltam:
        print("\nInstale o que falta:")
        print("  Mac:     brew install ffmpeg tesseract tesseract-lang")
        print("  Windows: winget install Gyan.FFmpeg  e Tesseract (UB-Mannheim) com idioma 'por'")


if __name__ == "__main__":
    criar_vinculo()
    verificar_executaveis()
