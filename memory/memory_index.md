# memory/

Camada **operacional** — informacao com prazo de validade. Pendencias, projetos ativos, sessoes, decisoes.

## Regra mental

> Se a informacao tem prazo de validade -> `memory/`.
> Se vai te servir daqui a 2 anos -> `wiki/`.

## Subpastas

| Pasta | O que vive aqui | Frequencia de update |
|-------|-----------------|----------------------|
| `context/` | Estado atual do seu mundo (singletons) | Toda sessao / semana |
| `projects/` | Um arquivo por projeto + `projects_index.md` | Quando projeto muda de status |
| `sessions/` | Log diario do que rolou | Apos cada sessao de trabalho |
| `archives/` | Projetos e material encerrados (nada e apagado) | Quando um projeto encerra |

## Singletons em `context/`

- `pendencias.md` — tudo em aberto (criticas, importantes, backlog), uma linha + `[[link]]` por item
- `deadlines.md` — todos os prazos
- `business-context.md` — cache compilado do panorama
- `people.md` — operacional: contatos, status, proxima acao
- `decisoes/` — uma decisao por arquivo em `AAAA-MM/`, listadas no hub do mes `decisoes-AAAA-MM.md`

## Membros

> Lista gerada por `scripts/gera-hubs.py`. Não editar à mão.

<!-- MEMBROS:inicio -->
- [[archives_index]]: memory/archives/
- [[context_index]]: memory/context/
- [[projects_index]]: Projetos — Indice Geral
- [[sessions_index]]: memory/sessions/
<!-- MEMBROS:fim -->
