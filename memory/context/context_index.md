# memory/context/

Singletons operacionais — estado atual do seu mundo. Cada arquivo aqui aparece **uma vez** e e atualizado in-place.

## Arquivos

| Arquivo | Funcao | Update |
|---------|--------|--------|
| `pendencias.md` | Tudo em aberto, classificado por urgencia | Toda sessao |
| `deadlines.md` | Prazos com data | Quando deadline novo/cumprido |
| `business-context.md` | Cache compilado do panorama geral | Quando algo mudar |
| `people.md` | Operacional: contatos, status, proxima acao | Quando relacao mudar |
| `decisoes/` | Uma decisao por arquivo + hub do mes (ver `decisoes_index.md`) | Quando decisao importante for tomada |

## Convencao de urgencia em `pendencias.md`

- **Criticas** — bloqueiam progresso AGORA
- **Importantes** — nao bloqueiam mas precisam de acao esta semana
- **Backlog** — sem urgencia

Cada item e um **ponteiro**: uma linha do que fazer + `[[link]]` pro projeto onde mora o contexto.
Resolvida sai do arquivo no `/flush`; nao existe secao de resolvidas (o registro fica na sessao e no git).

## Membros

> Lista gerada por `scripts/gera-hubs.py`. Não editar à mão.

<!-- MEMBROS:inicio -->
- [[business-context]]: Business Context
- [[deadlines]]: Deadlines
- [[decisoes_index]]: memory/context/decisoes/
- [[pendencias]]: Pendencias
- [[people]]: People — Operacional
<!-- MEMBROS:fim -->
