#!/usr/bin/env python3
"""Gera a lista de membros dos hubs do segundo cerebro.

Hub = arquivo `<pasta>_index.md` (o texto escrito a mao explica a convencao da pasta) ou qualquer .md
com o marcador `<!-- MEMBROS:inicio pasta=SUBPASTA -->` (ex.: o hub mensal de decisoes, que lista a
subpasta `2026-08/`). O script so reescreve o trecho entre

    <!-- MEMBROS:inicio -->
    <!-- MEMBROS:fim -->

e nunca toca no texto a mao. Hub sem marcador ganha uma secao `## Membros` no fim.

Quem e membro de um hub na pasta P:
- todo .md dentro de P, recursivo, menos o proprio hub;
- subpasta que tem hub proprio entra so pelo hub dela (o filho aparece, os netos nao);
- subpasta reivindicada por outro hub com `pasta=` (as pastas mensais de decisoes) fica com ele.
Linha de membro: `- [[nome]]: resumo`. Resumo = `resumo:` ou `description:` do frontmatter, senao o
primeiro titulo `# `. Nome repetido no vault (SKILL.md) vira link com caminho: `[[skills/x/SKILL|x]]`.

Uso:
  python scripts/gera-hubs.py            regenera todos os hubs
  python scripts/gera-hubs.py --checar   so confere; sai com erro se algum hub estiver desatualizado

Em conflito de merge num hub (sessao do celular x PC): resolver rodando este script, nunca editando o
conflito a mao.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "checa_links", os.path.join(os.path.dirname(os.path.abspath(__file__)), "checa-links.py"))
cl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cl)

RE_INI = re.compile(r"<!-- MEMBROS:inicio(?: pasta=([^ ]+))? -->")
FIM = "<!-- MEMBROS:fim -->"
IGNORA_PREFIXOS = (".claude/", ".obsidian/")


def ler(repo, rel):
    return repo.ler(rel)


def resumo(repo, rel):
    texto = ler(repo, rel).replace("\r\n", "\n")
    if texto.startswith("---\n"):
        fim = texto.find("\n---", 4)
        fm = texto[4:fim] if fim > 0 else ""
        m = re.search(r"^(?:resumo|description):\s*(.*)$", fm, re.M)
        if m:
            valor = m.group(1).strip()
            if valor in (">", "|", ">-", "|-", ""):
                # bloco YAML: junta as linhas indentadas seguintes e fica com a primeira frase
                bloco = []
                for linha in fm[m.end():].split("\n")[1:]:
                    if linha.startswith((" ", "\t")):
                        bloco.append(linha.strip())
                    else:
                        break
                valor = " ".join(bloco)
                valor = re.split(r"(?<=[.!?])\s|\s—\s", valor)[0]
            valor = valor.strip().strip('"')
            if valor:
                return valor if len(valor) <= 110 else valor[:107].rstrip() + "..."
        corpo = texto[fim + 4:] if fim > 0 else texto
    else:
        corpo = texto
    m = re.search(r"^# (.+)$", corpo, re.M)
    r = m.group(1).strip() if m else ""
    return r if len(r) <= 110 else r[:107].rstrip() + "..."


def hubs_do_repo(repo):
    """{caminho_do_hub: pasta_que_ele_lista}"""
    hubs = {}
    for rel in repo.markdowns():
        if rel.startswith(IGNORA_PREFIXOS):
            continue
        pasta = os.path.dirname(rel)
        if os.path.basename(rel).endswith("_index.md"):
            hubs[rel] = pasta
        else:
            m = RE_INI.search(ler(repo, rel))
            if m and m.group(1):
                hubs[rel] = (pasta + "/" + m.group(1)).strip("/")
    return hubs


def membros(repo, hub, pasta, hubs):
    donos = {p: h for h, p in hubs.items()}  # pasta -> hub que a lista
    nomes_visiveis = repo.por_nome_sem_ext
    saida = []
    filhos = set()
    for rel in repo.markdowns():
        if rel == hub or rel.startswith(IGNORA_PREFIXOS):
            continue
        if not (rel.startswith(pasta + "/") if pasta else True):
            continue
        # sobe da pasta do arquivo ate a pasta do hub procurando subpasta com dono proprio
        d = os.path.dirname(rel)
        dono_sub = None
        while d and d != pasta and len(d) > len(pasta):
            if d in donos and donos[d] != hub:
                dono_sub = (d, donos[d])
            d = os.path.dirname(d)
        if dono_sub:
            sub, h = dono_sub
            # o filho aparece pelo hub dele, se o hub mora dentro da subpasta (pasta-mae ve o _index)
            if os.path.dirname(h) == sub or os.path.dirname(h).startswith(sub):
                filhos.add(h)
            continue
        saida.append(rel)
    alvo = sorted(set(saida) | {f for f in filhos if f != hub})
    linhas = []
    for rel in alvo:
        nome = os.path.basename(rel)[:-3]
        if len(nomes_visiveis.get(nome.lower(), [])) > 1:
            rotulo = os.path.basename(os.path.dirname(rel))
            link = f"[[{rel[:-3]}|{rotulo}]]"
        else:
            link = f"[[{nome}]]"
        r = resumo(repo, rel)
        linhas.append(f"- {link}: {r}" if r else f"- {link}")
    return linhas


def aplica(repo, hub, linhas, escrever):
    bruto = ler(repo, hub)
    nl = "\r\n" if "\r\n" in bruto else "\n"
    texto = bruto.replace("\r\n", "\n")
    m = RE_INI.search(texto)
    bloco = "\n".join(linhas)
    if m and FIM in texto[m.end():]:
        fim = texto.index(FIM, m.end())
        novo = texto[:m.end()] + "\n" + bloco + ("\n" if bloco else "") + texto[fim:]
    else:
        novo = (texto.rstrip("\n") + "\n\n## Membros\n\n> Lista gerada por `scripts/gera-hubs.py`. Não editar à mão.\n\n"
                "<!-- MEMBROS:inicio -->\n" + bloco + ("\n" if bloco else "") + FIM + "\n")
    if novo != texto:
        if escrever:
            with open(os.path.join(repo.raiz, hub), "w", encoding="utf-8", newline="") as f:
                f.write(novo.replace("\n", nl))
        return True
    return False


def rodar(escrever=True):
    repo = cl.Repo()
    hubs = hubs_do_repo(repo)
    mudados = []
    for hub, pasta in sorted(hubs.items()):
        if aplica(repo, hub, membros(repo, hub, pasta, hubs), escrever):
            mudados.append(hub)
    return hubs, mudados


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    checar = "--checar" in sys.argv
    hubs, mudados = rodar(escrever=not checar)
    if checar:
        if mudados:
            print(f"Hubs desatualizados ({len(mudados)}): rodar python scripts/gera-hubs.py")
            for h in mudados:
                print(f"  {h}")
            sys.exit(1)
        print(f"{len(hubs)} hubs em dia.")
    else:
        print(f"{len(hubs)} hubs, {len(mudados)} atualizados.")
        for h in mudados:
            print(f"  {h}")


if __name__ == "__main__":
    main()
