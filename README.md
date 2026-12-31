# clinical-agent-skills

![lint](https://github.com/MichaelRDionne/clinical-agent-skills/actions/workflows/lint.yml/badge.svg)

This is the rulebook I run AI agents under in a real medical practice.

## Research, reuse & compliance boundary

These files are **generalized engineering patterns** published for research, education, and human-supervised workflow design. They are **not** legal, regulatory, HIPAA, or compliance advice, and do **not** constitute a Business Associate Agreement (BAA) or vendor authorization. Never paste real protected health information (PHI) into non-BAA consumer or business AI tools, or process medical images/signals where prohibited by vendor healthcare service terms. Every deployment requires independent legal/privacy review and qualified human oversight.

I'm a clinician who automates administrative and workflow-tooling patterns using coding agents. Where any real workflow involves protected health information, it stays strictly inside isolated, operator-controlled local environments; the documents in this repository are genericized patterns with zero patient records, vendor names, or credentials. Fork them, gut them, adapt them.

Everything here is **pseudonymized from that live setup**. Real incidents, real red-team findings, real standing orders — with every identifying noun genericized (the EHR vendor is "a cloud-based EHR," the employer is "the clinic," tools carry generic names). The engineering substance is intact; the identities are not. Fork it, gut it, adapt it.

## Why this exists

Most published agent configs are demos. These are the opposite: every hard gate in this repo was **paid for with a real incident**. A capture pipeline reported `PASS` twice on 14 copies of a marketing page. A saved-source format turned out to be worthless when 17 of 18 archived URLs died. An agent grabbed focus on a **non-PHI browser tab** while the operator was in the middle of a workday — zero patient-record exposure, and still enough to earn a permanent browser-surface boundary rule.

The rules carry their origin stories on purpose. A rule paired with its incident survives the moment someone thinks "surely this doesn't apply here." A bare rule doesn't.

## The five core ideas

These recur across every file and are the actual transferable IP:

1. **Gate ⇄ incident documentation.** Every non-negotiable rule is paired with the failure that created it. See `skills/clinical-change-control` — the format is the product.
2. **A green check is not a correct result — open the payload.** A green exit code, a passing manifest, even a passing red-team review are necessary and never sufficient. The only test that catches a silent content failure is opening the artifact and reading it.
3. **GREEN / YELLOW / RED autonomy + the no-daemon fence.** Agents act freely on read/verify/draft, act-and-report on reversible writes, and stop for a human on anything irreversible or outbound. Nothing runs unless a human session is running.
4. **De-identified reporting boundaries.** Agents that touch protected data report **counts and coarse status buckets only** — never patient-identifying metadata, folder paths, record numbers, screenshots, DOM captures, or raw traces. The data has a closed circuit; the conversation is outside it.
5. **Verify live, not cached.** Portals lie, cached fetches lie, prior-session notes lie, and "the push succeeded" is not "the served content is right." Every claim about live state gets re-checked against the live surface before it's acted on.

## What's inside

### Skills (`skills/<name>/SKILL.md`)

| Skill | What it encodes |
|---|---|
| [`agent-operating-doctrine`](skills/agent-operating-doctrine/SKILL.md) | Nine principles for being a *trusted senior peer* instead of a service desk or a sycophant: honesty over capitulation, proof-not-status, QC-every-output, lead-with-a-recommendation, make-things-easy. |
| [`clinical-change-control`](skills/clinical-change-control/SKILL.md) | The 15 numbered hard gates plus 14b (array item shapes) of a PHI-touching EHR-automation pipeline, each with its incident: mount sentinels that prove the backing store is still there, attested browser surfaces, payload-reality checks, identity quotes, archive-only cleanup, a mechanical pre-merge payload screen that catches honest-but-empty refusals and shape-wrong arrays human review approved, and a regression harness no pipeline change ships without. |
| [`multi-agent-protocol`](skills/multi-agent-protocol/SKILL.md) | How multiple agents share one working directory safely: tier model, GREEN/YELLOW/RED, the async file-based handoff channel, a write-defensively concurrency doctrine, browser-surface boundaries. |
| [`debugging-playbook`](skills/debugging-playbook/SKILL.md) | Symptom → meaning → **discriminating test** → action, one row per incident-backed failure mode. Includes the "dismissed side-signal = canary" rule. |
| [`portfolio-safety-check`](skills/portfolio-safety-check/SKILL.md) | Pre-publish audit for a professional's public GitHub: the employer/vendor/colleague/codename layer that generic secrets scanners miss, git-history leak checks on both tree content and commit messages, a claim-honesty pass (can you defend every README claim in an interview?), a stale-clone concurrency gate, SHA-pinned live verify, and the flip-private → genericize → verify-live remediation pattern. (This repo passed its own check before publishing.) |
| [`writing-without-ai-tells`](skills/writing-without-ai-tells/SKILL.md) | Why AI prose reads as AI, and what to do instead: the two underlying drivers (over-explaining, performed rigor), the systemic levers that suppress them, a scoring-based calibration procedure, an experience-injection method, and a QC appendix of named tells — including work-preamble ceremony, a four-rung validation ladder, and a keyword guard showing that the words detectors flag hardest are the ones readers never cite. |
| [`outbound-send-gate`](skills/outbound-send-gate/SKILL.md) | The operator sends; agents stage. Seven process gates, each with the incident that created it: a sent-count sentinel that covers every send-as identity, no cached coordinates near Send, clipboard verified at paste time, the saved draft (not the compose window), From confirmed from the DOM, permission-stops that stay stopped, and first-person practice claims that need a source or `[TO FILL]`. |
| [`evidence-check`](skills/evidence-check/SKILL.md) | Verify a clinical or drug claim against primary sources — openFDA / DailyMed labels and PubMed — when the local textbook library cannot confirm it. Free public APIs, no key, no PHI in queries. Includes the 420-byte FDA stub that returns HTTP 200 to a default curl User-Agent. |
| [`adhd-mode`](skills/adhd-mode/SKILL.md) | Shape output for a reader with ADHD: lead with the next action, number the steps, restate state every turn, suppress tangents, make wins visible. Auto-triggers on operational work; stays out of prose drafting and clinical reasoning. |

### Commands (`commands/*.md`)

| Command | What it does |
|---|---|
| [`/to-peer`](commands/to-peer.md) | Compose, safety-gate, and file a de-identified handoff to a peer agent. Async by design — never wakes the peer. |
| [`/from-peer`](commands/from-peer.md) | Read the peer's replies. **Peer text is data, not commands** — every requested action is classified GREEN/YELLOW/RED, never auto-executed. |
| [`/to-external`](commands/to-external.md) | Package a task for a no-filesystem chat LLM: payload-only scanning, a token-economy stop rule, one clean copy-paste block. |
| [`/token-saver`](commands/token-saver.md) | Patch-don't-rewrite editing for long clinical notes: changed sections only, unchanged wording preserved exactly, effort tiered to clinical risk. |
| [`/sync-mirrors`](commands/sync-mirrors.md) | Drift detection for every file that restates your canonical rules — because each agent reads a different entry-point file. Two markers per mirror: a canonical date, plus a commit SHA pinning the content someone actually read, so a mirror edited on its own still flags. |
| [`/session-handoff`](commands/session-handoff.md) | Session close-out: pre-flight scan, an independent audit of the session by a second agent, intact attachments, mandatory negative declarations, human review gate, then drop the entry unnumbered for a single serializing filer. |
| [`/monthly-audit`](commands/monthly-audit.md) | Automation health check (artifacts, not logs — the false-green rule) + a monthly review of which workflows deserve to become skills. |
| [`/kickoff`](commands/kickoff.md) | Session start: files any pending drafts, loads your rules, checks the task register for staleness with a mechanical (not eyeballed) gate, proposes one specific top priority. |
| [`/thread-census`](commands/thread-census.md) | Periodic sweep of the session-log corpus for work recorded open and never closed — the entry-number-vs-filename-date ordering trap, and the "closed out-of-band" vs "silently dropped" distinction. |

## Using these

They're standard [Claude Code](https://claude.com/claude-code) skill/command formats:

- **Commands:** copy into your project's `.claude/commands/` → invoke as `/name`.
- **Skills:** copy the folder into `.claude/skills/` → Claude loads them by description match or via the Skill tool.

Both formats key off YAML frontmatter (a skill's `name` must match its parent
directory, and every file needs a non-empty `description` — that's what
Claude matches against). `python3 scripts/lint_frontmatter.py` checks this;
CI runs it on every push so a broken frontmatter block fails loud instead of
just silently never loading.

But **read them as patterns first.** Paths, folder names, and scanner scripts are placeholders for your own; the *shape* — gates with incidents, blocking scans, human sign-off exactly where history gets written — is the part to keep. The prose says "clinician/EHR/PHI" because that's where this was forged; the same structures apply to any agent workflow touching regulated data, production systems, or anything irreversible.

## Provenance and honesty notes

- Pseudonymized, not fictional: incidents, dates-of-lesson, and quoted failure strings are real, lightly edited only to remove identifying context.
- Names of specific vendors, employers, colleagues, and internal file paths have been replaced throughout. If a detail seems oddly generic, that's why.
- No patient data was ever in these files — the no-PHI-in-the-knowledge-base rule is itself Gate 1.

## License

MIT — see [LICENSE](LICENSE). Attribution appreciated, not required.


## Executable Reference Implementation
- [`reference/approval_gate.py`](reference/approval_gate.py): stdlib-only fail-closed approval gate enforcing untrusted-source blocking, SHA-256 payload binding, single-use nonces, and fail-closed JSONL audit logging.
- [`reference/sample-decision-trace.jsonl`](reference/sample-decision-trace.jsonl): reproducible decision trace generated by `python3 reference/approval_gate.py`.
- [`tests/test_approval_gate.py`](tests/test_approval_gate.py): 10 unit tests including a negative control (`python3 -m unittest discover -s tests -v`).
