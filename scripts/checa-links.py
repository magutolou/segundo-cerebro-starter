#!/usr/bin/env python3
"""Verificador de links do segundo cerebro.

Varre todo .md versionado (git ls-files, mais os novos ainda nao versionados) e reporta referencias
que nao resolvem:

- wikilink [[alvo]], [[alvo#secao]], [[alvo|apelido]], ![[img.png]]: resolve pelo nome do arquivo,
  como o Obsidian. Mais de um alvo com o mesmo nome = ambiguo.
- caminho em crase (`projeto/x.md`) ou link markdown [texto](caminho): resolve relativo ao proprio
  arquivo, a raiz e as bases de memory/ e wiki/. Caminho sem barra resolve pelo nome do arquivo.

Cada referencia que nao resolve cai numa categoria:
- QUEBRADO: aponta pra dentro do repo (wikilink, ou caminho cuja primeira pasta existe no repo) e o
  alvo nao existe. So quebrado em arquivo VIVO faz o script sair com erro.
- NOME SOLTO: nome de arquivo sem pasta que nao existe em lugar nenhum do repo. Aviso: pode ser
  arquivo de fora (Downloads, outro repo) ou nota que sumiu.
- EXTERNO: URL sem esquema (exemplo.com.br/...) ou caminho cuja primeira pasta nao existe no repo
  (outro repositorio). Informativo.

Excecoes aceitas (exemplo em documentacao, referencia a memoria do Claude, arquivo futuro planejado)
ficam em scripts/checa-links-ignora.txt, uma por linha: `arquivo<TAB>valor`.

Arquivos HISTORICOS (sessoes, log.md, raw/, decisoes, posts) sao contados a parte: registram o
estado da epoca e nao fazem o script falhar.

Uso:
  python scripts/checa-links.py             resumo + quebrados em arquivo vivo
  python scripts/checa-links.py --soltos    lista tambem os nomes soltos em arquivo vivo
  python scripts/checa-links.py --externos  lista tambem os externos em arquivo vivo
  python scripts/checa-links.py --ambiguos  lista os wikilinks ambiguos
  python scripts/checa-links.py --todos     tudo, inclusive o historico

Importavel: o move-nota.py usa Repo, resolve_caminho, resolve_wikilink e iter_refs daqui.
"""
import importlib.util
import os
import re
import subprocess
import sys
from collections import defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ_IGNORA = os.path.join(RAIZ, "scripts", "checa-links-ignora.txt")

# Bases tentadas, em ordem, para caminho relativo escrito em prosa ("projeto/x.md" mora em
# memory/projects/, "decisoes/2026-08.md" mora em memory/context/).
BASES = ["", "memory", "memory/projects", "memory/context", "wiki"]

EXTENSOES = ("md", "csv", "pdf", "py", "sh", "html", "json", "png", "jpg", "jpeg", "txt", "zip")

HISTORICO_PREFIXOS = ("memory/sessions/", "raw/", "memory/context/decisoes/", "memory/posts/",
                      "memory/archives/", "skills/_arquivo/")
HISTORICO_ARQUIVOS = ("log.md",)

RE_FENCE = re.compile(r"^\s*(```|~~~)")
RE_WIKI = re.compile(r"(!?)\[\[([^\[\]]+?)\]\]")
RE_CRASE = re.compile(r"`([^`\n]+?)`")
RE_MDLINK = re.compile(r"\]\(([^)\s]+?)\)")
RE_CAMINHO = re.compile(r"^[\w./{}\-]+\.(?:%s)$" % "|".join(EXTENSOES), re.IGNORECASE)
# Placeholder de template: {slug}, YYYY-MM, X.md, ... (nao e caminho real)
RE_PLACEHOLDER = re.compile(r"[{}*]|YYYY|\bMM\b|\bDD\b|\.\.\.|(^|/)[A-Z]\.md$|/X$|-novo")


def carregar_ignora():
    ignora = set()
    if os.path.exists(ARQ_IGNORA):
        with open(ARQ_IGNORA, encoding="utf-8") as f:
            for linha in f:
                linha = linha.rstrip("\r\n")
                if linha and not linha.startswith("#") and "\t" in linha:
                    origem, valor = linha.split("\t", 1)
                    ignora.add((origem.strip(), valor.strip()))
    return ignora


def eh_historico(rel):
    return rel in HISTORICO_ARQUIVOS or rel.startswith(HISTORICO_PREFIXOS)


