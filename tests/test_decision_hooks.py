import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "hooks" / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


rec = load("recommend_needs_source", "recommend-needs-source.py")
bak = load("backup_before_edit", "backup-before-edit.py")
ptc = load("pretool_checks", "pretool-checks.py")


def transcript(*entries):
    f = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False)
    for e in entries:
        f.write(json.dumps(e) + "\n")
    f.close()
    return Path(f.name)


def run_main(module, payload):
    import contextlib, io, sys
    old = sys.stdin
    sys.stdin = io.StringIO(json.dumps(payload))
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            module.main()
    finally:
        sys.stdin = old
    return out.getvalue().strip()


def say(role, text):
    return {"type": role, "message": {"content": [{"type": "text", "text": text}]}}


class Recommend(unittest.TestCase):
    def test_recommendation_without_source_blocks(self):
        self.assertIn("additionalContext", rec.verdict("Recomendo usar Full em todos os bots.")["hookSpecificOutput"])

    def test_recommendation_with_url_or_file_line_passes(self):
        self.assertEqual(rec.verdict("Recomendo Ask first (https://example.test/docs)."), {})
        self.assertEqual(rec.verdict("Recomendo manter: claude-client.ts:885 carrega só user."), {})

    def test_not_verified_passes(self):
        self.assertEqual(rec.verdict("Recomendo isso, mas não verifiquei a licença."), {})

    def test_no_recommendation_passes(self):
        self.assertEqual(rec.verdict("Pronto, os testes passaram."), {})

    def test_reads_only_the_last_turn(self):
        t = transcript(say("assistant", "Recomendo X."), say("user", "ok"), say("assistant", "Feito."))
        self.assertEqual(rec.last_assistant_text(t), "Feito.")

    def test_tool_results_do_not_reset_the_turn(self):
        tool = {"type": "user", "message": {"content": [{"type": "tool_result", "content": "x"}]}}
        t = transcript(say("user", "go"), say("assistant", "Recomendo X."), tool, say("assistant", "E Y."))
        self.assertIn("Recomendo X.", rec.last_assistant_text(t))


    def test_wording_false_positives_and_negatives(self):
        self.assertEqual(rec.verdict("As suggested, done."), {})
        self.assertEqual(rec.verdict("Não recomendo mexer nisso."), {})
        self.assertNotEqual(rec.verdict("Sugestão: usar X em todos."), {})
        self.assertNotEqual(rec.verdict("Recomendo X, roda em 127.0.0.1:8080."), {})

    def test_more_wordings_and_fast_on_long_dotted_text(self):
        import time
        for s in ("I'd recommend X.", "We recommend X.", "Recomendado: X."):
            self.assertNotEqual(rec.verdict(s), {}, s)
        start = time.monotonic()
        rec.verdict("Recomendo " + "a." * 20000)
        self.assertLess(time.monotonic() - start, 1.0)

    def test_study_and_workflow_next_steps_pass(self):
        for s in ("Sugestão: revisar o capítulo 3.",
                  "Sugestão: faça os exercícios 1 a 5.",
                  "Recomendo: rode os testes de novo.",
                  "Sugiro revisar o capítulo 3.",
                  "Sugiro que você revise o capítulo 3 antes da prova.",
                  "Recomendo a leitura do capítulo 3.",
                  "Recomendo fazer os exercícios 1 a 5.",
                  "Sugestão: exercícios 1 a 5 da lista.",
                  "Recomendo estudar o capítulo 4 e praticar com o simulado.",
                  "I recommend reviewing chapter 3 and practicing the problems.",
                  "O certo é rodar os testes de novo.",
                  "Sugiro rodar scripts/verify e abrir o PR.",
                  "Recomendo aguardar a review antes do merge.",
                  "I'd suggest running the tests again.",
                  "Recomendo:\n- revisar o capítulo 3\n- fazer os exercícios",
                  "Sugiro:\n- **Revisar** o capítulo 3\n- fazer a `lista 2`",
                  "Sugiro revisar os capítulos 3 e 4.",
                  "Recomendo esperar as reviews do Code Bot.",
                  "Recomendo corrigir os itens 1 a 4 antes de entregar.",
                  "Recomendo corrigir tudo no PR #12 antes do merge.",
                  "Sugiro revisar o capítulo 3 depois da aula.",
                  "Recomendo rodar os testes depois do merge.",
                  "Minha recomendação é revisar o capítulo 3.",
                  "My recommendation is to run the tests again.",
                  "Recomendo corrigir os itens 1 a 4. São bugs reais."):
            self.assertEqual(rec.verdict(s), {}, s)

    def test_tech_product_price_and_fact_recommendations_still_fire(self):
        for s in ("Recomendo usar Supabase.",
                  "Sugiro o plano Pro: o plano custa R$ 49 por mês.",
                  "Recomendo atualizar: a versão 2.1 corrigiu o vazamento.",
                  "Recomendo fazer deploy na Vercel.",
                  "Sugiro abrir conta na AWS.",
                  "Sugiro revisar o capítulo 3. Recomendo usar Supabase.",
                  "Sugiro estudar pelo curso X, que custa R$ 49.",
                  "I recommend Postgres 16 over MySQL.",
                  # a study or workflow verb does not cover a choice, a price or a second action in the sentence
                  "O certo é estudar Rust em vez de Go.",
                  "I recommend reading the docs: Postgres 16 is faster.",
                  "Recomendo revisar o cap 3, depois usar Supabase, que é grátis.",
                  "Recomendo revisar o contrato e assinar o plano Enterprise.",
                  "Recomendo ler o livro X por 49 reais.",
                  "Recomendo ler o livro, que custa USD 20.",
                  "Sugiro rodar o build na Vercel com Node 22.",
                  "Sugiro rodar os testes em Python 3.13, que é mais rápido.",
                  "Recomendo fazer a prova de conceito com postgres.",
                  "Recomendo:\n* revisar o capítulo 3\n* usar Supabase",
                  "Recomendo:\n\n- revisar o capítulo 3\n\n- usar Supabase",
                  "Recomendo resolver a lista 2 usando numpy.",
                  "Recomendo ler as notas de versão do postgres 17.",
                  "Recomendo revisar o capítulo 3 ou usar supabase.",
                  "Recomendo rodar o build do Next 15.",
                  "Recomendo a teoria de que o bug é no cache.",
                  "Recomendo estudar kubernetes no lugar de docker swarm.",
                  "Recomendo estudar react porque é o mais usado no mercado.",
                  "Recomendo estudar react pois é o mais usado.",
                  "Sugiro estudar o plano pro da vercel.",
                  "Recomendo praticar com supabase.",
                  "Recomendo estudar kubernetes.",
                  "Recomendo ler os slides da Vercel.",
                  "Recomendo ler o material do Supabase.",
                  "Recomendo revisar o capítulo 3. Depois disso, use Supabase, que custa R$ 49.",
                  "Recomendo: rodar os testes.\n\nO Supabase é melhor que o Firebase.",
                  "O certo é rodar os testes da AWS Lambda.",
                  "Recomendo corrigir tudo do Supabase.",
                  "Recomendo abrir o PR do Supabase agora.",
                  "Recomendo rodar os testes antes de migrar.",
                  "Recomendo:\n- revisar o capítulo 3\n- usar Supabase",
                  "Recomendo revisar o código antes de migrar para Postgres 16.",
                  "Recomendo ler do cache Redis para cortar latência.",
                  "I suggest reading from the read replica.",
                  "Recomendo o estudo de caso da AWS sobre Aurora.",
                  "Sugiro revisar o cap. 3, depois migrar para o Next 15.",
                  "Recomendo revisar o capítulo 3 " + "x" * 700 + " e usar Supabase."):
            self.assertNotEqual(rec.verdict(s), {}, s)

    def test_tech_recommendations_with_a_source_pass(self):
        self.assertEqual(rec.verdict("Recomendo usar Supabase (https://supabase.com/docs)."), {})
        self.assertEqual(rec.verdict("Sugiro o plano Pro, que custa R$ 49 (https://example.test/pricing)."), {})
        self.assertEqual(rec.verdict("Recomendo atualizar: CHANGELOG.md:12 diz que a 2.1 corrigiu o vazamento."), {})

    def test_bare_claims_without_a_recommending_word_are_unchanged(self):
        # The hook keys on recommending words; a bare claim never fired and still does not.
        for s in ("O plano custa R$ 49.", "Próximo passo: revisar o capítulo 3.", "Faça os exercícios 1 a 5.",
                  "Rode os testes de novo."):
            self.assertEqual(rec.verdict(s), {}, s)

    def test_main_uses_last_assistant_message(self):
        out = run_main(rec, {"last_assistant_message": "Recomendo X.", "stop_hook_active": False})
        self.assertIn("additionalContext", out)

    def test_main_lets_the_second_stop_through(self):
        self.assertEqual(run_main(rec, {"last_assistant_message": "Recomendo X.", "stop_hook_active": True}), "{}")


