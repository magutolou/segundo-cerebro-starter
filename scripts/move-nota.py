#!/usr/bin/env python3
"""Move arquivo(s) do segundo cerebro e reescreve toda referencia a eles.

Sem --aplicar, so mostra o plano (nada e escrito). Com --aplicar: reescreve as referencias,
faz `git mv` e roda o checa-links no fim, comparando com o antes.

O que e reescrito:
- caminho em crase ou link markdown que resolve pro arquivo movido, mantendo o estilo de quem
  escreveu (relativo ao proprio arquivo, a uma base de memory/, ou so o nome);
- caminho relativo DENTRO do arquivo movido, que muda de sentido com a mudanca de pasta;
- wikilink, so quando o NOME do arquivo muda (wikilink resolve por nome, mudar de pasta nao quebra).

Onde reescreve: arquivos vivos sempre. Sessoes e decisoes antigas so com --historico (decisao D1 do
plano de migracao). log.md e raw/ nunca: sao registro da epoca.

Uso:
  python scripts/move-nota.py VELHO NOVO [--aplicar] [--historico]
  python scripts/move-nota.py --lote mapa.txt [--aplicar] [--historico]
      mapa.txt: uma linha por movimento, `velho -> novo`. Linhas com # sao comentario.
VELHO pode ser pasta: move tudo dentro dela pra NOVO, mantendo a estrutura.
"""
import os
import posixpath
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "checa_links", os.path.join(os.path.dirname(os.path.abspath(__file__)), "checa-links.py"))
cl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cl)

NUNCA_REESCREVER = ("log.md",)
NUNCA_REESCREVER_PREFIXOS = ("raw/",)


def pode_reescrever(rel, historico):
    if rel in NUNCA_REESCREVER or rel.startswith(NUNCA_REESCREVER_PREFIXOS):
        return False
    if cl.eh_historico(rel):
        return historico
    return True


def expandir(repo, velho, novo):
    """Mapa {arquivo_velho: arquivo_novo}. Pasta vira um item por arquivo."""
    velho = velho.strip().strip("/").replace("\\", "/")
    novo = novo.strip().strip("/").replace("\\", "/")
    if velho in repo.arquivos:
        return {velho: novo}
    if velho in repo.pastas:
        return {a: novo + a[len(velho):] for a in repo.arquivos if a.startswith(velho + "/")}
    raise SystemExit(f"Nao existe no repo: {velho}")


def sem_md(caminho):
    return caminho[:-3] if caminho.lower().endswith(".md") else caminho


class Pos:
    """O repo como fica DEPOIS dos movimentos, pra conferir se o caminho novo resolve certo."""

    def __init__(self, repo, mapa):
        self.arquivos = {mapa.get(a, a) for a in repo.arquivos}
        self.pastas = set()
        for a in self.arquivos:
            p = posixpath.dirname(a)
            while p:
                self.pastas.add(p)
                p = posixpath.dirname(p)
        self.por_nome = {}
        for a in self.arquivos:
            self.por_nome.setdefault(posixpath.basename(a).lower(), []).append(a)

    def resolve(self, origem, caminho):
        """Mesma ordem de tentativa do checa-links.resolve_caminho."""
        tent = [posixpath.normpath(posixpath.join(posixpath.dirname(origem), caminho))]
        tent += [(b + "/" + caminho) if b else caminho for b in cl.BASES]
        for c in tent:
            if c in self.arquivos or c in self.pastas:
                return c
        if "/" not in caminho:
            donos = self.por_nome.get(caminho.lower(), [])
            if len(donos) == 1:
                return donos[0]
        return None


