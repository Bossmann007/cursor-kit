<!-- ENZO-PORTFOLIO-BRAND -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:111111,100:7751FF&height=165&section=header&text=Cursor%20Kit&fontSize=42&fontColor=ffffff&animation=fadeIn&fontAlignY=35&desc=Cursor-native%20toolkit%20for%20disciplined%20agent%20development.&descAlignY=57&descSize=14" alt="Cursor Kit" />
</p>

<p align="center"><strong>Python · Cursor · Agents</strong></p>

---

# Cursor Kit

**Repo:** [Bossmann007/estack](https://github.com/Bossmann007/estack) · companion opcional [ai-memory](https://github.com/akitaonrails/ai-memory)

Stack para desenvolvimento com agentes. **Claude Code é o agente principal**; Cursor, Codex e Gemini são suportados via `./scripts/sync-all.sh`. Templates, hooks, memória e o orquestrador `/setup-project`. Memória de longo prazo (wiki/handoff) é companion via `/setup-ai-memory`.

## Comece aqui

1. Leia a [visão geral (pilares)](docs/00-overview.md).
2. Siga a [instalação](docs/01-installation.md) (kit + MCP + hooks).
3. Faça o [playbook de onboarding](docs/02-playbook-onboarding.md) até o smoke A/B/C.

Critério de sucesso. Um estranho clona o repo e, em cerca de 1–2h, tem fluxo disciplinado no Cursor.

## O que este kit é (e não é)

É runtime e embalagem para agentes (Claude Code primário). Hooks globais, `.claude/state`, `AGENTS.md` / `PROJECT.md`, skills `/emode` e `/setup-project`.

Não inclui Obsidian, Graphify visual, agent-browser nem proxy CLI tipo RTK. Limitações honestas estão no [overview](docs/00-overview.md#limites).

## Instalação rápida (Claude Code, Cursor, Codex)

```bash
cd ~/Projects/estack && ./scripts/sync-all.sh   # TOOLS="claude cursor codex gemini" para escolher
```

## Atalhos depois do onboarding

| Precisa | Vá em |
|---------|--------|
| Orquestrar um repo | `/setup-project` (skill neste plugin) |
| Criar um bot do time (`~/OpenBot/Agents/agent-<id>`) | `/new-bot` |
| Companion ai-memory | `/setup-ai-memory` + [docs/tools/10-ai-memory.md](docs/tools/10-ai-memory.md) |
| Evidence path (pré-implement) | `/verification-planning` |
| Fluxo de trabalho padrão | `/emode` |
| Auditoria "estamos fazendo certo?" (processo, versões, docs, leis) | `/senior-check` |
| App mais rápido e leve, com números | `/performance` |
| Review: rodar os checks do repo no SHA exato do head de um PR | `/pr-head-review` |
| Empurrar um prompt ou meta por uma ordem de grandeza (opt-in: só se você pedir ambição ou a meta tiver número) | `/be-delusional` |
| Princípios padrão (engenharia, trabalho e vida), com quando fugir e como checar | `/principles` |
| Visual padrão dos meus apps (rosa, 3 temas, Figtree, contraste checado) | `/estilo-apps` |
| Treino 4D (Delegação, Descrição, Discernimento, Diligência): 8 perguntas guiadas no início de um projeto ou depois de um grilling; não é para toda tarefa | `/4d` |
| O que está provado e o que não | [docs/EVIDENCE.md](docs/EVIDENCE.md) |
| Reutilizar antes de construir | `/prior-art-check` |
| Inventário de plugins/companions | [docs/EXTERNAL-COMPONENTS.md](docs/EXTERNAL-COMPONENTS.md) |
| Prompt colável | [docs/prompts/](docs/prompts/) |
| Quality gates (JS/TS) | [templates/quality-gates/](templates/quality-gates/) + [prompt medir](docs/prompts/05-quality-gates-install.md) |
| Card de ferramenta | [docs/tools/](docs/tools/) |
| Referência profunda | [ARCHITECTURE](docs/ARCHITECTURE.md), [MEMORY](docs/MEMORY.md), [WORKFLOWS](docs/WORKFLOWS.md), [TROUBLESHOOTING](docs/TROUBLESHOOTING.md), [direção de vídeo](docs/video/direcao-animacao.md) |

Nenhuma skill do kit fica em `off` (`claude/skill-overrides.json`, só skills do kit e de usuário; a lista `on` apaga overrides antigos; skills de plugin se gerenciam pelo `/plugin`). `scripts/sync-claude.sh` pula `code-review`, `simplify` e `setup-matt-pocock-skills` porque as built-ins de mesmo nome as sombreiam.

## Plugin local

> O manifest do plugin Cursor (`.cursor-plugin/`) foi removido em 2026-12-03: o rsync abaixo não carrega mais skills, rules nem hooks no Cursor. Use `scripts/sync-hooks.sh` e `scripts/sync-rules.sh` (obrigatório, não mais opcional).

Cursor rejeita symlink cujo target fica fora de `~/.cursor/plugins/local/`. Sync ou clone in-place (detalhes em [docs/01-installation.md](docs/01-installation.md)):

```bash
rsync -a --delete --exclude '.git/' --exclude '__pycache__/' \
  ~/Projects/estack/ ~/.cursor/plugins/local/cursor-kit/
~/Projects/estack/scripts/sync-hooks.sh
~/Projects/estack/scripts/sync-rules.sh   # necessário: o manifest do plugin Cursor foi removido
# depois: Developer → Reload Window
```

Branch de trabalho pessoal (Enzo). `enzo`. Default do repo continua `master` até merge.

## Testes do kit

```bash
python -m unittest discover -s ~/Projects/estack/tests
```

## Licença

MIT. Ver [LICENSE](LICENSE).

## Claude Code plugins

`scripts/install-claude-plugins.sh` (run by `scripts/sync-all.sh`) installs pstack, plus superpowers from the Cursor plugin cache into a local marketplace (`~/.claude/local-marketplace`) only with `WITH_SUPERPOWERS=1`, plus frontend-design. pstack subagents (`poteto-agent`, `Comment Sicko`) are pinned to Sonnet to cut usage; use `/model opus` for hard tasks. Re-run after updating pstack in Cursor.

<!-- ENZO-PORTFOLIO-BRAND-FOOTER -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:111111,100:7751FF&height=85&section=footer" alt="Footer" />
</p>