class Backup(unittest.TestCase):
    def test_protected_names(self):
        self.assertTrue(bak.protected(Path("/x/bots/dev/AGENTS.md")))
        self.assertTrue(bak.protected(Path("/x/.claude/settings.local.json")))
        self.assertTrue(bak.protected(Path.home() / ".claude" / "skills" / "emode" / "SKILL.md"))
        self.assertFalse(bak.protected(Path.home() / ".claude" / "projects" / "a.jsonl"))
        self.assertFalse(bak.protected(Path("/x/src/app.py")))
        self.assertTrue(bak.protected(Path.home() / ".claude" / "projects" / "p" / "memory" / "MEMORY.md"))

    def test_backup_copies_the_file(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "AGENTS.md"
            src.write_text("v1")
            bak.BACKUPS = Path(d) / "backups"
            dest = bak.backup(src)
            self.assertEqual(dest.read_text(), "v1")


    def test_main_never_blocks_and_skips_tracked_files(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            bak.BACKUPS = Path(d) / "backups"
            self.assertEqual(run_main(bak, {"tool_input": {"file_path": str(Path(d) / "missing.md")}}), "{}")
            self.assertEqual(run_main(bak, "not a dict"), "{}")
            repo = Path(d) / "repo"
            repo.mkdir()
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            f = repo / "AGENTS.md"
            f.write_text("v1")
            subprocess.run(["git", "-C", str(repo), "add", "AGENTS.md"], check=True)
            run_main(bak, {"tool_input": {"file_path": str(f)}})
            self.assertFalse(bak.BACKUPS.exists())
            loose = Path(d) / "AGENTS.md"
            loose.write_text("v1")
            run_main(bak, {"tool_input": {"file_path": str(loose)}})
            run_main(bak, {"tool_input": {"file_path": str(loose)}})
            self.assertEqual(len(list(bak.BACKUPS.rglob("*AGENTS.md.*"))), 2)


def bash(cmd):
    return {"tool_name": "Bash", "tool_input": {"command": cmd}}


class ZshSplit(unittest.TestCase):
    def fires(self, cmd):
        self.assertIsNotNone(ptc.zsh_split(cmd), cmd)

    def silent(self, cmd):
        self.assertIsNone(ptc.zsh_split(cmd), cmd)

    def denies(self, cmd, name=None):
        hit = ptc.zsh_split(cmd)
        self.assertTrue(hit and hit[1], cmd)
        self.assertEqual(ptc.verdict(bash(cmd))["hookSpecificOutput"]["permissionDecision"], "deny", cmd)
        if name:
            self.assertEqual(hit[0], name)

    def warns(self, cmd, name=None):
        hit = ptc.zsh_split(cmd)
        self.assertTrue(hit and not hit[1], cmd)
        out = ptc.verdict(bash(cmd))["hookSpecificOutput"]
        self.assertNotIn("permissionDecision", out, cmd)
        self.assertIn("zsh-split:", out["additionalContext"])
        if name:
            self.assertEqual(hit[0], name)

    def test_a_keyword_before_the_command_word_still_denies_and_a_braced_default_is_one_word(self):
        self.denies('V="a b"; if x; then $V; fi', "V")
        self.denies('V="a b"; time $V', "V")
        self.silent('V="a b"; ${V:-#a}')

    # Reconstructions of the two rows in reverts.tsv dated 2026-10-28 (not the original commands).
    def test_incident_1_a_list_in_argument_position_warns(self):
        self.warns('R="170 171 173 174"; for n in $R; do :; done; gh pr close $R', "R")
        self.warns('export R="170 171"\ngh pr close $R --delete-branch')

    def test_incident_2_command_word_inside_dq_command_substitution_denies(self):
        self.denies('G="git -C /repo"; [ "$($G rev-parse HEAD^{tree})" = "$($G rev-parse main^{tree})" ] && echo SAME-TREE', "G")
        self.denies('G="git -C /repo"; [ "`$G rev-parse HEAD`" = x ]')
        self.denies('R="gh pr"; $R merge 170 --squash')

    def test_reviewer_cases_one_value_in_argument_position_warn_not_deny(self):
        for c in ('MSG="fix bug"; git commit -m $MSG', 'F="My File.txt"; cat $F', 'p="$HOME/My Docs"; ls $p',
                  'X="$(date) now"; echo $X'):
            self.warns(c)

    def test_deny_wins_over_an_earlier_warning(self):
        self.denies('A="x y"; G="a b"; echo $A; $G run', "G")

    def test_command_word_positions(self):
        self.denies('G="a b"; if $G x; then :; fi')
        self.denies('G="a b"; true && ${G} x')
        self.denies('A=1 G="a b"; A=2 $G x')
        self.warns('G="a b"; echo x$G')
        self.warns('G="a b"; env $G')

    def test_assignment_forms_and_expansion_forms(self):
        self.denies("local R='a b'; ${R} x")
        self.warns("export R='a b' && echo $R")
        self.warns('R+="a b"; for x in $R; do :; done')
        self.denies('R="a\tb"; $R')

    def test_deny_message_names_only_the_variable(self):
        fix = ('Fix: if it is one value, quote it: "$SECRETCMD"; if it is a list, use an array R=(a b) and "${R[@]}"; '
               "for a command, call it directly or use a function.")
        out = ptc.verdict(bash('SECRETCMD="rm -rf /tmp/x"; $SECRETCMD'))["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "PreToolUse")
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertEqual(out["permissionDecisionReason"],
            "zsh-split: $SECRETCMD holds a value with spaces and is the command word; zsh does not split it, so it runs as one "
            "command name (reverts 2026-10-28). " + fix)
        self.assertNotIn("rm -rf", json.dumps(out))
        out = ptc.verdict(bash('SECRETCMD="rm -rf /tmp/x"; ls $SECRETCMD'))["hookSpecificOutput"]
        self.assertEqual(set(out), {"hookEventName", "additionalContext"})
        self.assertEqual(out["additionalContext"],
            "zsh-split: $SECRETCMD holds a value with spaces and is used unquoted as an argument; zsh passes it as ONE "
            "argument, which is wrong if it is a list (reverts 2026-10-28). " + fix)
        self.assertNotIn("rm -rf", json.dumps(out))

    def test_quoted_or_array_or_split_forms_stay_silent(self):
        for c in ('G="a b"; echo "$G"', 'G="a b"; echo "${G}"', 'G="a b"; echo \'$G\'', 'G="a b"; echo ${=G}',
                  'G=(a b); echo ${G[@]} "${G[@]}"', 'G="a b"; echo "${G[@]}"', 'G=ab; echo $G', 'G="ab"; echo $G',
                  'G="a b"; echo $H', 'G="a b"; echo $GG ${GG}', 'echo $G; G="a b"', 'G="a b"; echo "x $G y"'):
            self.silent(c)

    def test_code_inside_single_quoted_shell_strings_stays_silent(self):
        self.silent("bash -c 'G=\"a b\"; $G x'")
        self.silent('G="a b"; sh -c \'echo $G\'')
        self.silent("awk '{print $G}' f; G=\"a b\"")

    def test_value_whitespace_counts_only_literal_text(self):
        self.silent('SHA="$(git rev-parse HEAD)"; git show $SHA')
        self.silent('SHA="`git rev-parse HEAD`"; git show ${SHA}')
        self.silent("SHA=\"${X:-}\"; git show $SHA")
        self.fires('P="$HOME/my dir"; ls $P')

    def test_reassignment_clears_the_name(self):
        self.silent('G="a b"; G=git; $G status')
        self.silent('G="a b"; G=(git -C x); ${G[@]} status')

    def test_escapes_comments_heredocs_here_strings(self):
        self.silent('G="a b"; echo \\$G')
        self.silent('G="a b"\n# call $G here\necho ok')
        self.silent('G="a b"; cat <<EOF\nuse $G here\nEOF\necho done')
        self.silent('G="a b"; cat <<-\'EOF\'\n\t$G don\'t\n\tEOF\n')
        self.silent('G="a b"; grep x <<< "$G"')
        self.silent('echo $((1<<2)); G="a b"; echo "$G"')

    def test_heredoc_commit_message_that_documents_the_rule_stays_silent(self):
        self.silent('git commit -m "$(cat <<\'EOF\'\nfix: zsh-split; G="a b" then $G is one word, don\'t do it `x`\nEOF\n)"')
        self.fires('git commit -m "$(cat <<\'EOF\'\nnote\nEOF\n)"; G="a b"; $G')

    def test_contexts_where_no_shell_splits_stay_silent(self):
        self.silent('G="a b"; B=$G/x; echo "$B"')
        self.silent('G="a b"; export B=${G}')
        self.silent('G="a b"; [[ $G == "a b" ]] && echo y')
        self.silent('G="a b"; case $G in "a b") echo y;; esac')
        self.silent('G="a b"; echo $(($G))')
        self.fires('G="a b"; [[ -n x ]]; echo $G')
        self.fires('G="a b"; [[ "$($G rev-parse HEAD)" == x ]]')

    def test_more_probes(self):
        for c in ('G="a b"; (( $G + 1 ))', 'G="a b"; echo "${G:-x}"', 'G="a b"; echo "$(echo "$G")"', 'G="a b"\nH=$G\necho "$H"',
                  'G="a b"; echo done # $G', 'MSG="fix a b"; git commit -m "$MSG"', 'G="a b"; echo $G[1]'):
            self.silent(c)
        for c in ('G="a b"; x=$(echo $G)', 'G="a b"; echo "$(echo $G)"', "G='a b'; echo $'x\\'y' $G",
                  'for f in a b; do G="x y"; echo $G; done', 'MSG="fix a b"; git commit -m $MSG', 'B="x y"; echo ${B}'):
            self.fires(c)
        self.silent('G="a b"; echo ${G:-x}')  # known miss: only $NAME and ${NAME} are modelled

    def test_review_findings_prefix_assignment_redirect_and_argument_words(self):
        for c in ('LC_ALL="en US" sort f; echo $LC_ALL', 'A=1 B="x y" cmd; echo ${B}', 'G="a b" cmd && echo $G',
                  'OUT="my dir/o.txt"; echo hi > $OUT', 'OUT="my dir/o.txt"; cat <$OUT; cat <<< $OUT',
                  'make CC="gcc -O2" all; echo $CC', 'docker run -e X="a b" img; echo $X'):
            self.silent(c)
        for c in ('G="a b"; echo $G', 'G="a b" ; echo $G', 'if true; then G="a b"; echo $G; fi', 'export A="a b" B=c; echo $A',
                  'local A="a b" B="c d"; echo $B', 'G="a b"; echo > f $G', 'G="a b"; echo x 2>&1 $G',
                  'true && G="a b" && echo $G', 'while read x; do G="a b"; echo $G; done'):
            self.fires(c)

    def test_parameter_length_is_not_a_comment(self):
        self.silent('echo "${#a}"\nG="a b"\n{ echo x; }\necho "$G"')
        self.fires('echo ${#R[@]}; R="gh pr"; $R merge 1')
        self.silent('G="a b"; echo "${#G[@]}" "$(( ${#G} + 1 ))"')
        self.fires('G="a b"; echo $(( ${#G} + 1 )); echo $G')

    def test_fail_open_and_speed(self):
        import time
        for c in ('G="a b" "', "G='a b", 'G="a b"; echo "$(', "$(((", "", None, 5, b"x"):
            self.assertIsNone(ptc.zsh_split(c), c)
        for p in ("not a dict", None, [], {"tool_input": None}, {"tool_name": "Bash"}, {"tool_name": "Bash", "tool_input": {"command": 5}}):
            self.assertEqual(ptc.verdict(p), {})
        start = time.monotonic()
        ptc.zsh_split('G="a b"; ' + "echo $(" * 3000 + "x" * 20000)
        ptc.zsh_split('G="a b"; ' + 'echo "a $G" \'x\' ' * 2000)
        self.assertLess(time.monotonic() - start, 1.0)
        start = time.monotonic()
        for _ in range(100):
            ptc.zsh_split('cd /repo && git status --short | head -20 && G="a b"; echo "$G" "$(git rev-parse HEAD)"')
        self.assertLess((time.monotonic() - start) / 100, 0.005)

    def test_main_prints_json_and_never_raises(self):
        self.assertIn('"deny"', run_main(ptc, bash('G="a b"; $G x')))
        warn = run_main(ptc, bash('G="a b"; ls $G'))
        self.assertIn("additionalContext", warn)
        self.assertNotIn("deny", warn)
        self.assertEqual(run_main(ptc, bash("ls")), "{}")
        self.assertEqual(run_main(ptc, "x"), "{}")


class NewMd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / "home"
        (self.home / "OpenBot" / "Agents" / "agent-x" / "notes").mkdir(parents=True)
        (self.home / "bots" / "b").mkdir(parents=True)
        import os
        old = os.environ.get("HOME")
        os.environ["HOME"] = str(self.home)
        self.addCleanup(lambda: os.environ.__setitem__("HOME", old) if old is not None else os.environ.pop("HOME", None))

    def write(self, path, content="x\n"):
        return ptc.verdict({"tool_name": "Write", "tool_input": {"file_path": str(path), "content": content}})

    def test_boss_note_at_agent_root_warns_without_denying(self):
        p = self.home / "OpenBot" / "Agents" / "agent-x" / "audit-bots.md"  # real old case: Boss note, no marker
        out = self.write(p)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "PreToolUse")
        self.assertNotIn("permissionDecision", out)
        self.assertEqual(out["additionalContext"],
            f"new-md: {p} is a new Markdown file outside notes/ and skills/. Edit the file that owns the topic instead; if a new "
            'file is unavoidable, put "(apagar depois de <date>)" in its first line and tell Enzo the path.')
        body = ptc.verdict({"tool_name": "Write", "tool_input": {"file_path": str(p), "content": "SENTINEL-BODY-42"}})
        self.assertNotIn("SENTINEL", json.dumps(body))
        self.assertIn("additionalContext", self.write(self.home / "bots" / "b" / "x.md")["hookSpecificOutput"])

    def test_silent_cases(self):
        a = self.home / "OpenBot" / "Agents" / "agent-x"
        for p in (a / "notes" / "audit-bots.md", a / ".claude" / "x.md", a / "skills" / "s" / "x.md", a / "tests" / "x.md",
                  a / "evals" / "x.md", a / "AGENTS.md", a / "CLAUDE.md", a / "README.md", a / "SKILL.md", a / "readme.md",
                  a / "x.txt", a / "x.md.bak", self.home / "other" / "x.md", Path(self.tmp.name) / "x.md"):
            self.assertEqual(self.write(p), {}, str(p))

    def test_marker_in_first_line_or_file_name_is_silent(self):
        p = self.home / "OpenBot" / "Agents" / "agent-x" / "audit-bots.md"
        for first in ("(apagar depois de 2026-12-10)", "# Audit (apagar depois de 2026-12-10)", "apagar-depois-de-2026-12-10"):
            self.assertEqual(self.write(p, first + "\nbody"), {}, first)
        self.assertNotEqual(self.write(p, "title\n(apagar depois de 2026-12-10)"), {})
        self.assertNotEqual(self.write(p, "(apagar depois de amanhã)"), {})
        self.assertEqual(self.write(p.with_name("audit apagar depois de 2026-12-10.md")), {})
        self.assertEqual(self.write(p.with_name("audit-apagar-depois-de-2026-12-10.md")), {})

    def test_existing_file_is_silent(self):
        p = self.home / "OpenBot" / "Agents" / "agent-x" / "old.md"
        p.write_text("old")
        self.assertEqual(self.write(p), {})

    def test_segment_check_ignores_the_tmp_dir_name_and_bad_input(self):
        self.assertEqual(self.write(self.home / "bots" / "b" / "notes" / "x.md"), {})
        for ti in (None, {}, {"file_path": 5}, {"file_path": ""}, {"file_path": str(self.home / "bots" / "n.md"), "content": 5}):
            ptc.verdict({"tool_name": "Write", "tool_input": ti})
        self.assertEqual(ptc.verdict({"tool_name": "Write", "tool_input": {"file_path": ""}}), {})



class Merge(unittest.TestCase):
    def test_every_template_hook_is_kit_owned_and_merge_is_idempotent(self):
        import re, subprocess
        tpl = (ROOT / "templates" / "claude-hooks.json.template").read_text()
        kit_src = (ROOT / "scripts" / "merge-claude-settings.py").read_text()
        for name in set(re.findall(r"([\w-]+\.py)", tpl)):
            self.assertIn(f'"{name}"', kit_src, f"{name} missing from KIT in merge-claude-settings.py")
        with tempfile.TemporaryDirectory() as d:
            kit = Path(d) / "kit.json"
            kit.write_text(tpl.replace("__CLAUDE_HOOKS_DIR__", "/h"))
            cur = Path(d) / "s.json"
            cur.write_text("{}")
            counts = []
            for _ in range(3):
                subprocess.run([sys.executable, str(ROOT / "scripts" / "merge-claude-settings.py"), "--kit", str(kit),
                                "--existing", str(cur), "--out", str(cur)], check=True)
                hooks = json.loads(cur.read_text())["hooks"]
                counts.append({k: len(v) for k, v in hooks.items()})
            self.assertEqual(counts[0], counts[2])


if __name__ == "__main__":
    unittest.main()
