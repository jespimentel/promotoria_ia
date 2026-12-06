#!/usr/bin/env python3
"""Monta/atualiza indice.md a partir das entradas redigidas.
Uso: uv run python montar_indice.py <pasta_exemplos> <pasta_entradas>
<pasta_exemplos> e a pasta com as pecas .md (normalmente .agents/skills/denuncia/references).
O indice fica em <pasta_exemplos>/indice.md, com cabecalhos '### <nome>.md'.
Cada entrada: <pasta_entradas>/<nome do arquivo sem extensao>.txt com o resumo.
"""
import re, sys
from pathlib import Path

CAB = ('# Índice das denúncias\n\n'
       'Cada entrada traz o nome exato do arquivo em `references/` e um resumo padronizado: '
       'sujeitos; conduta nuclear com dados objetivos; contexto da descoberta e situação prisional; '
       'enquadramento. Leia aqui os resumos e abra apenas a peça escolhida.\n')

RESERVADO = 'indice.md'

def chave(nome):
    nome = nome.strip()
    return nome[:-5] + '.md' if nome.lower().endswith('.docx') else nome

def ler_blocos(path):
    blocos = {}
    texto = path.read_text(encoding='utf-8')
    for m in re.finditer(r'^### (.+?)\n(.*?)(?=^### |\Z)', texto, re.M | re.S):
        blocos[chave(m.group(1))] = m.group(2).strip()
    return blocos

def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    dest, ent = Path(sys.argv[1]), Path(sys.argv[2])
    if not dest.is_dir() or not ent.is_dir():
        sys.exit('Pasta de exemplos ou de entradas inexistente.')
    refdir = dest
    idx = refdir / RESERVADO
    blocos = {}
    if idx.exists():
        blocos = ler_blocos(idx)
    for f in ent.glob('*.txt'):
        blocos[f.stem + '.md'] = f.read_text(encoding='utf-8').strip()
    refs = {p.name for p in refdir.glob('*.md') if p.name != RESERVADO}
    faltando = sorted(refs - blocos.keys())
    orfaos = sorted(blocos.keys() - refs)
    corpo = '\n\n'.join(f'### {k}\n{v}' for k, v in sorted(blocos.items()) if k in refs)
    idx.write_text(CAB + '\n' + corpo + '\n', encoding='utf-8')
    print(f'{idx} com {len([k for k in blocos if k in refs])} entradas')
    for k in faltando:
        print('SEM RESUMO:', k)
    for k in orfaos:
        print('RESUMO SEM PECA (descartado):', k)

if __name__ == '__main__':
    main()
