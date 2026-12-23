# Ledger template

The head is written by hand once; the tool appends round lines and amendments, and never parses a line it did not write.

## Head

```
# <Readable title> (<year>)
topic: <topic>   branch: <branch>   base: <commit>
checkout: <path> (made by build | handed)
```

## Lines

`<time>` is `YYYY-MM-DD HH:MM ±hhmm`, from the tool or, by hand, the clock in the writing command (2026-09-23): bash `$(date '+%Y-%m-%d %H:%M %z')`, PowerShell `$((Get-Date -Format 'yyyy-MM-dd HH:mm zzz') -replace ':(?=\d\d$)')`. A hand-written line, its commit IDs abbreviated, stays within 200 characters; a reason passed to the tool stays within 130, and the tool refuses a longer one. Longer detail goes in a file the line names.

A hand-written line never starts with a shape the tool writes: `<kind> r<n> <lane>:`, `author r<n>:` or `amendment <k>:` (field audit, 2026-09-23).

`"<his words>"` is Brandon's own text as typed; relayed, `Brandon` becomes `Brandon via delegator`, the quote kept; delegated, `delegator for Brandon, <how>, "<his delegating words>"` replaces `Brandon, "<his words>"` (2026-09-28).

The hand-written shapes:

- The handoff facts: `- <time> handoff: <branch, base, finish rule, report destination>`.
- The go: `- <time> go: Brandon, "<his words>"` (or `pre-approved handoff`).
- The spec's approval: `- <time> spec approved: Brandon, "<his words>"`.
- A build step: `- <time> step 03: <commit>, <tests: red then green | green: <reason>>`.
- A probe result: `- <time> probe <C<n> or a short name>: <held | refuted>, <how: the source, the api-validator or his run>[, Brandon, "<his words>"]` (driver rule 7).
- A small change: `- <time> small: <base>..<head>, <n> lines in <k> files[ and <t> test files], no API, hook, handler, timing, combat, taint, secret, login, payment or access change, pre-review clean` (`build`, "Bounded work").
- The fix-now Minors of a last-look PASS: `- <time> minor fix: <PASS head>..<head>, <IDs>, checks green` (`debate`, "The Fable looks").
- A decision on a finding: `- <time> decision <ID> (<kind> r<n> <lane>): <fix | ride | known limit[ as R<k>] | accepted as R<k> | change the approach>, Brandon, "<his words>"`, with a known limit as `templates/brief.md`, Rules, defines it, and `<ID>` carrying its site when it has more than one (`F3 site 2`). A ride on the reviewer's triage ends `<lane> triage` instead. A Minor, graded so on the reviewer's finding line, that the session or the author chose to fix or to close as a known limit ends `session`; one Brandon ruled is `known limit as R<k>` and ends with his words. A last-look known limit names its closer and the triage apart: `known limit, session (<lane> triage: ride)` or `(<lane> triage: fix now)`.
- A known limit the user can see, in a project with no list: `- <time> known limit: <ID or site>, <short form>, full text: <where>`, in place of the list line and with no commit. The short form is a few words; `<where>` is the spec's Goal sentence for a design-time limit, or the reply path and finding ID for a gate-time one. A known limit whose result nothing shows has only its `decision` line, in any project.
- A waiver: `- <time> waiver: <the stand-in, his reading of the spec, or a claim to probe>, Brandon, "<his words>"`.
- An owed look: `- <time> owed: <the look or check>, <why>, <what clears it>`.
- A skipped chain slot: `- <time> skip: <lane> <kind> slot, <pre-flight failed | head refused | no verdict after a rerun | codex unavailable | driver's model>` (`debate`, "If codex is unavailable").
- A gate result: `- <time> gate <name>: <commit>, <green | red: reason>`.
- A smoke: `- <time> smoke: <commit>, <pass | fail: reason>, Brandon, "<his words>"`.
- The finish: `- <time> finish: <stop and report | merged <commit> | PR <url>>`.
