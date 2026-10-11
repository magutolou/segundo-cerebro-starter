#!/usr/bin/env bash
# check-sync.sh — verificacao de sincronizacao do segundo cerebro.
#
# Rodado automaticamente no inicio de cada sessao LOCAL (hook SessionStart em
# .claude/settings.json). Nao roda em sessao da nuvem (Claude Code web/mobile),
# porque la o repo e clonado do zero a cada sessao e ja nasce atualizado.
#
# Reporta tres formas de dessincronizacao:
#   (a) sessao mobile que commitou numa branch claude/* e nunca foi mergeada na main
#       (compara contra a main LOCAL — merge feito mas sem push cai em (c), nao aqui)
#   (b) arquivo PARADO ha dias sem commit (esquecido — nao trabalho em andamento)
#   (c) commits locais que nunca foram enviados pro GitHub
#
# IMPORTANTE sobre (b): sessoes paralelas rodando ao mesmo tempo sao normais aqui,
# e cada uma deixa arquivos nao commitados enquanto trabalha. Avisar sobre TODO
# arquivo nao commitado geraria ~20 alertas por sessao, todos falsos — o aviso
# viraria ruido e seria ignorado. Por isso so conta arquivo sem modificacao ha
# mais de DIAS_PARADO dias: trabalho vivo nao dispara, trabalho esquecido dispara.
#
# Saida: JSON no formato de hook (additionalContext) quando ha algo a reportar.
# Silencio total quando esta tudo em dia.

DIAS_PARADO=3

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo" || exit 0

git rev-parse --git-dir >/dev/null 2>&1 || exit 0

# Rede pode estar fora; nunca travar a sessao por causa disso.
timeout 20 git fetch --all --prune --quiet >/dev/null 2>&1

avisos=""

# (a) Sessoes mobile nao mergeadas ---------------------------------------------
# Base de comparacao e a `main` LOCAL, nao `origin/main`. Motivo (25/08): branch ja
# mergeada na main local mas com o merge ainda sem push contava como "nao incorporada",
# porque o commit da branch de fato nao estava em origin/main. Mas ali o que falta e
# push, nao merge — e isso ja e reportado por (c). O aviso duplicado fez duas sessoes
# seguidas registrarem pendencia de merge que nao existia.
base=main
git rev-parse --verify --quiet main >/dev/null 2>&1 || base=origin/main

orfas=""
qtd_orfas=0
for branch in $(git branch -r --list "origin/claude/*" --format="%(refname:short)" 2>/dev/null); do
  n=$(git rev-list --count "$base..$branch" 2>/dev/null || echo 0)
  if [ "$n" -gt 0 ]; then
    data=$(git log -1 --format="%ad" --date=format:"%d/%m" "$branch" 2>/dev/null)
    orfas="${orfas}\\n  - ${branch#origin/} — ${n} commit(s), ultimo em ${data}"
    qtd_orfas=$((qtd_orfas + 1))
  fi
done

if [ "$qtd_orfas" -gt 0 ]; then
  avisos="${avisos}\\n\\nSESSAO MOBILE NAO MERGEADA (${qtd_orfas}) — commitado em branch e ainda fora da main (falta merge, nao push):${orfas}"
fi

# (b) Arquivos parados ha dias sem commit --------------------------------------
# Trabalho em andamento (mexido hoje/ontem) NAO entra aqui de proposito — ver
# nota no cabecalho. So conta o que esta genuinamente esquecido.
parados=""
qtd_parados=0
limite=$(( $(date +%s) - DIAS_PARADO * 86400 ))

while IFS= read -r f; do
  [ -z "$f" ] || [ ! -f "$f" ] && continue
  mtime=$(date -r "$f" +%s 2>/dev/null) || continue
  if [ "$mtime" -lt "$limite" ]; then
    dias=$(( ( $(date +%s) - mtime ) / 86400 ))
    parados="${parados}\\n  - ${f} (parado ha ${dias} dias)"
    qtd_parados=$((qtd_parados + 1))
  fi
done < <({ git ls-files --others --exclude-standard; git diff --name-only; git diff --cached --name-only; } 2>/dev/null | sort -u)

if [ "$qtd_parados" -gt 0 ]; then
  avisos="${avisos}\\n\\nARQUIVO PARADO SEM COMMIT (${qtd_parados}) — sem alteracao ha mais de ${DIAS_PARADO} dias, provavelmente sessao que nunca fechou. Invisivel no celular:${parados}"
fi

# (c) Commits locais sem push --------------------------------------------------
sem_push=$(git rev-list --count "origin/main..HEAD" 2>/dev/null || echo 0)
if [ "$sem_push" -gt 0 ]; then
  avisos="${avisos}\\n\\nCOMMITS LOCAIS SEM PUSH: ${sem_push} — ja commitado, mas ainda nao esta no GitHub."
fi

# Saida ------------------------------------------------------------------------
[ -z "$avisos" ] && exit 0

# Escapa aspas e barras invertidas (nomes de branch/arquivo nao deveriam ter,
# mas nao custa) preservando as sequencias \n literais ja montadas acima.
esc=$(printf '%s' "$avisos" | sed 's/"/\\"/g')

printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"ESTADO DE SINCRONIZACAO DO SEGUNDO CEREBRO (verificado automaticamente):%s\\n\\nEste relatorio e INDICIO, nao fato: pode dar falso positivo (branch reportada como nao mergeada estando mergeada, arquivo reportado como parado estando commitado). CONFERIR contra o git antes de repassar: branch com `git rev-list --count main..origin/claude/X`, arquivo parado com `git status`. Mencionar ao usuario no inicio da resposta so o que a conferencia confirmar, de forma breve. Nao agir sozinho: perguntar antes de mergear, commitar ou dar push."}}' "$esc"
