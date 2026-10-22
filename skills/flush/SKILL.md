---
name: flush
description: >
  Flush de fim de sessao do segundo cerebro — captura tudo que aconteceu e persiste.
  Percorre memory/ (operacional) e wiki/ (conhecimento), garantindo que nada se perde.
  Sempre rodar antes de fechar sessao.
  Ativar SOMENTE via /flush explicito. Sem triggers em linguagem natural (PT ou EN).
---

# /flush

Flush completo de fim de sessao. Captura o contexto da conversa e persiste no segundo cerebro.

---

## Passo 1 — Revisar a sessao (sem output)

**Data de hoje: ver `CLAUDE.md` §5.8** (regra canonica — `currentDate`, data do trabalho x data do flush, sessao longa).

**Escopo: esta conversa apenas.** O /flush captura o que aconteceu aqui,
nao o estado geral do cerebro. Sessoes de outras janelas/ferramentas nao
salvas ficam de fora — mencionar no output final quais sao conhecidas
("Ficou fora: [sessao X]"), mas nao tentar reconstrui-las.

### Reconciliacao com o repo (todo flush, sem excecao)

Antes de escrever qualquer coisa, descobrir **o que desta conversa ja esta no repo**. Conversa
duplicada (fork), janelas paralelas, flush atrasado, segundo flush na mesma conversa e sessao que
sofreu clear sao todos casos dessa mesma pergunta. Por isso ela roda **sempre**: o protocolo nao pode
depender de o agente perceber em qual caso esta. Sem nada disso, o custo e ler 1 ou 2 arquivos.

1. **Janela:** do dia mais antigo de trabalho visivel na conversa ate hoje.
2. **Varrer:**
   - arquivos de sessao de todos os dias da janela, lidos inteiros;
   - `grep -rn "flush:" memory/sessions/` nos meses da janela (marcadores, ver item 4);
   - `git log --all --since=<primeiro dia> --name-only -- memory/ wiki/ log.md` (o `--all` pega
     branch de sessao mobile/web ainda nao mergeada);
   - `git status`.
3. **Classificar cada item antes de escrever**, por fato (decisao, numero, arquivo), nunca por
   parecenca de texto:
   - **ja esta:** nao repetir; so referenciar onde esta, se precisar;
   - **esta com outro valor:** conflito. Registrar qual vale e a evidencia;
   - **nao esta:** registrar.
   Na duvida, **registrar** com "ver tambem bloco X". Duplicata se corrige depois; item descartado
   por engano some sem rastro.
4. **Marcador de cobertura.** Todo bloco de sessao escrito pelo flush termina com:
   ```
   <!-- flush: cobre=DD/MM-DD/MM ultimo="<trecho literal>" -->
   ```
   `ultimo`: 5 a 10 palavras **literais** da ultima mensagem **do usuario** coberta pelo bloco. Ao
   varrer, se esse trecho existe na minha conversa, tudo ate ali ja esta coberto e so registro o que
   vem depois.
5. **Conflito sobre o que aconteceu no mundo** (o que foi enviado, pago, submetido): procurar
   evidencia primeiro. Sem evidencia, perguntar **o fato** ao usuario.
6. **Janelas paralelas editando os mesmos arquivos:** um flush so, na janela principal, depois que a
   outra terminar. Dois flushes seguidos fariam o primeiro commitar o trabalho do segundo.

### O que revisar

Revisar mentalmente TUDO que aconteceu:

**Operacional (memory/):**
- Decisoes tomadas
- Pendencias criadas ou resolvidas
- Pessoas mencionadas (novas ou com role atualizado)
- Projetos com status alterado (inclusive encerrados, que vao pra `memory/archives/`)
- Deadlines novos ou concluidos

**Conhecimento (wiki/):**
- Sources ingeridas (papers, podcasts, artigos lidos)
- Conceitos novos mencionados que merecem pagina propria
- Entidades novas
- Sinteses/analises produzidas que valem persistir

**Estrutural:**
- Skills criadas, editadas
- Schema (CLAUDE.md) alterado

---

