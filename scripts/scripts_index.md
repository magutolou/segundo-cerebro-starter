# scripts/

Scripts utilitarios (bash, python, etc.) para operacoes no segundo cerebro.

## Sugestoes

- `context-pack.sh` — gera bundle markdown para colar em AIs sem acesso a arquivos
- `lint.sh` — verifica saude da wiki (orfaos, claims sem fonte, desatualizados)

## Existentes

- `checa-links.py` — verificador de links: wikilink e caminho que nao resolvem, separados em vivo e historico. Sai com erro se houver quebrado em arquivo vivo. Excecoes aceitas em `checa-links-ignora.txt`
- `gera-hubs.py` — regenera a lista de membros de todo hub (`<pasta>_index.md` e hubs com `pasta=`), entre os marcadores `MEMBROS`. `--checar` so confere. Conflito de merge num hub se resolve rodando ele de novo
- `move-nota.py` — move arquivo ou pasta com `git mv` e reescreve toda referencia a ele. Sem `--aplicar` so simula. `--historico` reescreve tambem sessoes e decisoes antigas; `log.md` e `raw/` nunca
- `check-sync.sh` — opcional, hook `SessionStart` do Claude Code: avisa de branch `claude/*` sem merge, commit sem push e arquivo parado sem commit. Ja vem ligado em `.claude/settings.json`; pra desligar, apague o bloco `hooks` de la

## Quando criar script vs. pedir pra AI

- Se voce vai rodar a mesma operacao 10+ vezes -> script
- Se e one-off -> so pede pra AI via prompt

## Membros

> Lista gerada por `scripts/gera-hubs.py`. Não editar à mão.

<!-- MEMBROS:inicio -->
<!-- MEMBROS:fim -->
