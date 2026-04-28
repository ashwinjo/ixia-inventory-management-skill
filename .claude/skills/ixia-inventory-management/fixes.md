# fixes.md — Ixia Skill Learned Corrections

**Read this file before executing any workflow or tool call.**
Apply every ACTIVE entry below before proceeding.
After execution, if you found a gap, append a new entry following the format below.

---

## Maintenance signal

If this file contains **10 or more ACTIVE entries**, surface this to the user unprompted:
> "fixes.md has accumulated N ACTIVE entries. Recommend a maintenance pass to propagate fixes into SKILL.md permanently."

---

## Protocol

### On skill invocation (BEFORE acting)
1. Read this file.
2. Scan all entries with status `ACTIVE`.
3. Apply each active fix during the current session — treat them as addenda to SKILL.md.

### When a gap is discovered (AFTER or DURING execution)
1. Identify: what went wrong, why, what the correct behavior is.
2. Append a new entry below (next sequential FIX-NNN number).
3. If the fix is structural (should always apply, not situational), also:
   - Edit the relevant section of `SKILL.md` or `references/workflows/*.md`
   - Mark the entry status as `PROPAGATED` and record where
4. If the fix patches a global agent behavior rule, also edit the relevant `rules/*.md` file in `~/.claude/`.

---

## Entry Format

```
### FIX-NNN · YYYY-MM-DD · STATUS
**Gap:** What failed or was missing during execution.
**Root cause:** Why it happened (tool contract misread, missing guard, wrong assumption, etc.).
**Fix:** Exact corrective behavior going forward.
**Propagated to:** `path/to/file.md` § Section name   ← only if STATUS = PROPAGATED
```

STATUS values:
- `ACTIVE` — apply this fix on every invocation until propagated
- `PROPAGATED` — already baked into SKILL.md or a workflow file; kept for audit trail
- `RETIRED` — no longer relevant (tool changed, workflow removed)

---

## Entries

<!-- New entries go below this line, newest last -->

