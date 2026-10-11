# Migracao do segundo cerebro: formato antigo (v1) -> v2

> **Para o Claude que esta lendo isto:** o usuario tem um segundo cerebro no formato antigo do
> `segundo-cerebro-starter` e mandou este arquivo pra voce fazer a reforma. Execute o roteiro abaixo
> **dentro do repo dele**, fase por fase. Ele nao e tecnico: explique em uma ou duas frases o que cada
> fase faz, mostre o resultado e peca OK antes de seguir. **Nada do conteudo dele e apagado**; a
> migracao muda estrutura, nao reescreve o que ele escreveu.

## Como reconhecer o formato antigo

O repo tem `_index.md` dentro das pastas, `memory/context/decisoes/AAAA-MM.md` (um arquivo por mes) e
`pendencias.md` com secao "Resolvidas". Se ja existirem `projects_index.md` e `scripts/checa-links.py`,
ele ja esta na v2: avise e pare.

## O que muda (explique isto pra ele antes de comecar)

1. **Hubs com nome proprio:** `_index.md` vira `<pasta>_index.md` (`projects_index.md`...), com a lista
   de arquivos da pasta gerada por script. No Obsidian, cada hub aparece com nome no graph.
2. **Uma decisao por arquivo** em `decisoes/AAAA-MM/AAAA-MM-DD-slug.md`, com hub do mes.
3. **Pendencia e ponteiro:** uma linha + `[[link]]` pro projeto; contexto longo vai pro projeto;
   resolvida sai do arquivo (sem secao de resolvidas).
4. **`memory/archives/`** pra projeto encerrado. Nada e apagado.
5. **Scripts** que checam links quebrados, geram os hubs e movem arquivo consertando os links.
6. **Regras novas** no `CLAUDE.md` e nas skills (hora vinda do `date`, nota cita nota por wikilink etc.).

---

## Fase 0 — Ponto de restauracao

1. `git status`. Se houver mudanca nao commitada, commitar antes (`git add -A && git commit -m "pre-migracao: estado atual"`), com OK dele.
2. Criar a tag: `git tag pre-migracao-v2`. Se tiver remoto, `git push origin pre-migracao-v2`.
3. Explicar: se algo der errado, `git reset --hard pre-migracao-v2` volta tudo (so com OK explicito dele).
4. Baixar a v2 numa pasta temporaria, **fora** do repo dele:
   ```bash
   git clone --depth 1 https://github.com/magutolou/segundo-cerebro-starter.git "<pasta-temporaria>/starter-v2"
   ```
   Daqui em diante, `$V2` = essa pasta.

Precisa de Python 3 instalado (`python --version`). Se nao tiver, ajudar a instalar antes de seguir.

## Fase 1 — Scripts

1. Copiar de `$V2/scripts/` pro `scripts/` dele: `checa-links.py`, `gera-hubs.py`, `move-nota.py`,
   `check-sync.sh`, `checa-links-ignora.txt` (este so se ele nao tiver um; o conteudo e de exemplo do
   starter, limpe as linhas que nao se aplicam).
2. Se ele usa Claude Code, copiar `$V2/.claude/settings.json` (hook de inicio de sessao). Se ja existir
   um `settings.json`, **mesclar** o bloco `hooks`, nao sobrescrever.
3. Rodar `python scripts/checa-links.py --soltos --ambiguos` e guardar o numero de quebrados como
   linha de base (o repo antigo pode ja ter link quebrado; isso nao e culpa da migracao).
4. Commit: `migracao v2: scripts de links, hubs e move`.

## Fase 2 — Hubs `<pasta>_index.md`

1. Listar todos os `_index.md`: `git ls-files | grep '/_index.md$'`.
2. Montar o mapa `velho -> novo` usando o nome da pasta (`memory/projects/_index.md -> memory/projects/projects_index.md`).
   Se dois hubs ficariam com o mesmo nome, prefixar a pasta-mae (`raw/livros` e `wiki/livros` ->
   `raw-livros_index.md`, `wiki-livros_index.md`). Mostrar o mapa pra ele.
