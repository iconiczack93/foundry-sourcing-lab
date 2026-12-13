# Running Forge

Use only de-identified, authorized local inputs in the current build folder. Keep the original evidence and the outputs separate. Save the comparison as JSON, never execute its contents. Use a single stable, opaque ID per unit and short non-identifying group codes.

## Compare two methods on the same material

```sh
python3 -B "$F/forge.py" compare pair.json
```

This invented example catches a hidden tradeoff. Both methods have one hit. One hit disappeared while a different one was recovered.

```json
{
  "old":{"reader":"A","target":"reference1","cohort":"trial1","method":"original","items":[
    {"id":"a","group":"g","actual":1,"prediction":1},
    {"id":"b","group":"g","actual":1,"prediction":0}]},
  "new":{"reader":"A","target":"reference1","cohort":"trial1","method":"proposed","items":[
    {"id":"b","group":"g","actual":1,"prediction":1},
    {"id":"a","group":"g","actual":1,"prediction":0}]}
}
```

A value is 0, 1 or null. Include every unit, using null for unknown evidence. Every ID must appear exactly once in both arms. Duplicate IDs, mismatched reference labels or changed groups are errors. Reconcile reader and version labels against the original receipt before constructing the packet. Shared labels alone cannot prove that sources match.

The old and new totals include only complete pairs. The unknown count is the number of incomplete pairs. New false positives count previously correct negatives that broke. New total false positives include the errors that stayed wrong. A known loss is flagged even if other outcomes are unresolved. A gain is descriptive, with no automatic release or statistical guarantee.

## When only totals are available

Use only for identical populations with a fixed binary target and complete outcomes. The arguments are size, reference positives, old hits, new hits, old false positives, new false positives.

```sh
python3 -B "$F/forge.py" bounds 18 8 5 7 5 5
```

In this example, between zero and one prior hits could have disappeared. For a pool of P positives, the exact minimum lost is max(0, old hits minus new hits), and the maximum is min(old hits, P minus new hits). Apply the same logic to the negative class. Bounds show what the counts allow. Names, reasons and paired outcomes remain unknown.

## Bind a self-review to a specific artifact

Record the claim, alternative, challenge and expected result before testing. Store each review beside its build. A hash identifies the bytes reviewed. It cannot establish when a prediction was made. Use the original sealed plan for a formal trial.

```sh
shasum -a 256 result.md pair.json
python3 -B "$F/forge.py" review review.json result.md --packet pair.json
```

Replace the two hash fields with the corresponding lower-case 64-character digests. Omit both the comparison hash field and the packet argument for a non-comparison. The example describes invented data.

```json
{
  "risk":"comparison",
  "basis":"fixture",
  "claim":"The change retains every prior hit.",
  "alternative":"A recovered hit replaces a lost one.",
  "challenge":"Compare the two items after reversing row order.",
  "prediction":"One hit disappears while the total remains fixed.",
  "observation":"One hit was lost and one was recovered.",
  "limitation":"Two invented items test arithmetic only.",
  "result":"failed",
  "artifact_sha256":"replace with result digest",
  "comparison_sha256":"replace with packet digest"
}
```

The result describes the claim under challenge. Use held, failed or unresolved. The evidence basis is fixture, replay, fresh or inspection. Exit code 2 indicates invalid inputs, 1 flags a regression, failure or unresolved result, and 0 indicates the check ran without such an alert. A tie, an unsupported group or a replay still limits the conclusion. A fresh gain always needs a check against the original success criteria.
