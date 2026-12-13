---
name: Forge Review
description: Run a local self-critique for a new build, changed decision rule or disputed improvement. Retrieve recurring failure patterns, design a counterexample, check paired regressions and restrict claims to the evidence. Use for on-demand development and audits. Never schedules work or changes operational decisions.
---

# Forge v1 “Proof Before Change”

Set F to the scripts directory of this skill. From the repository root, use `F=skills/forge-review/scripts`. All commands use Python 3 and local files. No additional software, credentials or network access.

## Before building

1. Read the current request and constraints. State one testable claim, its strongest alternative explanation and what result would refute it. Record the original success criteria before trying the change.
2. Use the closest risks from the [seven principles](references/principles.md). If the workspace has a classified mistake log, run the following with one or two relevant risk names. Without a tagged log, use the principles directly. Omit the risk names to see the two most frequently tagged classes.

```sh
F=skills/forge-review/scripts
python3 -B "$F/forge.py" before lessons.md comparison integrity
```

3. Inspect the referenced lesson lines. Adapt one proposed test to the actual claim. Write the expected result before running it. Include a paired control where an irrelevant change must leave the finding intact. For a new domain, invent a specific disproof instead of forcing an old example to fit. Keep identifiers and outcomes out of blind inputs.

The optional `lessons.md` input is a Markdown file you supply. This fictional example shows the heading and tag format.

```markdown
## Mistake log
### First trial
- A tied total hid a lost hit. <!-- forge:comparison -->
### Repeat
- The report changed after review. <!-- forge:integrity -->
```

## During review

Run an authorized check against the real artifact. Use a synthetic edge case to challenge the fix. If a change trades successes for losses, list both. A decline on a protected case needs investigation even when the headline improves. Keep original study criteria intact. A warning is diagnostic and cannot override a preregistered outcome. Never modify an earlier score or recommendation here.

For a method comparison use matching IDs, groups, reference labels, cohort and reader. Run each reader separately. With only totals, report possible loss ranges. Do not fill in identities or treat two readers as the two methods. See [commands and examples](references/usage.md) for exact inputs. For non-comparisons omit the packet. Keep private evidence local and use opaque codes. Never copy raw records into this skill.

## Before claiming success

Read back the result and hash the actual reviewed artifact. Complete the review note in the current build directory. Use the comparison packet when available.

```sh
python3 -B "$F/forge.py" review review.json result.md
python3 -B -m unittest discover -s "$F" -q
```

An unresolved outcome or a regression cannot support an unqualified improvement claim. Report the original result and what remains untested. The script checks structure and arithmetic. It cannot verify the honesty of the explanation, the origin of labels or the validity of a hiring decision.

For a new confirmed failure, capture what happened, cause, fix and a preventive check in the workspace mistake log. If the cause is unknown, record it as unresolved. Tag the relevant bullet once with a marker such as `<!-- forge:credit -->` under its own existing build heading. When a risk repeats, prefer a lasting regression test or a clearer existing principle over another narrow exception. Rerun the check on the fix. Do not erase the old miss.

Do not modify prior commitments, deploy rules, spend, schedule, send messages or start new research based on this skill. Follow existing permissions and separate processes for any skill revisions. A passing fixture or replay cannot prove better results on fresh work.