def novo_caminho(pos, base, alvo_novo, origem_nova, valor_antigo):
    """Caminho novo no estilo do antigo, o mais curto que resolva pro alvo certo depois do movimento.
    Nome solto continua nome solto; caminho com base continua com a mesma base; nunca usa '../'."""
    sufixo = ""
    if "#" in valor_antigo:
        sufixo = "#" + valor_antigo.split("#", 1)[1]
    antigo = valor_antigo.split("#", 1)[0].strip()
    preferidos = []
    if "/" not in antigo:
        preferidos.append(posixpath.basename(alvo_novo))
    if base == "@rel":
        rel = posixpath.relpath(alvo_novo, posixpath.dirname(origem_nova) or ".")
        if not rel.startswith(".."):
            preferidos.append(rel)
    if base == "":
        preferidos.append(alvo_novo)  # escrito a partir da raiz: continua a partir da raiz
    elif base and not base.startswith("@") and alvo_novo.startswith(base + "/"):
        preferidos.append(alvo_novo[len(base) + 1:])
    outros = [alvo_novo[len(b) + 1:] for b in cl.BASES if b and alvo_novo.startswith(b + "/")]
    candidatos = preferidos + sorted(outros, key=len) + [alvo_novo]
    for c in candidatos:
        if pos.resolve(origem_nova, c) == alvo_novo:
            return c + sufixo
    return alvo_novo + sufixo


def planejar(repo, mapa, historico):
    """Lista de (origem, ini, fim, antigo, novo) e lista de avisos."""
    edicoes = []
    avisos = []
    pos = Pos(repo, mapa)
    nomes_novos = {}
    for v, n in mapa.items():
        nome = posixpath.basename(n).lower()
        donos = [a for a in repo.por_nome.get(nome, []) if a not in mapa]
        if donos:
            avisos.append(f"nome repetido: {n} vai dividir o nome com {', '.join(donos)}")
        if n in repo.arquivos and n not in mapa:
            avisos.append(f"destino ja existe: {n}")
        nomes_novos[v] = n
    for origem in repo.markdowns():
        origem_nova = mapa.get(origem, origem)
        movido = origem in mapa
        if not movido and not pode_reescrever(origem, historico):
            continue
        texto = repo.ler(origem)
        for tipo, ini, fim, valor in cl.iter_refs(texto):
            if tipo == "caminho":
                alvo, base = cl.resolve_caminho(repo, origem, valor)
                if alvo is None or base == "@ambiguo":
                    continue
                alvo_novo = mapa.get(alvo)
                if alvo_novo is None:
                    # pasta movida inteira: referencia a propria pasta
                    pref = [(v, n) for v, n in mapa.items() if v.startswith(alvo + "/")]
                    if alvo in repo.pastas and pref and all(
                            a in mapa for a in repo.arquivos if a.startswith(alvo + "/")):
                        v0, n0 = pref[0]
                        alvo_novo = n0[: len(n0) - (len(v0) - len(alvo))]
                    else:
                        alvo_novo = alvo
                if alvo_novo == alvo and not (movido and base == "@rel"):
                    continue
                if base == "@nome" and posixpath.basename(alvo_novo) == posixpath.basename(alvo):
                    continue  # so o nome, e o nome nao mudou
                novo = novo_caminho(pos, base, alvo_novo, origem_nova, valor)
                if novo != valor:
                    edicoes.append((origem, ini, fim, valor, novo))
            else:
                alvos = cl.resolve_wikilink(repo, valor)
                if len(alvos) != 1 or alvos[0] not in mapa:
                    continue
                antigo_alvo, novo_alvo = alvos[0], mapa[alvos[0]]
                if posixpath.basename(antigo_alvo) == posixpath.basename(novo_alvo):
                    continue  # mudou so de pasta: wikilink continua valendo
                alvo_txt = cl.alvo_do_wikilink(valor)
                resto = valor[valor.index(alvo_txt) + len(alvo_txt):]
                if "/" in alvo_txt:
                    novo_txt = sem_md(novo_alvo) if not alvo_txt.lower().endswith(".md") else novo_alvo
                else:
                    nb = posixpath.basename(novo_alvo)
                    novo_txt = nb if "." in alvo_txt else sem_md(nb)
                edicoes.append((origem, ini, fim, valor, novo_txt + resto))
    return edicoes, avisos