## Passo 2 — Atualizar arquivos

### Decisao: memory/ vs wiki/

Se a informacao tem prazo de validade (pendencia de hoje, decisao deste mes) -> `memory/`.
Se serve daqui a 2 anos (conceito, perfil estrategico de pessoa) -> `wiki/`.
Pode ir nos dois (pessoa vai em `memory/context/people.md` operacional E `wiki/entities/` conceitual).

### Checklist de atualizacao

Para cada categoria, verificar se houve mudanca na sessao:

- [ ] `memory/context/pendencias.md` — novas pendencias? resolvidas?
  **Pendencia e ponteiro, nao caderno.** Formato:
  `- [ ] **[DD/MM] O que fazer, curto.** Detalhe minimo numa linha. [[projeto]]`
  Contexto, historico, raciocinio e subtarefas vao no arquivo do projeto (ou numa decisao), e a
  pendencia aponta pra la. Pendencia **resolvida sai do arquivo neste flush**, sem `[x]` e sem
  secao de resolvidas: o registro fica no bloco da sessao e no git. Antes de apagar, conferir se
  ela escondia uma acao residual ("conferir X depois"); se sim, essa vira pendencia propria.
- [ ] `memory/context/deadlines.md` — novos prazos? cumpridos?
- [ ] `memory/context/people.md` — pessoa nova? role mudou?
- [ ] `memory/context/decisoes/` — decisao importante? **Uma decisao por arquivo** em
  `decisoes/AAAA-MM/AAAA-MM-DD-slug.md` (template e regras em `decisoes/decisoes_index.md`). O hub do
  mes `decisoes-AAAA-MM.md` lista as decisoes; criar o hub e a pasta no primeiro dia do mes (o
  `gera-hubs.py` preenche a lista). Se a decisao substitui outra, atualizar o frontmatter das duas
  (`substitui` / `substituida_por` / `status`); o corpo da velha nao muda.
- [ ] `memory/projects/{slug}.md` — projeto mudou de status? Encerrou? -> `memory/archives/`
  pelo `move-nota.py --historico` (regras em `memory/archives/archives_index.md`).
- [ ] `memory/projects/projects_index.md` — tabela consistente?
- [ ] `memory/context/business-context.md` — cache ainda reflete a realidade?
- [ ] `wiki/sources/` — fonte ingerida?
- [ ] `wiki/concepts/` — conceito novo ou atualizado?
- [ ] `wiki/entities/` — entidade nova ou atualizada?
- [ ] `wiki/synthesis/` — analise nova?

---

## Passo 3 — Criar/atualizar sessao do dia

Escrever em `memory/sessions/YYYY-MM/YYYY-MM-DD.md` (subpasta do mes; criar `YYYY-MM/` se for o 1o dia do mes):

```markdown
# Sessao — YYYY-MM-DD

## O que foi feito
- [lista]

## Decisoes
- [se houver, omitir secao senao]

## Atualizacoes na wiki
- [ingests, novas paginas — omitir secao se nenhuma]

## Em aberto
- [pendente para proxima sessao]

<!-- flush: cobre=DD/MM-DD/MM ultimo="<trecho literal>" -->
```

O marcador da ultima linha e obrigatorio em todo bloco (Passo 1, Reconciliacao, item 4).

Se arquivo ja existir (segunda sessao do dia), **adicionar** secao `## Sessao HH:MM` no fim.
**Exceção:** se o arquivo do dia for da **mesma sessao em curso** (ex.: escrito a mao no
meio da sessao, antes do flush), **mesclar/enriquecer no lugar** em vez de anexar um novo
bloco `## Sessao HH:MM` — nao fragmentar uma sessao continua em duas.

**Se ja houver bloco com horario POSTERIOR ao desta sessao** (outra sessao deu flush antes),
inserir em ordem cronologica em vez de no fim. Inserir nao viola o append-only: nada e sobrescrito.

