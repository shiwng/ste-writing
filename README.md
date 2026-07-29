# ste-writing

An installable Claude Code skill that rewrites prose into ASD-STE100 Simplified Technical English.

Aerospace maintenance manuals solved the AI slop problem in 1986. The fix was a controlled
language: a fixed dictionary, one meaning per word, active voice, and a hard sentence-length cap.
This skill packages the mechanical part of that standard so an agent can apply it, and ships a
linter so you can measure the result.

It applies to documentation, READMEs, pull-request text, error messages, release notes,
changelogs, and comments. It does not apply to code, identifiers, or command syntax. Do not use
it for marketing copy or essays. STE strips voice on purpose.

## Install

Clone into your skills directory:

```
git clone https://github.com/1fc0nfig/ste-writing.git ~/.claude/skills/ste-writing
```

Or clone anywhere and symlink:

```
git clone https://github.com/1fc0nfig/ste-writing.git ~/dev/ste-writing
ln -s ~/dev/ste-writing ~/.claude/skills/ste-writing
```

For a single project, use `.claude/skills/ste-writing` in the repo instead.

The skill loads on the next session. It needs Python 3 for the linter and nothing else.

## Use

Ask for it by name, or let the description trigger it:

```
/ste-writing rewrite CONTRIBUTING.md
make this README sound less like AI
clean the slop out of this PR description
```

## Modes

| Mode | For | Behavior |
|---|---|---|
| strict | procedures, runbooks, safety text, error messages | every rule, both length caps |
| STE-flavored | READMEs, PR descriptions, docs | sentence, paragraph, and voice discipline, no dictionary lockdown |

STE-flavored is the default. Strict applies when the text tells a person what to do.

## The linter

`scripts/ste-lint.py` checks the machine-checkable subset. It is deterministic and has no
dependencies. The score is violations per 100 words, and lower is cleaner.

```
python3 scripts/ste-lint.py your-draft.md
cat draft.md | python3 scripts/ste-lint.py
```

A file argument prints one summary line per file and accepts globs. Piped input prints full JSON:
per-check counts, per-100-word rates, the longest sentence, and sample hits.

Lint a draft, apply the skill, then lint again. The delta between the two scores is the signal.
Do not chase a score of zero. A quoted error string or a proper noun can trip a check and still
be correct.

Checks: long sentences, semicolons, contractions, passive voice, "-ing" main verbs,
nominalizations, phrasal verbs, banned words, marketing adjectives, hedges, long paragraphs, and
em dashes.

## Results

From the upstream experiment, 6 writing tasks by 4 conditions, measured as violations per 100 words:

| Condition | Claude Sonnet | gpt-5.5 |
|---|---|---|
| baseline | 4.36 | 3.54 |
| banned-words list | 4.21 (-3%) | 2.14 (-40%) |
| Orwell's 6 rules | 2.48 (-43%) | 1.69 (-52%) |
| STE skill | 1.12 (-74%) | 1.76 (-50%) |

A writing system cuts slop by half or more on every model tested. A banned-words list is the
least reliable fix. See `references/experiment-results.md` for the full run and
`references/before-after-samples.md` for real output.

## Changes from upstream

This repository packages the upstream skill file as an installable skill. The rules are the
original work. The changes are:

1. Repository layout: `SKILL.md` at the root, the linter under `scripts/`, and the test data
   under `references/`.
2. Frontmatter: added `allowed-tools` and widened the description so the skill triggers on more
   phrasings.
3. Banned the em dash and the en dash. The upstream file notes that STE does not ban them and
   leaves the choice to you. This install makes the choice, because the em dash is a reliable
   AI tell.
4. Documented the linter inside `SKILL.md`. Upstream documents it in the README only, so an
   agent that reads the skill file never learns the tool exists.
5. Stated a default mode.

## Scope limits

The mechanical rules are lintable, and they are what removes slop. Full STE also needs human
judgment: the right technical noun, and whether a sentence makes good sense. A checker cannot
certify that. This skill fixes the FORM of slop. It cannot make a hollow paragraph true.

This is not a certified ASD-STE100 checker.

## Credits

The skill, the linter, and the experiment data are the work of
[Ege Çelebi (@woosal1337)](https://github.com/woosal1337).

- Source: [woosal1337/blog, `videos/ep01-the-cure-for-ai-slop`](https://github.com/woosal1337/blog/tree/main/videos/ep01-the-cure-for-ai-slop)
- Video: [The cure for AI slop is a 1986 aircraft manual](https://www.youtube.com/watch?v=uJblcC4lKYw)
- Standard: [ASD-STE100](https://asd-ste100.org), free after registration

## License

MIT. See `LICENSE`. The upstream copyright is intact, and the modifications carry a second notice.