3. Rodar o `move-nota.py` com o mapa (ver `python scripts/move-nota.py --help`): primeiro **sem**
   `--aplicar` (simulacao, mostrar), depois com `--aplicar --historico`.
4. `python scripts/gera-hubs.py` (cada hub ganha a secao `## Membros` gerada).
5. No `index.md` da raiz, linha no topo linkando os hubs de topo:
   `Hubs de topo: [[wiki_index]] · [[memory_index]] · [[raw_index]] · [[skills_index]] · [[scripts_index]]`
6. `python scripts/checa-links.py`: quebrados em arquivo vivo nao podem ter aumentado. Commit.

## Fase 3 — Decisoes em arquivo proprio

1. Copiar `$V2/memory/context/decisoes/decisoes_index.md` por cima do hub da pasta (o texto antigo
   descrevia o formato mensal), mantendo a secao `## Membros`.
2. Renomear cada mes `decisoes/AAAA-MM.md` -> `decisoes/decisoes-AAAA-MM.md` pelo `move-nota.py --aplicar --historico`.
3. Para cada mes, dividir pelo cabecalho `## [AAAA-MM-DD] Titulo` em
   `decisoes/AAAA-MM/AAAA-MM-DD-slug.md` (slug do titulo, sem acento, kebab-case, ate ~55 caracteres).
   Frontmatter do template do `decisoes_index.md`, **sem `status`** (marcar tudo como vigente seria
   inventar). Corpo **copiado sem edicao**.
4. **Conferir integridade por script:** juntar os corpos dos arquivos novos de um mes tem que
   reproduzir o texto do mes velho. Mostrar o resultado.
5. O arquivo do mes vira hub: titulo + uma linha explicando + marcador de membros com `pasta=AAAA-MM`
   (formato: ver o docstring do `scripts/gera-hubs.py`). Rodar `gera-hubs.py`.
6. Referencia antiga "decisoes/AAAA-MM.md [data]" em arquivo vivo vira `[[AAAA-MM-DD-slug]]` quando a
   data identifica uma decisao so; senao aponta pro hub do mes.
7. `checa-links.py` e commit.

## Fase 4 — Pendencias como ponteiro (a que mais exige cuidado, fazer com ele)

1. Pra cada pendencia com mais de uma ou duas linhas de contexto: conferir se o arquivo do projeto
   **ja tem** aquele contexto. Se tem, so apaga da pendencia. Se nao, **move** pro projeto (secao
   certa, sem reescrever).
2. Reduzir a pendencia ao formato:
   `- [ ] **[DD/MM] O que fazer, curto.** Detalhe minimo numa linha. [[projeto]]`
3. Itens `[x]` e a secao "Resolvidas": confirmar com ele que acabaram e **remover** (o registro fica
   no git). Antes, checar se escondem acao residual ("conferir X depois"); se sim, vira pendencia nova.
4. Um bloco por vez, mostrando o diff antes de seguir. Nada apagado sem destino conferido.
5. Copiar o cabecalho explicativo do `$V2/memory/context/pendencias.md` pro topo. Commit.

## Fase 5 — Archives

1. Criar `memory/archives/` com `$V2/memory/archives/archives_index.md`.
2. Perguntar, um por um, quais projetos encerraram (nao vao receber trabalho novo; pausado com data de
   retomada **nao** arquiva).
3. Mover pelo `move-nota.py --aplicar --historico` pra `memory/archives/`, mantendo subpasta se for
   cluster. Quem tem frontmatter ganha `status: arquivado` e `arquivado: AAAA-MM-DD`.
4. No `projects_index.md`, trocar a tabela "Concluidos" por uma secao "Arquivados" apontando pra
   `memory/archives/` (como em `$V2/memory/projects/projects_index.md`).