def aplicar(repo, mapa, edicoes):
    por_arquivo = {}
    for e in edicoes:
        por_arquivo.setdefault(e[0], []).append(e)
    for origem, lista in por_arquivo.items():
        texto = repo.ler(origem)
        for _o, ini, fim, antigo, novo in sorted(lista, key=lambda e: e[1], reverse=True):
            assert texto[ini:fim] == antigo, (origem, ini, antigo)
            texto = texto[:ini] + novo + texto[fim:]
        with open(os.path.join(repo.raiz, origem), "w", encoding="utf-8", newline="") as f:
            f.write(texto)
    # a lista de excecoes do checador e indexada pelo caminho do arquivo de origem: acompanha o movimento
    if os.path.exists(cl.ARQ_IGNORA):
        with open(cl.ARQ_IGNORA, encoding="utf-8", newline="") as f:
            linhas = f.read().split("\n")
        mudou = False
        for i, linha in enumerate(linhas):
            if "\t" in linha and not linha.startswith("#"):
                origem, valor = linha.split("\t", 1)
                if origem.strip() in mapa:
                    linhas[i] = mapa[origem.strip()] + "\t" + valor
                    mudou = True
        if mudou:
            with open(cl.ARQ_IGNORA, "w", encoding="utf-8", newline="") as f:
                f.write("\n".join(linhas))
    for v, n in sorted(mapa.items()):
        os.makedirs(os.path.dirname(os.path.join(repo.raiz, n)), exist_ok=True)
        rastreado = subprocess.run(["git", "ls-files", "--error-unmatch", v], cwd=repo.raiz,
                                   capture_output=True).returncode == 0
        if rastreado:
            subprocess.run(["git", "mv", v, n], cwd=repo.raiz, check=True)
        else:
            os.replace(os.path.join(repo.raiz, v), os.path.join(repo.raiz, n))


def contar_quebrados(repo):
    _t, achados, _a = cl.checar(repo)
    return sum(1 for a in achados if a[0] == "quebrado" and not cl.eh_historico(a[1]))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    args = sys.argv[1:]
    aplica = "--aplicar" in args
    historico = "--historico" in args
    pos = [a for a in args if not a.startswith("--")]
    repo = cl.Repo()
    mapa = {}
    if "--lote" in args:
        with open(pos[0], encoding="utf-8") as f:
            for linha in f:
                linha = linha.strip()
                if linha and not linha.startswith("#"):
                    v, n = (p.strip() for p in linha.split("->"))
                    mapa.update(expandir(repo, v, n))
    elif len(pos) == 2:
        mapa = expandir(repo, pos[0], pos[1])
    else:
        print(__doc__)
        sys.exit(2)

    edicoes, avisos = planejar(repo, mapa, historico)
    print(f"Movimentos: {len(mapa)}")
    for v, n in sorted(mapa.items()):
        print(f"  {v}  ->  {n}")
    print(f"\nReferencias a reescrever: {len(edicoes)} em {len({e[0] for e in edicoes})} arquivos")
    for origem, ini, _f, antigo, novo in edicoes:
        linha = repo.ler(origem).count("\n", 0, ini) + 1
        print(f"  {origem}:L{linha}  {antigo}  ->  {novo}")
    for a in avisos:
        print(f"\nAVISO: {a}")
    if not aplica:
        print("\n(simulacao: nada foi escrito; rode de novo com --aplicar)")
        return
    antes = contar_quebrados(repo)
    aplicar(repo, mapa, edicoes)
    depois = contar_quebrados(cl.Repo(repo.raiz))
    print(f"\nAplicado. Quebrados em arquivo vivo: antes {antes}, depois {depois}.")
    if depois > antes:
        print("PARAR: o movimento quebrou referencia. Rodar scripts/checa-links.py pra ver qual.")
        sys.exit(1)


if __name__ == "__main__":
    main()
