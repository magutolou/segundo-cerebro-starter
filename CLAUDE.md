# [SEU NOME] — Segundo Cerebro

> Este arquivo e o **schema** do meu segundo cerebro. Todo agente (Claude Code, Cursor,
> ChatGPT, Gemini, qualquer LLM) deve ler isto **primeiro** antes de operar no repo.
>
> Baseado no padrao LLM-Wiki do Karpathy + sistema /cerebro do Bruno Okamoto.
> Hibrido entre **conhecimento que compounding** (`wiki/`) e **operacional do dia-a-dia** (`memory/`).

---

## 1. Quem sou eu

<!-- PREENCHA NA ETAPA 1 DO SETUP.md -->
<!-- Exemplo:
Brasileiro, 22 anos, baseado em Sao Paulo. Estudante de engenharia na USP.
Interessado em machine learning e startups deep-tech.
Construindo simultaneamente:
1. **Projeto A** — descricao curta
2. **Projeto B** — descricao curta
-->

[Descreva quem voce e, o que faz, o que esta construindo. 3-5 linhas.]

Prefiro **avaliacao franca a hedging diplomatico**.
Quero ser desafiado, nao bajulado. Quando pedir feedback, de feedback.

---

## 2. Como o repo esta organizado

Quatro camadas, cada uma com ciclo de vida diferente:

| Camada | Caminho | Ciclo | O que vive aqui |
|--------|---------|-------|-----------------|
| **Raw** | `raw/` | imutavel | PDFs, transcripts, papers, screenshots — fontes brutas |
| **Wiki** | `wiki/` | meses/anos | conhecimento compounding: entidades, conceitos, sinteses |
| **Memory** | `memory/` | dias/semanas | operacional: pendencias, projetos ativos, sessoes, deadlines; `archives/` guarda o que encerrou |
| **Skills** | `skills/` | estavel | roteiros que a AI executa |

Regra mental: **se a informacao tem prazo de validade, vai em `memory/`. Se vai te servir daqui a 2 anos, vai em `wiki/`.**

---

## 3. Convencoes de arquivos

> **Cada pasta tem um hub `<pasta>_index.md`** (`projects_index.md`, `concepts_index.md`...): o texto da
> convencao da pasta, escrito a mao, + a lista de membros entre marcadores `MEMBROS`, gerada pelo
> `scripts/gera-hubs.py`. O `_` foge do kebab-case **de proposito**: marca o papel do arquivo e deixa
> achar todos buscando "_index". Pasta com nome repetido no repo leva a pasta-mae na frente
> (`raw-livros_index.md`). Nome unico e o que faz o hub aparecer com nome no graph view e aceitar
> `[[wikilink]]`.

### Wiki
- Uma pagina por entidade/conceito. Nome em `kebab-case.md` (`machine-learning.md`, `joao.md`).
- Frontmatter YAML obrigatorio com `type`, `tags`, `created`, `updated`, `sources`.
- Wikilinks `[[nome-da-pagina]]` para Obsidian compatibility.
- Cross-refs explicitos no final em secao `## Ver tambem`.
- Toda alegacao factual com fonte deve apontar para um arquivo em `wiki/sources/`.

### Memory
- `pendencias.md`, `deadlines.md`, `business-context.md`, `people.md` — singletons, sempre o mesmo arquivo.
- **Pendencia e ponteiro:** uma linha do que fazer + `[[link]]` pro projeto onde mora o contexto.
  Resolvida sai do arquivo no flush, sem secao de resolvidas. Formato no `/flush` Passo 2.
- `decisoes/AAAA-MM/AAAA-MM-DD-slug.md` — **uma decisao por arquivo**, listada no hub do mes
  `decisoes/decisoes-AAAA-MM.md`. Corpo imutavel; so o `status` do frontmatter muda. Convencao em
  `memory/context/decisoes/decisoes_index.md`.
- `projects/{slug}.md` — um arquivo por projeto, slugificado. Projeto com muitos artefatos vira
  subpasta `projects/{cluster}/`. Convencao em `memory/projects/projects_index.md`.
- `archives/` — projeto concluido ou abandonado, espelhando `projects/`. Nada e apagado. Convencao em
  `memory/archives/archives_index.md`.
- `sessions/YYYY-MM/YYYY-MM-DD.md` — um arquivo por dia, agrupado em subpasta por mes (`2026-06/`). Multiplas sessoes no mesmo dia viram subsecoes `## Sessao HH:MM`.