def _git_lista(raiz, *args):
    saida = subprocess.run(
        ["git", "-c", "core.quotepath=off", "ls-files", *args],
        cwd=raiz, capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout
    return [l.strip() for l in saida.splitlines() if l.strip()]


class Repo:
    def __init__(self, raiz=RAIZ):
        self.raiz = raiz
        self.arquivos = set()
        for rel in _git_lista(raiz) + _git_lista(raiz, "--others", "--exclude-standard"):
            if os.path.exists(os.path.join(raiz, rel)):
                self.arquivos.add(rel)
        self.pastas = set()
        for a in self.arquivos:
            p = os.path.dirname(a)
            while p:
                self.pastas.add(p)
                p = os.path.dirname(p)
        self.nomes_pasta = {os.path.basename(p).lower() for p in self.pastas}
        self.por_nome = defaultdict(list)          # "x.md" -> [caminhos]
        self.por_nome_sem_ext = defaultdict(list)  # "x" -> [caminhos .md], so o que o Obsidian ve
        for a in self.arquivos:
            nome = os.path.basename(a)
            self.por_nome[nome.lower()].append(a)
            # o Obsidian nao indexa pasta oculta (.claude/, .obsidian/): wikilink nunca resolve pra la
            oculto = any(parte.startswith(".") for parte in a.split("/")[:-1])
            if nome.lower().endswith(".md") and not oculto:
                self.por_nome_sem_ext[nome[:-3].lower()].append(a)

    def markdowns(self):
        return sorted(a for a in self.arquivos if a.lower().endswith(".md"))

    def ler(self, rel):
        with open(os.path.join(self.raiz, rel), encoding="utf-8", errors="replace", newline="") as f:
            return f.read()


def alvo_do_wikilink(valor):
    """Tira #secao e |apelido: so o nome/caminho do alvo."""
    return valor.split("|", 1)[0].split("#", 1)[0].strip()


def resolve_wikilink(repo, valor):
    """Devolve lista de caminhos que o wikilink pode apontar ([] = quebrado)."""
    alvo = alvo_do_wikilink(valor).replace("\\", "/")
    if not alvo:
        return ["(ancora local)"]
    if "/" in alvo:
        for cand in (alvo, alvo + ".md"):
            if cand in repo.arquivos:
                return [cand]
        nome = os.path.basename(alvo)
    else:
        nome = alvo
    if "." in nome and nome.lower() in repo.por_nome:
        return repo.por_nome[nome.lower()]
    return repo.por_nome_sem_ext.get(nome.lower(), [])


def _normaliza(caminho):
    caminho = caminho.split("#", 1)[0].strip().replace("\\", "/")
    while caminho.startswith("./"):
        caminho = caminho[2:]
    return caminho.rstrip("/")


def resolve_caminho(repo, origem, caminho):
    """Devolve (alvo, base) ou (None, None). base: '@rel', '@nome' ou o prefixo de BASES usado."""
    caminho = _normaliza(caminho)
    if not caminho:
        return None, None
    if "/" not in caminho:
        donos = repo.por_nome.get(caminho.lower(), [])
        if len(donos) > 1:
            # nome solto repetido em varias pastas ("_index.md", "SKILL.md") e mencao generica,
            # nao link: nunca resolver pra um arquivo especifico (nem o da propria pasta)
            return sorted(donos)[0], "@ambiguo"
    dir_origem = os.path.dirname(origem)
    tentativas = [("@rel", os.path.normpath(os.path.join(dir_origem, caminho)).replace("\\", "/"))]
    for b in BASES:
        tentativas.append((b, (b + "/" + caminho) if b else caminho))
    for base, cand in tentativas:
        if cand in repo.arquivos or cand in repo.pastas:
            return cand, base
    if "/" not in caminho:
        alvos = repo.por_nome.get(caminho.lower(), [])
        if len(alvos) == 1:
            return alvos[0], "@nome"
        if len(alvos) > 1:
            # nome repetido em varias pastas (SKILL.md, _index.md): existe, mas sem alvo unico.
            # O move-nota.py nao reescreve referencia com essa base.
            return sorted(alvos)[0], "@ambiguo"
    return None, None


def categoria_nao_resolvido(repo, tipo, valor):
    """quebrado | nome-solto | externo, para referencia que nao resolveu."""
    if tipo == "wiki":
        return "quebrado"
    v = _normaliza(valor)
    if "/" not in v:
        return "nome-solto"
    primeira = v.split("/", 1)[0]
    if primeira == "..":
        return "quebrado"
    if "." in primeira:
        return "externo"  # dominio: exemplo.com.br/...
    if primeira.lower() in repo.nomes_pasta:
        return "quebrado"
    return "externo"


def iter_refs(texto):
    """Gera (tipo, inicio, fim, valor) para cada referencia fora de bloco de codigo cercado.
    inicio/fim delimitam so o valor (o caminho, ou o miolo do wikilink), pra permitir reescrita."""
    pos = 0
    dentro_fence = False
    for linha in texto.splitlines(keepends=True):
        if RE_FENCE.match(linha):
            dentro_fence = not dentro_fence
        elif not dentro_fence:
            # wikilink dentro de crase e exemplo, nao link (o Obsidian tambem nao renderiza)
            spans = [(m.start(), m.end()) for m in RE_CRASE.finditer(linha)]
            for m in RE_WIKI.finditer(linha):
                if any(a <= m.start() < b for a, b in spans):
                    continue
                yield ("wiki", pos + m.start(2), pos + m.end(2), m.group(2))
            for m in RE_CRASE.finditer(linha):
                v = m.group(1).strip()
                if RE_CAMINHO.match(v) and not RE_PLACEHOLDER.search(v):
                    yield ("caminho", pos + m.start(1), pos + m.end(1), m.group(1))
            for m in RE_MDLINK.finditer(linha):
                v = m.group(1)
                if "://" in v or v.startswith(("#", "mailto:")):
                    continue
                if RE_CAMINHO.match(v.split("#", 1)[0]) and not RE_PLACEHOLDER.search(v):
                    yield ("caminho", pos + m.start(1), pos + m.end(1), m.group(1))
        pos += len(linha)


def checar(repo, ignora=None, usados=None):
    """Devolve (total, achados, ambiguos). achados: (categoria, origem, linha, tipo, valor).
    Se `usados` (set) for passado, recebe as excecoes do ignora que casaram com alguma referencia."""
    ignora = carregar_ignora() if ignora is None else ignora
    achados = []
    ambiguos = []
    total = 0
    for origem in repo.markdowns():
        texto = repo.ler(origem)
        for tipo, ini, _fim, valor in iter_refs(texto):
            total += 1
            if (origem, valor.strip()) in ignora:
                if usados is not None:
                    usados.add((origem, valor.strip()))
                continue
            linha = texto.count("\n", 0, ini) + 1
            if tipo == "wiki":
                alvos = resolve_wikilink(repo, valor)
                if len(alvos) > 1:
                    ambiguos.append((origem, linha, valor, alvos))
                if alvos:
                    continue
            else:
                alvo, _ = resolve_caminho(repo, origem, valor)
                if alvo is not None:
                    continue
            achados.append((categoria_nao_resolvido(repo, tipo, valor), origem, linha, tipo, valor))
    return total, achados, ambiguos


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    args = set(sys.argv[1:])
    repo = Repo()
    ignora = carregar_ignora()
    usados = set()
    total, achados, ambiguos = checar(repo, ignora, usados)
    sobrando = sorted(ignora - usados)

    def grupo(cat, hist):
        return [a[1:] for a in achados if a[0] == cat and eh_historico(a[1]) == hist]

    def listar(titulo, itens):
        if not itens:
            return
        print(f"\n== {titulo} ==")
        atual = None
        for origem, linha, tipo, valor in itens:
            if origem != atual:
                print(f"\n  {origem}")
                atual = origem
            print(f"    L{linha:<5} {tipo:<8} {valor}")

    vivos = grupo("quebrado", False)
    print(f"Referencias verificadas: {total}")
    print(f"{'':28}{'vivo':>6}{'historico':>11}")
    for cat in ("quebrado", "nome-solto", "externo"):
        print(f"  {cat:<26}{len(grupo(cat, False)):>6}{len(grupo(cat, True)):>11}")
    print(f"  {'wikilink ambiguo':<26}{len(ambiguos):>6}")
    if sobrando:
        print(f"\nExcecoes sem uso em checa-links-ignora.txt (apagar): {len(sobrando)}")
        for origem, valor in sobrando:
            print(f"  {origem}\t{valor}")

    # hub com lista de membros desatualizada (informativo: corrige rodando scripts/gera-hubs.py)
    try:
        spec = importlib.util.spec_from_file_location(
            "gera_hubs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gera-hubs.py"))
        gh = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gh)
        _hubs, desatualizados = gh.rodar(escrever=False)
        print(f"  {'hub desatualizado':<26}{len(desatualizados):>6}"
              + ("   -> rodar python scripts/gera-hubs.py" if desatualizados else ""))
    except FileNotFoundError:
        pass

    listar("Quebrado (vivo)", vivos)
    if args & {"--soltos", "--todos"}:
        listar("Nome solto (vivo)", grupo("nome-solto", False))
    if args & {"--externos", "--todos"}:
        listar("Externo (vivo)", grupo("externo", False))
    if "--todos" in args:
        listar("Quebrado (historico)", grupo("quebrado", True))
        listar("Nome solto (historico)", grupo("nome-solto", True))
    if args & {"--ambiguos", "--todos"} and ambiguos:
        print("\n== Wikilink ambiguo ==")
        for origem, linha, valor, alvos in ambiguos:
            print(f"  {origem}:L{linha}  [[{valor}]] -> {', '.join(sorted(alvos))}")
    sys.exit(1 if vivos else 0)


if __name__ == "__main__":
    main()
