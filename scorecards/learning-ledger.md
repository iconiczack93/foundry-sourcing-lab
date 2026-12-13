# Foundry Learning Ledger (Anonymized Aggregate Outcomes)

One row per experimental round. A round counts as learning only when it tests a new hypothesis against a pre-registered gate and the outcome decides whether the change is kept. All counts below are strictly aggregate; no candidate profiles, names, or hiring rubrics are included.

| Round | Date | Hypothesis | Change Tested | Fresh Test | Aggregate Result | Kept? |
| --- | --- | --- | --- | --- | --- | --- |
| Packs 5-7 | Dec 5-10 | Narrow seam-patch rules fix prior-pack misses | +4 seam patches per sprint | Packs 5, 6, 7 | 60%, 60%, 60% exact; patches fired 0 times cold | No: narrow patching does not generalize |
| Astra R1-R4 | Dec 11 | Frontier code-reasoning model can trace patch authorship | Model swap for code-authorship track | Fictional GitHub packs | 7/12 (missing context), 12/12, 12/12 | Yes, for code-authorship verification |
| Return Ticket | Dec 11 | Tracing keyboard tests back to runtime patches finds hidden authors | New public Git discovery play | Live public GitHub repos | 3 hidden authors vs 0 (unequal query terms) | Retest with matched query terms |
| Pack 8 | Dec 11 | Reconstructing physical handoffs recovers more hits than v7 with no extra false positives | LOCARD v8 "Decision Trail" vs frozen v7 | 18 blinded paired outcomes | Correct 12/18 vs 10/18; hits 7/8 vs 5/8; false positives 5 vs 5; AUC 0.71 vs 0.61 | Yes: gate met (v8 becomes baseline) |
| Pack 9 | Dec 11 | Tracing resource-commitment authority cuts false positives without losing v8 hits | LOCARD v9 "Final Say" vs frozen v8 | 20 fresh paired cases | Correct 14/20 vs 13/20; hits 4/6 vs 6/6; false positives 4 vs 7; AUC 0.81 vs 0.78 | No: lost 2 hits; keep v8 |
| Pack 10 | Dec 11 | Withdrawing credit only when another party demonstrably controlled the choice cuts false positives | LOCARD v10 "Right of Reply" vs unchanged v8 | 40 fresh cases (20 per role) | Correct 21/40 vs 20/40; hits 7/7 vs 6/7; false positives 19 vs 19; AUC 0.82 vs 0.81 | No: false positives tied; keep v8 |
| Pack 11 | Dec 11 | v10 improves strong-yes ranking at scale while retaining Pack 10 hits | Rank and Retain scale comparison | 100 cases (50 per role) | Strong-yes AUC 0.753 vs 0.711; yes+maybe AUC 0.798 vs 0.792 | Ranking passed; joint gate failed on Pack 10; keep v8 |
| Sprint 13 Design | Dec 11 | Five independent evidence lenses survive wording/assignment shifts | Five Lenses v2 synthetic suite | 43 synthetic tests | 43/43 synthetic tests passed; no empirical replay | Design only; keep v8 |
| Twin Read v2 M2 | Dec 11 | Splitting thin-55 from capped-55 cuts false positives by 1/3 with zero lost hits across two isolated readers | LOCARD v11 "Split Ticket" vs v8 | 60 fresh cases, dual isolated rooms | Reader A FP 19 to 14 (lost 1 hit); Reader B FP 20 to 16 (lost 2 hits) | No: keep v8 |
| Clockwork v2 M2 | Dec 12 | Lighter reasoning effort saves 20% median time with >=95% agreement and zero lost protected facts | Ultra vs High vs Medium serial blocks | 9 fictional batches (3 matched blocks) | High saved 23.8%, Medium 27.0%, but each missed 1 performer (High also missed 1 use) | No: keep settings unchanged |
| Twin Read v3 | Dec 12 | Requiring explicit operational accountability removes 1/3 of false strong-yeses | LOCARD v12 "On the Hook" vs v8 | 52 paired cases, dual rooms | Stopped before grading (one second pass halted cleanly; zero retries) | No accuracy verdict; keep v8 |
| Two Acts v1 | Dec 12 | Isolated reader can run a bounded two-stage card and refuse unrelated inputs | Two-stage sequence check | 10 invented accounts, 2 fresh rooms | Both completed and refused outside input; 1 disputed code | Rehearsal passed on fictional inputs |
| Twin Read v4 | Dec 12 | Requiring shipper responsibility and border continuity cuts Logistics false positives by 1/3 | Route Owner v1 "At the Border" | 45 cases (15 strong, 30 other) | False alarms fell 6 to 3 and 7 to 2, but lost 1 and 3 hits | No: keep v8 |
| Work Sample v1-v2 | Dec 12 | Separating ownership, detail, scope, and explicit uncertainty reduces Watch noise | Paired uncertainty-aware prompt | 101 saved histories | Watches dropped 90 to 47; removing volume cap implied higher recall than capped list | Keep baseline; separate eligibility, unknowns, and capacity |
| Open Roles v2 | Dec 12 | Award-list queries uncover direct operations builders | Source-yield attribution check | 47 leads, 29 usable histories, 21 employer matches | 5 direct matches scored, 0 repeated screens; 2 screens worked at other employers | Separate discovery attribution from direct employment |

## Key Engineering Takeaways

1. **Baseline discipline beats ad-hoc patching:** LOCARD v8 ("Decision Trail") survived five consecutive challenger rounds (`v9`, `v10`, `v11`, `v12`, `Route Owner v1`) because every challenger either traded away true positives or failed to clear dual-reader reproducibility.
2. **Separate capacity limits from negative evidence:** Shortlist caps can mask documented work; eligibility, missing evidence, and review-queue capacity belong in distinct columns.
3. **Separate discovery source from employment attribution:** An award or directory query can surface strong builders via secondary links even when direct award-list hits yield zero matches.
