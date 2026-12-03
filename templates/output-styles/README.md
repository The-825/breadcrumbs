# Output styles

Installable Claude Code output styles. An output style changes how the agent talks, for every reply in a session, without touching your rules file.

Assumes: Claude Code. Output styles are a Claude Code feature; other harnesses need the rule-block version in [skills/](../../skills/README.md) instead.

| File | What it does |
|---|---|
| [kiss.md](kiss.md) | K.I.S.S. (Keep It Simple System): replies for people who do not write code. Answer first, next step up top, no jargon, and an instruction not to drop a warning or number. The same rules as [skills/kiss-plain-language.md](../../skills/kiss-plain-language.md), which carries the swap table and examples. |

## Install

1. Copy the file into `.claude/output-styles/` in your project, or into `~/.claude/output-styles/` to use it everywhere.
2. Restart Claude Code.
3. Run `/output-style KISS` or pick it under `/config`. Either one saves the choice as `outputStyle` in `.claude/settings.local.json`. You can also set `"outputStyle": "KISS"` in a settings file by hand.

To turn it off, run `/output-style` and pick another style, or remove the `outputStyle` line.

Install behavior above is from the Claude Code output styles page (https://code.claude.com/docs/en/output-styles), read on 2026-12-03: the style name is case-sensitive and a value that does not match falls back to the default style, and style files are read at startup. Claude Code changes quickly, so check that page if a step does not work.

## What it changes and what it does not

It changes the words the agent says to you. `keep-coding-instructions: true` is set on purpose, so the agent keeps its normal engineering habits (scoping changes, checking its work) and only the voice changes. Set it to `false` only if you use the style in a session that does no coding at all.

It does not make an answer more correct. It applies to the main conversation and forks, not to subagents (same docs page). The docs also say `keep-coding-instructions` has no effect on the shorter system prompt, so it matters only on the full one.

`kiss.md` carries the same fourteen rules as the skill file, trimmed of the inline examples and swap table. If you change a rule in one, change it in the other.
