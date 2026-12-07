"""Converte artefatos Markdown de output/ em .docx editável, usando assets/template.docx.

Uso (a partir da raiz do repositório):
    uv run python .agents/skills/md-to-docx/scripts/md_para_docx.py [arquivos.md ...]
        [--refazer] [--quebra-hr] [--sem-assinatura] [--saida PASTA]

- Sem arquivos: converte todo `output/*.md` (nível de cima) que ainda não tenha `.docx`.
- Com arquivos: converte os indicados (nome-base espelhado: output/X.md -> output/X.docx).
- Um .docx existente nunca é sobrescrito às cegas: sem `--refazer` é pulado; com `--refazer` a
  versão anterior vai para output/versoes/ (scripts/arquivar_versao.py), pois o usuário pode
  tê-la editado.

Formatação: o estilo do template (Arial 12, 1,5 entre linhas, recuo de 1,25 cm na primeira linha,
12 pt depois do parágrafo, citação com recuo) vale para o corpo; este script apenas escolhe o
estilo de cada bloco e aplica justificado.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

RAIZ = Path(__file__).resolve().parents[4]
TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "template.docx"
SAIDA = RAIZ / "output"

RE_TITULO = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
RE_HR = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
RE_ITEM = re.compile(r"^(\s*)([-*+])\s+(.*)$")
RE_TABELA_SEP = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
RE_INLINE = re.compile(
    r"(\*\*\*(.+?)\*\*\*|\*\*(.+?)\*\*|(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])"
    r"|(?<![\w_])_(?!\s)(.+?)(?<!\s)_(?![\w_])|`([^`]+)`|\[([^\]]+)\]\(([^)]+)\))"
)
RE_DATA_PROTOCOLO = re.compile(r"data do protocolo", re.I)


# ----------------------------------------------------------------------------- inline

def adicionar_inline(par, texto: str, negrito=False, italico=False, tamanho=None):
    """Adiciona ao parágrafo o texto com **negrito**, *itálico*, `código` e [link](url)."""
    pos = 0
    for m in RE_INLINE.finditer(texto):
        if m.start() > pos:
            _run(par, texto[pos:m.start()], negrito, italico, tamanho)
        if m.group(2):
            _run(par, m.group(2), True, True, tamanho)
        elif m.group(3):
            adicionar_inline(par, m.group(3), True, italico, tamanho)
        elif m.group(4):
            adicionar_inline(par, m.group(4), negrito, True, tamanho)
        elif m.group(5):
            adicionar_inline(par, m.group(5), negrito, True, tamanho)
        elif m.group(6):
            _run(par, m.group(6), negrito, italico, tamanho)
        else:
            rotulo, url = m.group(7), m.group(8)
            _run(par, rotulo if rotulo == url else f"{rotulo} ({url})", negrito, italico, tamanho)
        pos = m.end()
    if pos < len(texto):
        _run(par, texto[pos:], negrito, italico, tamanho)


def _run(par, texto, negrito, italico, tamanho):
    r = par.add_run(texto)
    if negrito:
        r.bold = True
    if italico:
        r.italic = True
    if tamanho:
        r.font.size = tamanho
    return r


def texto_puro(md: str) -> str:
    return RE_INLINE.sub(lambda m: next(g for g in m.groups()[1:] if g), md)


# ----------------------------------------------------------------------------- blocos

def ler_blocos(md: str):
    """Quebra o Markdown em blocos: (tipo, dados)."""
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    linhas = md.replace("\r\n", "\n").split("\n")
    if linhas and linhas[0].strip() == "---":  # frontmatter
        for i in range(1, min(len(linhas), 40)):
            if linhas[i].strip() == "---":
                linhas = linhas[i + 1:]
                break
    blocos, i, n = [], 0, len(linhas)
    while i < n:
        linha = linhas[i]
        if not linha.strip():
            i += 1
        elif (m := RE_TITULO.match(linha)):
            blocos.append(("titulo", (len(m.group(1)), m.group(2))))
            i += 1
        elif RE_HR.match(linha):
            blocos.append(("hr", None))
            i += 1
        elif linha.lstrip().startswith(">"):
            paragrafos, atual = [], []
            while i < n and linhas[i].lstrip().startswith(">"):
                t = re.sub(r"^\s*>\s?", "", linhas[i]).strip()
                if t:
                    atual.append(t)
                elif atual:
                    paragrafos.append(" ".join(atual))
                    atual = []
                i += 1
            if atual:
                paragrafos.append(" ".join(atual))
            blocos.append(("citacao", paragrafos))
        elif linha.lstrip().startswith("|") and i + 1 < n and RE_TABELA_SEP.match(linhas[i + 1]):
            tabela = []
            while i < n and linhas[i].lstrip().startswith("|"):
                if not RE_TABELA_SEP.match(linhas[i]):
                    tabela.append([c.strip() for c in linhas[i].strip().strip("|").split("|")])
                i += 1
            blocos.append(("tabela", tabela))
        elif (m := RE_ITEM.match(linha)):
            nivel = len(m.group(1).replace("\t", "    ")) // 2
            partes = [m.group(3)]
            i += 1
            while i < n and linhas[i].strip() and not RE_ITEM.match(linhas[i]) \
                    and not RE_TITULO.match(linhas[i]) and not linhas[i].lstrip().startswith((">", "|")):
                partes.append(linhas[i].strip())
                i += 1
            blocos.append(("item", (nivel, " ".join(partes))))
        else:
            partes = []
            while i < n and linhas[i].strip() and not RE_TITULO.match(linhas[i]) \
                    and not RE_HR.match(linhas[i]) and not RE_ITEM.match(linhas[i]) \
                    and not linhas[i].lstrip().startswith(">") \
                    and not (linhas[i].lstrip().startswith("|") and i + 1 < n
                             and RE_TABELA_SEP.match(linhas[i + 1])):
                partes.append(linhas[i].rstrip())
                i += 1
            blocos.append(("par", partes))
    return blocos


def separar_assinatura(blocos):
    """Se o fecho for 'Cidade, data do protocolo.' + 'Promotor de Justiça', retira-o do corpo.

    Devolve (blocos_sem_fecho, tem_fecho_do_template). O fecho do template (data e assinatura)
    substitui o do Markdown. Fechos com outra data permanecem no corpo e o do template é removido.
    """
    folhas = [b for b in blocos if b[0] != "hr"]
    if len(folhas) >= 2 and folhas[-1][0] == "par" and folhas[-2][0] == "par":
        ultimo = " ".join(folhas[-1][1]).strip()
        penultimo = " ".join(folhas[-2][1]).strip()
        if re.fullmatch(r"(?:\*\*)?promotor(?:a)? de justiça(?:\*\*)?", ultimo, re.I) \
                and RE_DATA_PROTOCOLO.search(penultimo):
            idx = len(blocos) - 1 - [b for b in reversed(blocos)].index(folhas[-2])
            return blocos[:idx], True
    return blocos, False


# ----------------------------------------------------------------------------- docx

def formatar(par, recuo=None, alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY, sem_recuo=False,
             manter_com_proximo=False):
    if alinhamento is not None:
        par.alignment = alinhamento
    if sem_recuo:
        par.paragraph_format.first_line_indent = Cm(0)
    if recuo is not None:
        par.paragraph_format.left_indent = recuo
    if manter_com_proximo:
        par.paragraph_format.keep_with_next = True
    return par


def eh_maiuscula(txt: str) -> bool:
    letras = [c for c in txt if c.isalpha()]
    return len(letras) >= 3 and all(c.isupper() for c in letras)


def sem_recuo_por_conteudo(txt: str) -> bool:
    t = txt.strip()
    return bool(
        re.match(r"(Autos\s+n|Processo\s+n|EXCELENT|MM\.|Meritíssimo|Egrégio|Colenda|Douto)", t, re.I)
        or (t.endswith(":") and len(t) < 60)
        or eh_maiuscula(t)
    )


def fim_do_cabecalho(blocos) -> int:
    """Índice do vocativo ('MM. Juiz:'), a partir do qual há recuo; 0 se não houver vocativo no início."""
    for i, (tipo, dados) in enumerate(blocos[:15]):
        if tipo == "par" and re.match(r"(MM\.|Meritíssim)", texto_puro(dados[0].strip()), re.I):
            return i
    return 0


def escrever_bloco(doc, ancora, bloco, quebra_hr, cabecalho=False, vocativo=False):
    """Insere o bloco antes de `ancora` (parágrafo do template) ou no fim se for None."""
    tipo, dados = bloco

    def novo(estilo=None):
        par = doc.add_paragraph(style=estilo)
        if ancora is not None:
            ancora._p.addprevious(par._p)
        return par

    if tipo == "hr":
        if quebra_hr:
            par = novo()
            par.add_run().add_break(WD_BREAK.PAGE)
            par.paragraph_format.first_line_indent = Cm(0)
            par.paragraph_format.space_after = Pt(0)
        return

    if tipo == "titulo":
        nivel, txt = dados
        par = novo()
        adicionar_inline(par, txt, negrito=True)
        formatar(par, alinhamento=WD_ALIGN_PARAGRAPH.CENTER if nivel == 1 else WD_ALIGN_PARAGRAPH.LEFT,
                 sem_recuo=True, manter_com_proximo=True)
        return

    if tipo == "citacao":
        for txt in dados:
            par = novo("Quote")
            adicionar_inline(par, txt)
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return

    if tipo == "item":
        nivel, txt = dados
        par = novo()
        pf = par.paragraph_format
        pf.left_indent = Cm(1.25 + 0.75 * nivel + 0.5)
        pf.first_line_indent = Cm(-0.5)
        pf.space_after = Pt(6)
        par.add_run("• ")
        adicionar_inline(par, txt)
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return

    if tipo == "tabela":
        escrever_tabela(doc, ancora, dados)
        return

    # parágrafo
    partes = [p.strip() for p in dados]
    curto = len(partes) > 1 and all(len(texto_puro(p)) <= 90 for p in partes)
    txt_junto = " ".join(partes)
    plano = texto_puro(txt_junto)

    if (RE_DATA_PROTOCOLO.search(plano) or re.search(r", \d{1,2}º? de \w+ de \d{4}\.?$", plano)) \
            and len(plano) < 60:
        par = novo()
        adicionar_inline(par, txt_junto)
        formatar(par, alinhamento=WD_ALIGN_PARAGRAPH.RIGHT, sem_recuo=True)
        return
    if re.fullmatch(r"promotor(?:a)? de justiça", plano, re.I):
        par = novo()
        adicionar_inline(par, txt_junto)
        formatar(par, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, sem_recuo=True)
        return
    if curto:  # bloco de linhas curtas (cabeçalho/endereçamento): quebras de linha, sem recuo
        par = novo()
        for k, p in enumerate(partes):
            adicionar_inline(par, p)
            if k < len(partes) - 1:
                par.add_run().add_break()
        formatar(par, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, sem_recuo=True)
        return
    par = novo()
    adicionar_inline(par, txt_junto, negrito=eh_maiuscula(plano) and len(plano) <= 60)
    if eh_maiuscula(plano) and len(plano) <= 60:  # título solto, ex.: RAZÕES DE APELAÇÃO
        formatar(par, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, sem_recuo=True, manter_com_proximo=True)
    elif cabecalho or (sem_recuo_por_conteudo(plano) and not vocativo):  # cabeçalho: antes do vocativo
        formatar(par, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, sem_recuo=True)
    else:
        formatar(par)


def escrever_tabela(doc, ancora, linhas):
    if not linhas:
        return
    colunas = max(len(l) for l in linhas)
    tabela = doc.add_table(rows=len(linhas), cols=colunas)
    tbl_pr = tabela._tbl.tblPr
    bordas = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{lado}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:color"), "808080")
        bordas.append(b)
    tbl_pr.append(bordas)
    for r, linha in enumerate(linhas):
        for c in range(colunas):
            celula = tabela.cell(r, c)
            par = celula.paragraphs[0]
            adicionar_inline(par, linha[c] if c < len(linha) else "", negrito=(r == 0), tamanho=Pt(10))
            pf = par.paragraph_format
            pf.first_line_indent = Cm(0)
            pf.space_after = Pt(0)
            pf.line_spacing = 1.0
    if ancora is not None:
        ancora._p.addprevious(tabela._tbl)
    # parágrafo vazio depois da tabela, para não colar no texto seguinte
    sep = doc.add_paragraph()
    sep.paragraph_format.space_after = Pt(0)
    if ancora is not None:
        ancora._p.addprevious(sep._p)


def montar(md: str, quebra_hr: bool, assinatura: bool) -> Document:
    doc = Document(str(TEMPLATE))
    blocos = ler_blocos(md)
    corpo, fecho_template = separar_assinatura(blocos) if assinatura else (blocos, False)

    paragrafos = list(doc.paragraphs)
    idx_data = next((i for i, p in enumerate(paragrafos) if RE_DATA_PROTOCOLO.search(p.text)), None)
    if idx_data is None:
        sys.exit("ERRO: o template deve ter o parágrafo 'Cidade, data do protocolo.' do fecho.")
    for p in paragrafos[:idx_data]:  # corpo de exemplo do template
        p._p.getparent().remove(p._p)
    ancora = paragrafos[idx_data]
    if not fecho_template:  # sem fecho do template: remove data e assinatura de exemplo
        for p in paragrafos[idx_data:]:
            p._p.getparent().remove(p._p)
        ancora = None
    inicio_texto = fim_do_cabecalho(corpo)
    for i, bloco in enumerate(corpo):
        escrever_bloco(doc, ancora, bloco, quebra_hr, cabecalho=i < inicio_texto,
                       vocativo=inicio_texto > 0 and i == inicio_texto)
    return doc


# ----------------------------------------------------------------------------- CLI

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("arquivos", nargs="*", type=Path, help="Markdowns de output/ (padrão: todos)")
    ap.add_argument("--refazer", action="store_true",
                    help="Reconverte mesmo que o .docx exista (arquiva o anterior em output/versoes/)")
    ap.add_argument("--quebra-hr", action="store_true",
                    help="Trata '---' como quebra de página (útil em apelação: interposição | razões)")
    ap.add_argument("--sem-assinatura", action="store_true",
                    help="Não aplica o fecho do template (data e assinatura do Promotor)")
    args = ap.parse_args()

    if not TEMPLATE.is_file():
        sys.exit(f"ERRO: template não encontrado: {TEMPLATE}")
    origens = args.arquivos or sorted(SAIDA.glob("*.md"))
    if not origens:
        print("Nenhum .md em output/.")
        return 0

    feitos, pulados = [], []
    sys.path.insert(0, str(RAIZ / "scripts"))
    from arquivar_versao import arquivar

    for origem in origens:
        origem = origem if origem.is_absolute() else Path.cwd() / origem
        if not origem.is_file():
            print(f"AUSENTE: {origem}")
            continue
        destino = origem.with_suffix(".docx")
        if destino.exists() and not args.refazer:
            pulados.append(destino.name)
            continue
        if destino.exists():
            arquivar(destino)
        doc = montar(origem.read_text(encoding="utf-8"), args.quebra_hr, not args.sem_assinatura)
        doc.save(str(destino))
        feitos.append(destino.name)
        print(f"GERADO {destino.name}")

    print(f"\nConvertidos: {len(feitos)} | ignorados (já tinham .docx): {len(pulados)}")
    for nome in pulados:
        print(f"  ignorado: {nome}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