**Bloco de outra sessao do mesmo dia se le por duas razoes:** posicionamento e, mais importante,
**conferir se algum fato registrado la contradiz o que esta sessao assumiu.** Se houver, corrigir os
arquivos desta sessao antes de escrever o bloco. Flush atrasado faz essa checagem em todos os dias
entre a data do trabalho e hoje, nao so no dia.

---

## Passo 4 — Atualizar log.md

**Hora: rodar `date '+%Y-%m-%d %H:%M'` numa chamada propria antes de escrever**, e usar a hora
que ele devolve, nunca de cabeca (`CLAUDE.md` §5.8). Vale tambem pro `## Sessao HH:MM` do Passo 3.
A data continua sendo a do trabalho.

Append no `log.md` da raiz (por Edit ou `>>`, nunca `cmd log.md > log.md`, §5.11):

```markdown
## [YYYY-MM-DD HH:MM] session | [resumo em 1 linha]

[2-3 linhas opcionais com highlights]
```

Se a sessao incluiu ingest, adicionar entrada separada:

```markdown
## [YYYY-MM-DD HH:MM] ingest | [titulo da source]

[1 linha — quais paginas foram afetadas]
```

**Se esta sessao ja escreveu no `log.md` antes do flush**, enriquecer a entrada existente no lugar,
nao anexar uma segunda. **Flush atrasado continua append-only:** a entrada vai no fim, com a data do
trabalho no cabecalho e o texto dizendo que e flush atrasado. Nao inserir no meio.

---

## Passo 5 — Atualizar index.md (se houve mudanca em wiki/)

Se criou ou alterou pagina em `wiki/`:
- Adicionar/atualizar entrada na secao correta
- Atualizar contadores
- Bumpar timestamp

---

## Passo 6 — Verificacao rapida

Checar que nada ficou inconsistente:
- `projects_index.md` reflete os arquivos?
- `log.md` teve append?
- `pendencias.md` esta atualizado e so com ponteiros?

**Rodar `python scripts/gera-hubs.py` e depois `python scripts/checa-links.py`.** O primeiro atualiza
a lista de membros dos hubs (arquivo novo, decisao nova, sessao nova entram sozinhos). Zero quebrado
em arquivo vivo antes de commitar. Se a sessao introduziu um quebrado, corrigir; se e proposital
(exemplo, arquivo planejado), por em `scripts/checa-links-ignora.txt`. Referencia escrita nesta
sessao entre notas vai como `[[wikilink]]`, nao caminho em crase (`CLAUDE.md` §3, Referencias).

