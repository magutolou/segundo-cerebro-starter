# Segundo Cérebro: Starter

Um repositório de conhecimento pessoal que qualquer AI (Claude Code, Cursor, ChatGPT,
Gemini) consegue ler pra te ajudar com contexto real sobre quem você é, o que você
está fazendo e o que você já aprendeu.

São só arquivos markdown. Não tem app, não tem login, não tem servidor. Você é dono
de tudo e funciona offline.

---

## Começo rápido

1. Assine o Pro ou o Max do claude.ai e instale o app do Claude (https://claude.com/download).
2. Crie uma pasta vazia, abra a aba **Code** do app nela e mande:
   ```
   Segue a Etapa A do SETUP.md de https://github.com/magutolou/segundo-cerebro-starter
   nesta pasta. Me pergunta o que precisar.
   ```
   Ele instala Git e Python se faltar, monta o repositório como seu e, se você quiser,
   cria o backup privado no GitHub.
3. Abra uma sessão nova na mesma pasta e rode `/setup`. A AI pergunta uma coisa por vez,
   preenche seu perfil, mapeia seus projetos e monta o cérebro com você. Uns 20 minutos.

Detalhes no [SETUP.md](SETUP.md). As etapas 1 a 4 dele são a versão manual, pra quem só
tem ChatGPT/Claude web.

---

## Como está organizado

| Camada | Ciclo de vida | O que vive aqui |
|--------|---------------|-----------------|
| `raw/` | imutável | fontes brutas: PDFs, transcripts, screenshots |
| `wiki/` | meses/anos | conhecimento que acumula: conceitos, entidades, sínteses |
| `memory/` | dias/semanas | operacional: pendências, deadlines, projetos, sessões |
| `skills/` | estável | automações que a AI executa |

Regra mental: **se a informação tem prazo de validade, vai em `memory/`. Se vai te
servir daqui a 2 anos, vai em `wiki/`.**

O [CLAUDE.md](CLAUDE.md) é o schema que a AI lê primeiro: ele explica as convenções
de cada pasta e como a AI deve se comportar no repo. Cada pasta tem também um
hub `<pasta>_index.md` (ex.: `projects_index.md`) detalhando a convenção dela, com a
lista de arquivos da pasta gerada pelo `scripts/gera-hubs.py`.

---

## As skills

| Skill | Quando | O que faz |
|-------|--------|-----------|
| `/setup` | uma vez | onboarding guiado, preenche o cérebro conversando |
| `/cerebro` | início de sessão | briefing de pendências, deadlines, projetos |
| `/ingest` | ao ler algo bom | vira source page + atualiza conceitos, index e log |
| `/flush` | fim de sessão | persiste em memory/wiki, cria a nota do dia, commita |
| `/skillify` | sob demanda | cria uma skill nova com DRY/MECE check |
| `/audit` | mensal | auditoria de saúde do cérebro |

Detalhes de cada uma em [skills/skills_index.md](skills/skills_index.md). Se o atalho `/nome` não
funcionar, chame pelo nome em linguagem natural ("liga o cérebro", "ingere isso",
"fecha a sessão").

Sem Claude Code, as skills ainda servem: cada `SKILL.md` é um roteiro que você pode
colar no prompt de qualquer AI.

---

## Já usava a versão antiga deste starter?

Se você está começando agora, pule esta parte, porque o que está aqui já é o formato novo.

Ela vale só pra quem criou o cérebro a partir deste starter antes de 11/10/2026. Dá pra
reconhecer pelos arquivos chamados `_index.md` dentro das pastas. Nesse caso, mande o
[MIGRACAO-v1-para-v2.md](MIGRACAO-v1-para-v2.md) pro Claude Code aberto na pasta do seu
cérebro e diga "faz essa migração". Ele conduz a reforma fase por fase, sem apagar nada
do que você escreveu.

---

## Precisa saber programar?

Não. O cérebro é só markdown, e a parte técnica (Git, Python, GitHub) o Claude Code
instala e roda por você. Você só responde perguntas e autoriza logins no navegador.

---

*Nasceu do starter de um amigo e foi expandido a partir do meu próprio cérebro. Faça dele o que quiser.*
