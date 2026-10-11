# memory/context/decisoes/

**Uma decisao por arquivo.** Registre decisoes importantes, nao micro-decisoes do dia a dia: coisas que
voce quer poder revisitar depois ("por que eu escolhi X em vez de Y?").

## Estrutura

```
decisoes/
  decisoes-AAAA-MM.md        <- hub do mes: lista as decisoes daquele mes
  AAAA-MM/
    AAAA-MM-DD-slug.md       <- uma decisao
```

- **Nome:** data + slug do titulo, sem acento, kebab-case, ate ~55 caracteres no slug. **O nome nao
  muda depois**, porque o wikilink depende dele. Duas decisoes no mesmo dia tem slugs diferentes.
- **Hub do mes:** criado no primeiro dia do mes com um titulo (`# Decisoes — Mes AAAA`) e o marcador
  de membros com `pasta=AAAA-MM` (copie o formato de um hub mensal existente, ou peca pro agente). A
  lista de decisoes e gerada pelo `scripts/gera-hubs.py`; nao editar a mao.
- **Citar uma decisao:** `[[AAAA-MM-DD-slug]]`.

## Imutabilidade

O **corpo** de uma decisao nunca muda. O que muda e o **frontmatter**, quando uma decisao nova
substitui a velha: a velha ganha `status: substituida` e `substituida_por: "[[nova]]"`, a nova ganha
`substitui: "[[velha]]"`. Erro factual descoberto depois vai numa decisao nova de correcao, nao
reescrevendo a antiga.

## Template

```markdown
---
type: decisao
data: AAAA-MM-DD
mes: "[[decisoes-AAAA-MM]]"
projeto: "[[slug-do-projeto]]"     # opcional
status: vigente                    # vigente | substituida | revogada
substitui: "[[...]]"               # opcional
substituida_por: "[[...]]"         # opcional
---

# Titulo da decisao

**Contexto:** por que isso surgiu
**Decisao:** o que foi decidido
**Alternativas consideradas:** o que foi descartado e por que
**Proximos passos:** o que muda por causa disso
```

## Membros

> Lista gerada por `scripts/gera-hubs.py`. Não editar à mão.

<!-- MEMBROS:inicio -->
<!-- MEMBROS:fim -->
