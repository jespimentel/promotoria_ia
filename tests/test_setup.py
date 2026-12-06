from __future__ import annotations

import contextlib
import importlib.util
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).parents[1] / "scripts/setup.py"
SPEC = importlib.util.spec_from_file_location("setup_projeto", SCRIPT)
assert SPEC and SPEC.loader
MODULO = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULO
SPEC.loader.exec_module(MODULO)


def escrever(caminho: Path, texto: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(texto, encoding="utf-8")


@unittest.skipIf(os.name == "nt", "o teste cria symlink; no Windows o setup usa junction")
class TesteSetup(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        raiz = Path(self._tmp.name)
        self.origem = raiz / ".agents" / "skills"
        self.link = raiz / ".claude" / "skills"
        (self.origem / "denuncia" / "references").mkdir(parents=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def rodar(self) -> str:
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            MODULO.criar_vinculo(self.link, self.origem)
        return saida.getvalue()

    def test_cria_vinculo_e_e_idempotente(self) -> None:
        self.rodar()
        self.assertTrue(self.link.is_symlink())
        self.assertEqual(self.link.resolve(), self.origem.resolve())
        self.assertIn("já aponta", self.rodar())

    def test_migra_estrutura_antiga_sem_perder_nada(self) -> None:
        antiga = self.link
        escrever(antiga / "denuncia" / "exemplos" / "peca nova.md", "nova")
        escrever(antiga / "denuncia" / "exemplos" / "igual.md", "mesmo texto")
        escrever(antiga / "denuncia" / "exemplos" / "conflito.md", "versão antiga")
        escrever(antiga / "denuncia" / "exemplos" / ".gitkeep", "")
        escrever(antiga / "alegacoes-finais" / "exemplos" / "af.md", "af")
        escrever(antiga / "denuncia" / "SKILL.md", "skill antiga")
        destino = self.origem / "denuncia" / "references"
        escrever(destino / "igual.md", "mesmo texto")
        escrever(destino / "conflito.md", "versão nova")

        saida = self.rodar()

        self.assertEqual((destino / "peca nova.md").read_text(encoding="utf-8"), "nova")
        self.assertEqual(
            (self.origem / "alegacoes-finais" / "references" / "af.md").read_text(encoding="utf-8"),
            "af",
        )
        self.assertEqual((destino / "conflito.md").read_text(encoding="utf-8"), "versão nova")
        self.assertFalse((destino / ".gitkeep").exists())
        self.assertIn("CONFLITO", saida)
        self.assertTrue(self.link.is_symlink())

        backups = list(self.link.parent.glob("skills-antigo-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(
            (backups[0] / "denuncia" / "exemplos" / "conflito.md").read_text(encoding="utf-8"),
            "versão antiga",
        )
        self.assertTrue((backups[0] / "denuncia" / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