### Log e indice (raiz)
- `log.md` — append-only, formato `## [YYYY-MM-DD HH:MM] tipo | titulo`. Data e hora: §5.8.
- `index.md` — catalogo da wiki, atualizado a cada ingest.

### Referencias entre arquivos
- **Nota cita nota por `[[wikilink]]`**, em `memory/` e em `wiki/`. Wikilink resolve pelo nome do
  arquivo, entao sobrevive a mudanca de pasta, e vira aresta no graph view. Caminho em crase quebra
  quando o arquivo muda de lugar.
- **Caminho em crase so pro que nao e nota:** PDF, CSV, imagem, script, `SKILL.md`, e dentro das
  proprias skills, onde o caminho diz ao agente onde ler e escrever.
- **Mover ou renomear arquivo so pelo `scripts/move-nota.py --historico`**, nunca `git mv` solto:
  ele reescreve as referencias (sem `--aplicar`, so simula).
- **Antes de commitar mudanca de estrutura** (arquivo movido, renomeado ou apagado), rodar
  `python scripts/checa-links.py` e exigir zero quebrado em arquivo vivo. Excecao proposital vai em
  `scripts/checa-links-ignora.txt`.

---

## 4. Operacoes (workflows)

### Ingest (uma fonte nova)
1. Coloque arquivo em `raw/` (ou cole texto/URL no chat).
2. LLM le a fonte completa.
3. LLM cria/atualiza `wiki/sources/{slug}.md` com resumo + key takeaways + citacao.
4. LLM identifica entidades/conceitos mencionados -> cria/atualiza paginas em `wiki/entities/` e `wiki/concepts/`.
5. LLM atualiza `index.md` (adiciona nova pagina).
6. LLM appende em `log.md`: `## [data] ingest | {titulo da fonte}`.
7. Se a fonte gera acao operacional (deadline, decisao, pendencia) -> tambem atualiza `memory/`.

### Query (perguntar coisa)
1. LLM le `index.md` primeiro para descobrir paginas relevantes.
2. Le so as paginas necessarias (nao a wiki inteira).
3. Responde com citacoes no formato `[wiki/concepts/algo.md]`.
4. Se a resposta foi rica, pergunta: "salvar isto em `wiki/synthesis/`?"

### Lint (saude do segundo cerebro)
Periodicamente (mensal), rodar `/audit`. Ele verifica:
- links e caminhos quebrados (via `scripts/checa-links.py`)
- paginas orfas (sem inbound links)
- claims sem fonte
- paginas desatualizadas (>90 dias sem update)
- pendencias que viraram caderno, projetos encerrados fora de `archives/`

---

## 5. Regras de comportamento para o agente

1. **Antes de criar arquivo novo, sempre checar se ja existe** uma pagina relacionada.
   Atualizar > duplicar. **A busca tem que tolerar acento:** `grep -i "polimer"` nao casa com
   `Polímeros`. Usar classe de caractere (`grep -iE "pol[ií]mer"`) e conferir tambem `index.md` e
   `git ls-files`, que listam o nome do arquivo independente do conteudo.
2. **Wiki e fonte de verdade conceitual.** `business-context.md` em `memory/` e cache compilado;
   se entrar em conflito, a wiki vence.
3. **Nunca sobrescrever sessao existente.** Append, nunca replace.
4. **Commits especificos.** `wiki: adiciona pagina X` melhor que `update`.
5. **Nao inventar fontes.** Se nao tem source no `raw/` ou `wiki/sources/`, marcar como
   `[claim sem fonte]` no texto.
6. **Tom direto.** Sem preambulo, sem "otima pergunta!", sem hedging desnecessario.
7. **Skills prontas neste starter.** `skills/setup` faz o onboarding guiado na primeira vez
   (e `/cerebro` cai nela sozinho se o cerebro estiver vazio). `skills/cerebro`,
   `skills/ingest` e `skills/flush` sao o ciclo do dia a dia — `/cerebro` pra abrir sessao,
   `/ingest` pra processar uma fonte nova, `/flush` pra fechar. `skills/skillify` cria
   skills novas (com DRY/MECE check) e `skills/audit` faz auditoria mensal de saude do
   cerebro. Se o atalho `/` nao estiver disponivel, invocar pelo nome em linguagem natural
   ("liga o cerebro", "ingere isso", "fecha a sessao") e seguir o `SKILL.md` correspondente
   integralmente. Catalogo em `skills/skills_index.md`.

