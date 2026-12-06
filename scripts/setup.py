"""Configuração local do projeto (Mac/Linux/Windows).

Uso: uv run python scripts/setup.py

Rode ao instalar e depois de cada `git pull` (pode ser repetido sem risco).

- Cria o vínculo `.claude/skills` -> `.agents/skills` (symlink em Mac/Linux; junction no Windows,
  que não exige admin nem modo desenvolvedor). Gemini e Codex leem `.agents/skills` direto.
- Migra, uma única vez, a estrutura antiga: se `.claude/skills` for uma pasta comum (versões
  anteriores do projeto), copia as peças de modelo sigilosas de `.claude/skills/<skill>/exemplos/`
  para `.agents/skills/<skill>/references/`, renomeia a pasta antiga para um backup
  (`.claude/skills-antigo-AAAA-MM-DD-HHMM`) e só então cria o vínculo. Nada é apagado.
- Verifica se ffmpeg, ffprobe e tesseract estão no PATH.
"""

import filecmp
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ORIGEM = RAIZ / ".agents" / "skills"
LINK = RAIZ / ".claude" / "skills"

# Nomes das pastas de material sigiloso na estrutura antiga (exemplos/) e na atual (references/).
PASTAS_SIGILOSAS = ("exemplos", "references")
IGNORAR = {".gitkeep", ".DS_Store"}


def migrar_estrutura_antiga(antiga: Path, origem: Path) -> Path:
    """Copia os modelos sigilosos de `antiga` para `origem` e renomeia `antiga` para um backup.

    Nunca sobrescreve: arquivo igual já existente no destino é pulado; arquivo diferente com o
    mesmo nome fica só no backup e é listado como conflito. Devolve o caminho do backup.
    """
    copiados, iguais, conflitos = [], [], []
    for pasta in sorted(p for p in antiga.glob("*/*") if p.is_dir() and p.name in PASTAS_SIGILOSAS):
        skill = pasta.parent.name
        destino_base = origem / skill / "references"
        for arq in sorted(p for p in pasta.rglob("*") if p.is_file() and p.name not in IGNORAR):
            destino = destino_base / arq.relative_to(pasta)
            rotulo = f"{skill}/{arq.relative_to(pasta)}"
            if destino.exists():
                (iguais if filecmp.cmp(arq, destino, shallow=False) else conflitos).append(rotulo)
                continue
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(arq, destino)
            copiados.append(rotulo)

    carimbo = datetime.now().strftime("%Y-%m-%d-%H%M")
    backup = antiga.with_name(f"{antiga.name}-antigo-{carimbo}")
    n = 2
    while backup.exists():
        backup = antiga.with_name(f"{antiga.name}-antigo-{carimbo}-{n}")
        n += 1
    antiga.rename(backup)

    print("MIGRAÇÃO da estrutura antiga (.claude/skills era uma pasta comum):")
    print(f"  copiados para .agents/skills/<skill>/references/: {len(copiados)}")
    for r in copiados:
        print(f"    + {r}")
    if iguais:
        print(f"  já existiam iguais no destino (pulados): {len(iguais)}")
    if conflitos:
        print(f"  CONFLITO, mesmo nome com conteúdo diferente (NÃO copiados): {len(conflitos)}")
        for r in conflitos:
            print(f"    ! {r}")
        print("    Compare-os à mão: a versão antiga está no backup abaixo.")
    print(f"  pasta antiga preservada em: {backup.relative_to(antiga.parent.parent)}")
    print("  Confira as skills e os references/ e, depois, apague esse backup.")
    return backup


def criar_vinculo(link: Path = LINK, origem: Path = ORIGEM) -> None:
    if not origem.is_dir():
        sys.exit(f"ERRO: {origem} não existe.")
    link.parent.mkdir(exist_ok=True)
    if link.is_symlink() or (os.name == "nt" and link.exists() and _e_junction(link)):
        if link.resolve() == origem.resolve():
            print("OK: .claude/skills já aponta para .agents/skills.")
            return
        print("Vínculo existente aponta para outro lugar; recriando.")
        _remover(link)
    elif link.is_dir():
        migrar_estrutura_antiga(link, origem)
    elif link.exists():
        sys.exit(
            "ERRO: .claude/skills existe e não é pasta nem vínculo (talvez um arquivo de texto "
            "deixado pelo git). Remova-o manualmente e rode de novo."
        )
    if os.name == "nt":
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(origem)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"ERRO ao criar junction: {r.stderr or r.stdout}")
    else:
        link.symlink_to(os.path.relpath(origem, link.parent), target_is_directory=True)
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
