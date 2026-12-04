Assumes the pre-push hook from this kit (`ci-kit/prepush/`) is installed. Paste everything between the markers into your rules file.

<!-- prepush-review:begin -->
## Review before the push

- A `claude/`, `codex/` or `gemini/` branch with a diff over 10 lines cannot be pushed until a reviewer that did not write it has recorded a clean receipt for those exact changes.
- Start a fresh reviewer agent (a subagent, Codex, or a peer thread) for that. It records its own verdict with `review_gate.py record --reviewer <its own name> --kind agent --session <its run id> --verdict clean`, with no human step. That is standing authority; do not ask the owner to type it.
- The author never records its own review and never picks a reviewer name to get past the check. `record` refuses a reviewer that matches an author of the commits, and a clean receipt requires a matching local audit entry. These fields give the claimed identity. Use a separate reviewer-owned record to verify who actually reviewed the diff.
- Fix every P1 and P2 the reviewer reports, then ask again. Code changed after the review needs a new one; a rebase does not.
- `PREPUSH_REVIEW_SKIP=1` is a loud one-time bypass for the owner, not a workaround for a slow reviewer.
<!-- prepush-review:end -->