**Conferir o que a sessao AFIRMOU ter feito contra o que o repo mostra.** Relato em prosa ("ajustei
X", "criei Y") sem a edicao correspondente passa como feito, porque o usuario le a afirmacao e nao
o diff. Checar cada um contra `git status`/`git diff`.

---

## Passo 7 — Dream cycle (melhoria de skill)

Passo automatico de auto-melhoria — gatilho manual via /flush + passo garantido + aprovacao humana. Escopo **ESTREITO**: so processo/skills, nao conhecimento (o conhecimento ja foi capturado durante a sessao). Manter estreito e o que deixa isso barato e seguro.

Fazer UMA pergunta:

> "Das skills invocadas nesta sessao, alguma mostrou friccao, lacuna ou comportamento que tive que corrigir no meio?"

- **Se nao:** registrar "dream cycle: sem friccao" e seguir. Custa quase nada — a maioria das sessoes cai aqui.
- **Se sim:** para cada skill com friccao, **propor o diff** do SKILL.md correspondente (o que mudar e por que). **Aguardar aprovacao do usuario** antes de escrever — nunca auto-aplicar. Se aprovado, aplicar e incluir no mesmo commit.

> **Por que com portao de aprovacao:** auto-aplicar mudanca em skill sem revisao amplifica defeitos em vez de corrigir. O portao e o controle de qualidade, nao um estorvo.

---

## Passo 8 — Commit e push

**Antes de commitar, detectar a superficie.** Sessao na nuvem (Claude Code web/mobile) roda numa
branch propria `claude/*`, nunca na `main`:

```bash
git rev-parse --abbrev-ref HEAD
```

**Antes do commit, `git diff --stat log.md`:** so insercoes e ok. Qualquer remocao e sinal de
truncamento ou sobrescrita (`CLAUDE.md` §5.11): parar e olhar.

**Antes do `git add .`, conferir o escopo.** Rodar `git status` e comparar com o que esta sessao
tocou. Se tudo e desta sessao, `git add .` normal. **Se aparecer arquivo de outra sessao, nao
varrer:** stagear so os desta e dizer no output final o que ficou de fora. Trabalho parado de outra
sessao pode ser sessao em andamento; nao cobrar commit, so reportar.

**Branch `master`** (repo criado com `git init` sem `-b main`): perguntar se pode renomear com
`git branch -M main` (se ja tiver remote, `git push -u origin main` em seguida) e seguir no Caso A.
Se ele preferir manter, Caso A trocando `main` por `master`.

**Sem remote** (`git remote` nao imprime nada): so o commit do Caso A, sem push, e avisar no output
final que o cerebro nao tem backup no GitHub (Etapa A4 do `SETUP.md`).

### Caso A — estou na `main` (sessao local, no PC)

```bash
git add .
git commit -m "sessao: [resumo curto e especifico]"
git push origin main
```

Se push falhar com "rejected":
```bash
git pull --rebase origin main
git push origin main
```

### Caso B — estou numa branch `claude/*` (sessao mobile/web)

```bash
git add .
git commit -m "sessao: [resumo curto e especifico]"
git push origin HEAD
```

**Depois do push, fechar o ciclo.** Push na branch **nao** torna o trabalho visivel: o PC e o
Obsidian leem a `main`. Perguntar:

```
Commitado na branch [nome-da-branch].

Isso ainda NAO aparece no seu PC nem no Obsidian — os dois leem a main.
Quer que eu traga pra main agora?
```

Se confirmar, mergear pra `main` e dar push. **Conflito de merge num hub** (`*_index.md` ou hub
mensal de decisoes): nao editar o conflito a mao. Aceitar qualquer um dos lados, rodar
`python scripts/gera-hubs.py` e commitar o resultado.

Convencoes de commit:
- `sessao: ...` — flush regular
- `wiki: adiciona [pagina]` — quando criou wiki page
- `ingest: [titulo]` — quando fez ingest
- `setup: ...` — mudancas estruturais
- `decisao: ...` — quando uma decisao importante foi registrada

---

## Passo 9 — Confirmar

```
Sessao salva — DD/MM/YYYY HH:MM

Atualizado:
  [memory] [arquivo 1]
  [memory] [arquivo 2]
  [wiki]   [arquivo 3]
  [root]   log.md, index.md

Nao precisou:
  [categorias sem mudancas]

Pushed para origin/main.

Ficou fora (nao salvo aqui):
  [sessoes de outras janelas nao salvas, se conhecidas — omitir secao se nenhuma]
```

---

## Regras

- **Nunca pular o Passo 2** — revisar cada categoria mesmo que pareca nada novo
- **Nunca sobrescrever sessao existente** — append, nunca replace
- **Commits especificos** — "sessao: mapeia projetos + ingere paper X" > "sessao: updates"
- **Conflito de push** -> sempre `pull --rebase`, nunca `--force`
- **Se houve ingest, nao esqueca do `index.md` e `log.md`**
- **Dream cycle (Passo 7) e proposta, nunca auto-aplicacao** — sempre aguardar aprovacao antes de editar SKILL.md
- **Nunca preencher lacuna com suposicao plausivel.** Pessoa sem nome dito na sessao fica "o amigo";
  nao inventar nome, data ou numero. Se a sessao nao disse, o arquivo nao diz.
- **Sessao na nuvem nunca encerra sem oferecer o merge pra `main`** (Passo 8, Caso B)
- **Hora do `date`, nunca de cabeca; nota cita nota por `[[wikilink]]`; arquivo so muda de lugar
  pelo `scripts/move-nota.py --historico`** (`CLAUDE.md` §3 e §5.8)
- Tom direto no output, sem explicacao desnecessaria