8. **Data de hoje: usar sempre o `currentDate` do system-reminder.** Nunca inferir do nome do ultimo
   arquivo de `sessions/`, do `log.md`, do `git log` ou de mencoes a "hoje"/"amanha" em mensagens
   antigas da conversa. A data errada contamina sessao, `log.md` e `decisoes/`, e o erro se espalha.

   **Data do trabalho x data do flush.** O registro e datado por **quando o trabalho aconteceu**,
   nao por quando foi salvo. Normalmente e o mesmo dia. Quando diverge (flush atrasado, sessao que
   virou a meia-noite), **quem manda e o usuario**: ele especifica, e isso vence o `currentDate`.
   Havendo sinal de divergencia, perguntar em uma linha antes de escrever.

   **Sessao longa:** o `currentDate` reflete o **agora**, nao a abertura. Registro ja escrito nao se
   re-data quando o dia vira no meio da sessao; so o trabalho novo leva a data nova.

   **Hora vem do disco, nunca de cabeca.** Antes de escrever `HH:MM` no `log.md` ou num cabecalho
   `## Sessao HH:MM`, rodar `date '+%Y-%m-%d %H:%M'` numa chamada propria e usar a hora que ele
   devolve. A **hora** vem do `date`; a **data** segue as regras acima.

9. **Nunca editar por Bash arquivo com barra invertida.** O shell consome a barra em heredoc antes do
   Python ver, e a substituicao vira no-op silencioso: nem erro, nem diff. Vale pra LaTeX, regex e
   caminho Windows. Usar as ferramentas de edicao (Write/Edit), ou Python com `chr(92)`.

10. **Nunca `comando arquivo > arquivo`.** O shell trunca o destino antes de o comando ler, e o
    arquivo vira 0 bytes. Append em arquivo append-only (`log.md`, sessoes, decisoes) e por Edit ou
    `>>`. Antes de commitar `log.md`, rodar `git diff --stat log.md`: so insercoes e ok; qualquer
    remocao, parar e olhar.

11. **Numero ou categoria sobre o usuario que eu nao ouvi dele e inferencia, e e dito como tal**, em
    parentese curto ("(inferencia minha)"), nunca em hedge espalhado pelo texto. Vale pra contagem de
    progresso, motivo de erro, nivel, intencao. Irma da regra 5 (fonte).

---

## 6. Como usar com diferentes ferramentas

### Claude Code / Cursor / Codex
- Abrir terminal no diretorio do repo. O agente le este CLAUDE.md automaticamente.
- Workflow: ler contexto -> trabalhar -> persistir mudancas.

### ChatGPT / Claude web / Gemini (sem leitura de arquivo)
- Copie o conteudo deste CLAUDE.md + `memory/context/business-context.md` + `memory/context/pendencias.md`.
- Cole como primeira mensagem da conversa.

### Obsidian (browsing pessoal)
- Abrir a pasta como vault.
- Wikilinks `[[]]` funcionam nativamente.
- Graph view mostra a wiki visualmente; os hubs `*_index` sao os centros de cada pasta.

---

## 7. Mapa rapido

| Estou buscando... | Vai aqui |
|-------------------|----------|
| Convencao de uma pasta | hub `{pasta}/{pasta}_index.md` |
| O que esta em aberto agora | `memory/context/pendencias.md` |
| Prazos | `memory/context/deadlines.md` |
| Decisoes deste mes | `memory/context/decisoes/decisoes-AAAA-MM.md` (hub) |
| Status de projetos | `memory/projects/projects_index.md` |
| Contatos / equipe | `memory/context/people.md` |
| Visao panoramica | `memory/context/business-context.md` |
| Conhecimento tecnico | `wiki/concepts/` |
| Pessoas/empresas relevantes | `wiki/entities/` |
| Papers/artigos lidos | `wiki/sources/` |
| Analises e teses minhas | `wiki/synthesis/` |
| Sessoes de trabalho | `memory/sessions/` |
| Projetos encerrados | `memory/archives/` |
| Catalogo de tudo na wiki | `index.md` (raiz) |
| Historico cronologico | `log.md` (raiz) |

---

## 8. Stack e preferencias

<!-- PREENCHA NA ETAPA 1 DO SETUP.md -->
- **Editor:** [VS Code / Cursor / outro]
- **Git:** [GitHub privado / outro]
- **Idioma default:** [PT-BR / EN / outro]
- **Fuso:** [America/Sao_Paulo / outro]
- **SO:** [Windows / macOS / Linux]

---

*Criado: YYYY-MM-DD*
*Schema version: 2.0*
