# Guia de Setup — Segundo Cerebro

> **Como usar este guia:** voce nao precisa entender nada daqui. Faz so a Etapa 0 (uns
> 5 minutos, a parte que exige uma pessoa) e manda o resto pro seu Claude Code: ele
> instala o que falta, monta o repositorio e depois conduz o setup conversando com voce.
>
> Tempo total: 30-40 minutos, a maior parte conversando no `/setup`.

**Vai usar so ChatGPT/Claude web, sem Claude Code?** Abra a pagina do starter no GitHub
(https://github.com/magutolou/segundo-cerebro-starter), clique no botao verde **Code →
Download ZIP**, extraia numa pasta e pule pra Etapa 1 (versao manual). Voce perde a
automacao das skills e o versionamento, mas o core funciona colando o `CLAUDE.md` no
inicio de cada conversa.

---

## Etapa 0 — O que so voce faz (5 min)

1. **Assine o Pro ou o Max do claude.ai.** O Claude Code nao vem no plano gratis.
2. **Instale o app do Claude** (https://claude.com/download), entre com a sua conta e
   abra a aba **Code**.
   - Prefere terminal? Windows (PowerShell): `irm https://claude.ai/install.ps1 | iex`.
     Mac/Linux: `curl -fsSL https://claude.ai/install.sh | bash`. Depois rode `claude`.
3. **Crie uma pasta vazia** onde o cerebro vai morar (ex.: `Documentos/segundo-cerebro`)
   e abra uma sessao do Claude Code nela.
4. **Mande esta mensagem pro Claude:**
   ```
   Segue a Etapa A do SETUP.md de https://github.com/magutolou/segundo-cerebro-starter
   nesta pasta. Me pergunta o que precisar.
   ```
5. **Durante a Etapa A, ele vai te pedir tres coisas:** seu nome e email (pros commits),
   se voce quer backup no GitHub, e, se quiser, que voce crie a conta no GitHub e
   autorize o login numa janela do navegador. O resto e com ele.

Quando ele terminar, abra uma **sessao nova** na mesma pasta e rode `/setup`.

---

## Etapa A — Roteiro do agente (o Claude Code executa)

> **Para o agente:** voce esta numa pasta vazia, numa sessao aberta pela pessoa, e ela
> provavelmente nao sabe usar terminal. Rode os passos em ordem, um de cada vez,
> conferindo o resultado. Pergunte so o que so ela sabe (nome, email, se quer GitHub) e
> avise antes de qualquer coisa que abra janela ou peca clique dela. Detecte o sistema
> operacional antes de comecar e use a variante certa de cada comando.

### A1. Git

Conferir com `git --version`. Se nao existir:
- **Windows:** `winget install --id Git.Git -e --source winget`
- **Mac:** `xcode-select --install` (abre uma janela; a pessoa clica em Instalar e espera)
- **Linux:** `sudo apt install git` (Debian/Ubuntu) ou o equivalente da distro

Perguntar nome e email e configurar:
```bash
git config --global user.name "Nome Dela"
git config --global user.email "email@dela.com"
```

### A2. Python

Os scripts de `scripts/` (que `/flush`, `/ingest` e `/audit` rodam) sao em Python.
Conferir com `python --version` (Windows) ou `python3 --version` (Mac/Linux). No Windows,
se o comando abrir a Microsoft Store ou nao existir, o Python nao esta instalado:
```powershell
winget install --id Python.Python.3.12 -e --source winget
```
No Mac o `python3` vem com o `xcode-select` do A1; no Linux quase toda distro ja tem.

No Mac e no Linux o comando e `python3`. As skills escrevem `python scripts/...`; nesses
sistemas, troque por `python3`.

Programa recem-instalado pode nao aparecer no PATH desta sessao. Se `git` ou `python` nao
forem achados logo depois de instalar, termine os passos que der e peca pra pessoa
reiniciar o app (ou o terminal) antes do A5.

### A3. Baixar o starter e tornar o repo dela

Clonar dentro da pasta atual (que esta vazia) e trocar o historico do starter por um
repositorio novo, so dela. Sem isso o repo continua apontando pro starter original e o
`/flush` tenta dar push num repo que nao e dela.

```bash
git clone https://github.com/magutolou/segundo-cerebro-starter.git .
rm -rf .git                 # PowerShell: Remove-Item -Recurse -Force .git
git init -b main
git add -A
git commit -m "init: segundo cerebro - estrutura base"
```

O `-b main` importa: sem ele o Git pode criar a branch `master`, e o `/flush` espera `main`.
Se a pasta nao estiver vazia, clone em `segundo-cerebro/` e avise que a sessao nova do A5
tem que ser aberta nessa subpasta.

### A4. Backup no GitHub (recomendado)

Perguntar se ela quer. Se quiser, ela precisa de uma conta em https://github.com (criar
conta e com ela). Depois:

1. Instalar o GitHub CLI:
   - **Windows:** `winget install --id GitHub.cli -e --source winget`
   - **Mac:** `brew install gh` (sem Homebrew, baixar em https://cli.github.com)
   - **Linux:** seguir https://cli.github.com
2. Login, avisando antes que vai abrir o navegador:
   ```bash
   gh auth login --hostname github.com --git-protocol https --web
   gh auth setup-git
   ```
   O comando mostra um codigo de 8 caracteres; ela cola o codigo na pagina que abrir e
   autoriza. Se o comando ficar esperando resposta no terminal, peca pra ela rodar
   `gh auth login` num terminal proprio e responder GitHub.com, HTTPS, Yes, Login with a
   web browser.
3. Criar o repo **privado** (o cerebro tem dados pessoais) e dar o primeiro push:
   ```bash
   gh repo create segundo-cerebro --private --source . --remote origin --push
   ```

Se ela nao quiser agora, pular: o cerebro funciona so local, e o `/flush` so commita.

### A5. Fechar e passar pro /setup

Dizer a pessoa: abrir uma **sessao nova** nesta pasta e rodar `/setup`. A sessao nova e
necessaria porque o Claude Code so carrega o `CLAUDE.md`, os atalhos `/` e o hook de
inicio de sessao quando a sessao comeca, e esta comecou com a pasta vazia.

O `/setup` (`skills/setup/SKILL.md`) pergunta uma coisa por vez, monta os textos e salva
cada arquivo depois da aprovacao dela. Rodar `/cerebro` num cerebro ainda vazio tambem
cai nele. Quem rodou `/setup` pula as etapas 1 a 4 abaixo e vai direto pra Etapa 5.

---

## Etapa 1 — Quem e voce? (10 min)

> **Objetivo:** Dar contexto para a AI te ajudar melhor em TODAS as conversas futuras.

Cole este prompt na sua AI:

```
Estou montando meu segundo cerebro — um repositorio de conhecimento pessoal
que qualquer AI pode usar para me ajudar com contexto. Preciso preencher meu
perfil. Me faz as seguintes perguntas uma por uma e depois gera o texto
final para eu colar no CLAUDE.md, secao "1. Quem sou eu":

1. Qual seu nome, idade e onde voce mora?
2. O que voce estuda ou em que voce trabalha?
3. Quais sao seus 2-3 projetos/objetivos principais agora?
4. Qual seu nivel tecnico? (nao sabe programar / basico / intermediario / avancado)
5. Em que areas voce quer construir conhecimento? (ex: financas, AI, medicina, direito...)
6. Qual idioma prefere para conversas? E para codigo/nomes tecnicos?
7. Que ferramentas voce usa no dia a dia? (editores, apps, plataformas)
```

**Depois:** Copie a resposta da AI e cole no `CLAUDE.md`, secao 1.

---

## Etapa 2 — Seus projetos (15 min)

> **Objetivo:** Mapear tudo que voce esta fazendo/construindo.

Cole este prompt:

```
Agora preciso mapear meus projetos ativos. Para cada projeto que eu te
descrever, crie um arquivo markdown seguindo este template:

---
status: ativo | em-construcao | exploracao | pausado
created: [data de hoje]
updated: [data de hoje]
owners: [quem esta envolvido]
tags: []
---

# [Nome do Projeto]

## O que e
[1-2 paragrafos]

## Responsaveis
[Quem faz o que]

## Status atual
[O que ja foi feito, o que falta]

## Pendencias
- [ ] ...

## Timeline
[Proximos marcos com datas, se tiver]

Vou te descrever meus projetos agora. Para cada um, gere o arquivo.
```

**Depois:**
- Salve cada arquivo em `memory/projects/{slug}.md`
- Atualize `memory/projects/projects_index.md` com cada projeto nas tabelas

---

## Etapa 3 — Contexto operacional (10 min)

> **Objetivo:** Preencher os arquivos singleton de memory/.

### 3a. Pendencias

Pense: o que esta em aberto na sua vida agora? Tarefas, coisas que voce precisa fazer.
Abra `memory/context/pendencias.md` e preencha:

```markdown
# Pendencias

## Criticas (resolver hoje/amanha)
- [ ] **[DD/MM] O que fazer, curto.** Detalhe minimo numa linha. [[projeto]]

## Importantes (resolver esta semana)
- ...

## Backlog (sem urgencia)
- ...
```

**Pendencia e ponteiro, nao caderno:** uma linha + `[[link]]` pro arquivo do projeto, onde
mora o contexto (historico, raciocinio, subtarefas). Quando resolver, a linha sai do
arquivo; nao existe secao de resolvidas, o registro fica na nota do dia e no git. Sem
isso o arquivo engorda ate virar um caderno que ninguem le.

### 3b. Deadlines

```markdown
# Deadlines

| Data | O que | Projeto | Status |
|------|-------|---------|--------|
| YYYY-MM-DD | Descricao | Projeto X | pendente |
```

### 3c. People (opcional)

Se voce trabalha com outras pessoas nos seus projetos:

```markdown
# People — Operacional

| Nome | Papel | Contato | Proxima acao |
|------|-------|---------|--------------|
```

### 3d. Business Context

Cole este prompt na AI:

```
Com base nos projetos que mapeamos e nas pendencias/deadlines que defini,
gere um "business-context.md" — um resumo compilado de tudo que esta
acontecendo na minha vida profissional/academica agora. Formato:

# Business Context
## Visao geral (3-5 linhas)
## Projetos ativos (tabela resumida)
## Equipe / pessoas-chave
## Proximos marcos criticos
## Riscos e atencao

Esse arquivo serve como "briefing rapido" para qualquer AI que for me ajudar.
```

**Depois:** Salve em `memory/context/business-context.md`.

---

## Etapa 4 — Primeira ingestao (10 min)

> **Objetivo:** Testar o workflow de ingest com uma fonte real.

Escolha algo que voce leu recentemente (artigo, paper, podcast, video).
Cole este prompt:

```
Vou te dar uma fonte para ingerir no meu segundo cerebro. O workflow e:

1. Crie wiki/sources/{slug}.md com resumo + key takeaways + citacao
2. Identifique conceitos importantes -> crie/atualize paginas em wiki/concepts/
3. Identifique pessoas/empresas importantes -> crie/atualize paginas em wiki/entities/
4. Me de a entrada para adicionar no index.md e no log.md

Template da source page:
---
type: source
source_type: [paper|podcast|article|book|video]
url: [URL]
author: [nome]
date: YYYY-MM-DD
ingested: YYYY-MM-DD
tags: []
---

# Titulo

## Citacao
[Autor, Ano. "Titulo". Veiculo. URL]

## Resumo (TL;DR)
[3-5 linhas]

## Key takeaways
1. ...

## Conexoes com a wiki
- Atualiza [[conceito-X]] — [como]

## Notas pessoais
[Por que isto importa pra mim]

Aqui esta a fonte: [COLE O CONTEUDO OU URL AQUI]
```

**Depois:**
- Salve os arquivos gerados nas pastas corretas
- Atualize `index.md` e `log.md`
- Commit: `git add -A && git commit -m "ingest: primeira fonte - [titulo]"`

---

## Etapa 5 — Personalize as regras (5 min)

Revise o `CLAUDE.md` e ajuste:

- [ ] Secao 1 preenchida com seu perfil
- [ ] Secao 5 (regras do agente) — adicione/remova regras que fazem sentido pra voce
- [ ] Secao 8 (stack) — suas ferramentas e preferencias
- [ ] Tom de comunicacao — como voce quer que a AI fale com voce?

Dica: se voce usa o repo com multiplas ferramentas, copie o `CLAUDE.md` para
`AGENTS.md` na raiz — alguns agentes (Cursor, Codex) leem esse nome automaticamente.

---

## Etapa 6 — Uso no dia a dia

### Rotina sugerida

**Inicio da sessao:**
1. `/cerebro` (ou "liga o cerebro") — carrega `memory/` + catalogo da wiki e te da o
   briefing do momento: pendencias, deadlines, projetos, ultimos 7 dias
2. Sem Claude Code: abra o repo na AI, ela le o `CLAUDE.md` e ja tem contexto. Se
   precisar de mais: "le meu business-context.md e pendencias.md"

**Durante o trabalho:**
- Leu algo interessante? "Faz ingest disso: [link/texto]"
- Tomou uma decisao? "Registra essa decisao: [decisao]" (vira um arquivo proprio em
  `memory/context/decisoes/AAAA-MM/`)
- Terminou uma tarefa? "Tira [tarefa] das pendencias"
- Projeto acabou? "Arquiva o projeto X" (vai pra `memory/archives/`, nada e apagado)

**Fim da sessao:**
1. `/flush` (ou "fecha a sessao") — atualiza memory/wiki, cria a nota do dia, commita
2. Se nao usa Claude Code: "O que mudou hoje? Atualiza os arquivos de memory/" e commit manual

**Uma vez por mes:**
- `/audit` — varre wiki e memory atras de link quebrado, indice dessincronizado,
  pendencia morta e drift de estrutura. So propoe, voce aprova achado por achado.
  Vale rodar tambem depois de qualquer reorganizacao grande de pastas.

### Skills ja incluidas (Claude Code)

Este starter vem com seis skills funcionais em `skills/`:

| Skill | Quando | O que faz |
|-------|--------|-----------|
| `/setup` | uma vez | onboarding guiado, preenche o cerebro conversando |
| `/cerebro` | inicio de sessao | briefing de pendencias, deadlines, projetos |
| `/ingest` | ao ler algo bom | vira source page + atualiza conceitos, index e log |
| `/flush` | fim de sessao | persiste em memory/wiki, cria a nota do dia, commita |
| `/skillify` | sob demanda | cria uma skill nova com DRY/MECE check |
| `/audit` | mensal | auditoria de saude do cerebro |

Nao precisa criar nada — so usar. Veja `skills/skills_index.md` pra detalhes de cada uma.

### Scripts de manutencao (`scripts/`)

As skills rodam estes sozinhas; voce so precisa do Python instalado (etapa 0b).

| Script | O que faz |
|--------|-----------|
| `checa-links.py` | acha wikilink e caminho quebrados; roda antes de commitar mudanca de estrutura |
| `gera-hubs.py` | atualiza a lista de arquivos de cada hub `<pasta>_index.md` |
| `move-nota.py` | move ou renomeia arquivo e conserta toda referencia a ele (sem `--aplicar`, so simula) |
| `check-sync.sh` | hook de inicio de sessao que avisa de branch sem merge e arquivo esquecido sem commit |

**Mover ou renomear arquivo, sempre pelo `move-nota.py`**, nunca arrastando na mao: o
script reescreve os links que apontavam pro lugar antigo.

### Como a wiki cresce

A wiki cresce **organicamente** via ingest. Nao force. Toda vez que voce:
- Le um artigo/paper/livro -> ingest cria source + atualiza concepts/entities
- Tem uma insight original -> salva em `wiki/synthesis/`
- Conhece pessoa/empresa relevante -> cria entity

Com o tempo, o graph view do Obsidian vai mostrando as conexoes.

---

## Extras opcionais

### Obsidian como visualizador
1. Baixe o Obsidian (obsidian.md)
2. "Open folder as vault" -> selecione a pasta do segundo cerebro
3. Wikilinks `[[]]` ja funcionam
4. Ative o Graph View para ver conexoes

### Skills adicionais para Claude Code
As seis da tabela acima ja vem prontas. Pra criar mais (cockpit diario, rotina de
estudo, o que for do seu contexto), **nao escreva o `SKILL.md` na mao** — rode
`/skillify`. Ele checa se ja existe algo parecido, se a skill fecha uma lacuna real,
e so entao gera os tres arquivos de uma vez: a pasta `skills/{nome}/SKILL.md`, o
wrapper `.claude/commands/{nome}.md` e a entrada no `skills/skills_index.md`.

### Context pack para AIs sem acesso a arquivos
Se for usar ChatGPT/Claude web, crie um script que junta:
- CLAUDE.md (resumido)
- business-context.md
- pendencias.md
- projetos ativos

E cole como primeira mensagem. Isso da 80% do valor com 0% de setup tecnico.

---

## FAQ

**P: Preciso saber programar?**
R: Nao. O cerebro e so arquivos markdown, e o Claude Code instala e roda a parte
tecnica (Git, Python, GitHub) pela Etapa A.

**P: Posso usar so com ChatGPT/Claude web (sem terminal)?**
R: Sim. Perde automacao mas o core funciona — voce gerencia os arquivos
manualmente e cola contexto no inicio de cada conversa.

**P: Quanto tempo leva pra ficar util?**
R: O setup basico (etapas 1-4) ja e util. Depois de ~10 ingests, a wiki
comeca a ter massa critica e as conexoes aparecem.

**P: E se eu nao uso Obsidian?**
R: Funciona igual. Obsidian e so visualizacao. Os arquivos sao markdown
puro — qualquer editor abre.

**P: Posso adaptar a estrutura?**
R: Sim. A estrutura e uma sugestao testada, nao uma lei. Se algo nao faz
sentido pro seu contexto, mude. So mantenha o CLAUDE.md atualizado pra AI
saber onde as coisas estao.

---

*Nasceu do starter de um amigo e foi expandido a partir do meu próprio cérebro.*
*Faça dele o que quiser. Não precisa dar crédito.*