5. `gera-hubs.py`, `checa-links.py`, commit.

## Fase 6 — CLAUDE.md e skills

**CLAUDE.md:** usar `$V2/CLAUDE.md` como base estrutural, mas **preservar o que e dele**: §1 (quem
ele e), §8 (stack) e qualquer regra que ele tenha acrescentado. Na pratica: trocar §2, §3, §4 (Lint),
§5 (regras 1 e 8 a 11 novas), §7, e subir a versao pra 2.0. Mostrar o diff.

**Skills** (`setup`, `cerebro`, `ingest`, `flush`, `skillify`, `audit`):
- Comparar a skill dele com a versao original do starter antigo (`git log` do repo dele mostra se ele
  editou; na duvida, `diff` contra `$V2`).
- **Nao editada por ele:** substituir pela de `$V2/skills/`.
- **Editada por ele:** aplicar as mudancas da v2 por cima, mantendo as personalizacoes. Mostrar o diff.
- Skills que ele criou e nao existem no starter: so trocar referencia a `_index.md` pelo hub novo e
  `decisoes/AAAA-MM.md` pelo formato novo, se houver.
- Atualizar `README.md`/`SETUP.md` dele so se ele ainda usa; senao, deixar.

**Skills em `.claude/skills/` (fazer nesta fase, junto com as outras skills).** Neste formato a
skill de verdade mora em `skills/{nome}/SKILL.md`, e o atalho `/nome` e um arquivo de uma linha em
`.claude/commands/{nome}.md` com o texto: "Leia o arquivo `skills/{nome}/SKILL.md` e execute o roteiro
descrito nele integralmente." A pasta `.claude/skills/` nao faz parte do formato; skill ali
geralmente foi criada pelo Claude sem passar pelo `/skillify`, e copia nos dois lugares acaba
divergindo. Para cada skill em `.claude/skills/`:
1. Se ja existe uma com o mesmo nome em `skills/`, comparar as duas e mostrar a diferenca antes de
   mexer. Fica a versao mais completa, ou as duas juntas se cada uma tiver algo que a outra nao tem.
2. Se nao existe, mover pra `skills/{nome}/SKILL.md`, criar o atalho em `.claude/commands/` e
   adicionar a entrada em `skills/skills_index.md`.
3. So depois do OK dele, apagar a copia em `.claude/skills/` e rodar `python scripts/gera-hubs.py` e
   `python scripts/checa-links.py`.

`checa-links.py` com zero quebrado novo, `gera-hubs.py --checar` em dia, commit.

## Fase 7 — Fechar

1. `git tag migracao-v2` e push (com remoto).
2. Apagar a pasta temporaria `$V2`.
3. Registrar a migracao: sessao do dia em `memory/sessions/`, entrada no `log.md` (hora via
   `date '+%Y-%m-%d %H:%M'`) e uma decisao em `memory/context/decisoes/AAAA-MM/` ("migracao pro
   formato v2").
4. Resumo pra ele: o que mudou, quantos arquivos moveram, como desfazer (`git revert` dos commits ou a
   tag `pre-migracao-v2`), e que a partir de agora mover arquivo e sempre pedindo ao Claude (que usa o
   `move-nota.py`), nunca arrastando na mao.

## Regras durante toda a migracao

- **Uma fase por vez**, cada uma terminada com commit. Nao deixar fase pela metade.
- **Nunca reescrever conteudo dele**: mover, dividir e linkar sim; resumir ou "melhorar" texto, nao.
- **Arquivo so muda de lugar pelo `move-nota.py`**, nunca `git mv` solto ou arrastando.
- **Nunca editar por Bash arquivo com barra invertida** e **nunca `comando arquivo > arquivo`**
  (CLAUDE.md v2, regras 9 e 10).
- Na duvida sobre o que e dele e o que e template, perguntar.
