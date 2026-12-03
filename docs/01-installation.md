# Instalação

Referência rápida. Para o caminho narrado, use o [playbook](02-playbook-onboarding.md).

## 1. Clonar

```bash
cd ~/Projects
git clone https://github.com/Bossmann007/estack.git
```

O repo vive direto em `~/Projects` (sem symlink). Não commite paths da sua máquina em templates públicos.

## 2. MCP

Copie o padrão de [`templates/mcp.json.template`](../templates/mcp.json.template) para `~/.cursor/mcp.json` (ou mescle). Em Cursor. Settings → MCP → enable `codebase-memory` / `context7` se usar. Reload da janela.

## 3. Hooks do kit → `~/.cursor`

```bash
~/Projects/estack/scripts/sync-hooks.sh
# Windows: ~\Projects\estack\scripts\sync-hooks.ps1
```

Isto copia `hooks/*.py` para `~/.cursor/hooks/` **e** gera `~/.cursor/hooks.json` a partir de `templates/hooks.json.template` (paths resolvidos na máquina). Confirme sessionStart / afterFileEdit / stop. Detalhes em [ARCHITECTURE](ARCHITECTURE.md).

## 4. Plugin cursor-kit + rules + skills

Cursor **rejeita** symlink em `~/.cursor/plugins/local/` cujo target fica **fora** dessa pasta (log: `loadUserLocalPlugin cursor-kit rejected: symlink target … is outside …/plugins/local`). Não use `ln -sfn ~/Projects/estack ~/.cursor/plugins/local/cursor-kit` se o clone vive em `~/Projects/` ou similar.

Opção A — sync (clone fica onde está; re-rode após mudar skills/rules/hooks):

```bash
mkdir -p ~/.cursor/plugins/local
rsync -a --delete \
  --exclude '.git/' --exclude '__pycache__/' --exclude 'node_modules/' \
  ~/Projects/estack/ ~/.cursor/plugins/local/cursor-kit/
```

Opção B — desenvolver o plugin in-place (target dentro de `plugins/local`):

```bash
# o plugin local é uma cópia (rsync) de ~/Projects/estack, não um symlink:
#   ~/.cursor/plugins/local/cursor-kit
```

O manifest do plugin Cursor (`.cursor-plugin/`) foi removido em 2026-12-03: o plugin local não carrega mais `skills/`, `rules/` nem `hooks/cursor-hooks.json`. Rules (ponytail, caveman, cbm-first, session-continuity, memory-security) e hooks vêm só de `scripts/sync-rules.sh` e `scripts/sync-hooks.sh`. Depois: **Developer: Reload Window**.

Opcional (espelho global, se preferir rules fora do plugin):

```bash
~/Projects/estack/scripts/sync-rules.sh
# Windows: ~\Projects\estack\scripts\sync-rules.ps1
```

`sync-rules` também semeia `pstack-models.mdc` com `inherit-parent` se ainda não existir. Depois rode `/setup-pstack` para pin de modelos reais.

Plugins recomendados (UI do Cursor, não inventados pelo kit).

- continual-learning (contratos `AGENTS.md` Learned *)
- cursor-team-kit (CI/PR/review)
- pstack (playbooks `/poteto-mode`; depois `/setup-pstack` se a rule ainda for seed)

O kit **não** copia rules globais para dentro de cada app repo.

## 5. Skills Matt Pocock (opcional mas usado pelo `/setup-project`)

Se ainda não tiver `~/.cursor/skills/setup-matt-pocock-skills`:

```powershell
# Windows (script do kit)
~\Projects\estack\scripts\install-skills.ps1
```

No macOS, clone/copie as skills Matt para `~/.cursor/skills/` conforme [SKILLS-CURATED](SKILLS-CURATED.md), ou rode o fluxo que você já usa. `/setup-project` **delega** ao `setup-matt-pocock-skills`; não o reimplementa.

## 6. Scaffold manual de um repo (fallback)

Preferível. `/setup-project` no chat do Cursor.

Fallback:

```bash
~/Projects/estack/scripts/install.sh /ABS/PATH/TO/your-repo
```

## 7. Aba Projects (Cloud)

Skills do laptop **não** entram sozinhas. Opção C deste kit:

- Repo `cursor-kit`: não tem mais `.cursor/environment.json` (removido 2026-12-03); copie o template para um Project que precise.
- Outro repo: copia `templates/cloud/environment.json` → `.cursor/environment.json`, commit, Build novo.

Detalhes: [tools/09-cloud-projects.md](tools/09-cloud-projects.md).

## Verificação mínima

1. MCPs `codebase-memory` / `context7` aparecem enabled.
2. `sync-hooks` rodou sem erro e `~/.cursor/hooks.json` existe.
3. Skill `/setup-project` aparece (plugin ou `~/.cursor/skills/setup-project`).
4. Rules do kit visíveis em `~/.cursor/rules/*.mdc` após `scripts/sync-rules.sh`.
5. Plugins continual-learning / pstack / team-kit instalados na UI (ou ação explícita pendente).

Problemas. [TROUBLESHOOTING](TROUBLESHOOTING.md).
