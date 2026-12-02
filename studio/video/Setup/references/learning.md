# Feedback must reach the next edit

The job worklog is the production record. Capture actual feedback when it arrives, before the next revision: `feedback.py record <job> --quote '<actual words>' --trigger '<when it applies>' --behavior '<requested behavior>' --scope job|style`. The editor writes the command; the creator does not fill out a form.

Use job scope for a one-off cut, experiment, scene or source-specific choice. Use style scope when the creator describes how they want their videos or that named style to behave. Preserve whether the source is actual creator feedback, a self-caught bug or an assistant proposal. An explicit always request can be recorded with --always; never invent that authority. Match candidate keys by the underlying trigger/behavior, not loose text similarity.

Every record is durable in Projects/<job>/feedback.json. Style feedback is also written immediately to that selected style's structured learning and readable Learnings.md. It does not wait for final export. Repeating the same command is idempotent. A failed style write leaves the source journal available for a retry.

On resume, read the current feedback journal as well as the frozen context. Actual feedback for this job guides the revision without rewriting its accepted history or silently changing another active job. Record the concrete result using `feedback.py resolve <job> <id> --change ... --evidence <real-source-or-artifact>`. This binds actual changed bytes and distinguishes a requested preference from an implemented change; it does not fabricate visual/listening acceptance.

New jobs freeze the selected style's current evidence/candidates, readable learning and saved-animation catalog. Apply relevant requested preferences to the new plan. Distinguish recorded feedback, a resolved change and a validated final; a proposed mechanical/global rule is not yet a permanent contract. Keep other styles' raw feedback out. A candidate's recurrence counts independent creator jobs; two jobs or an explicit always request flags a promotion proposal. An actual existing creator authorization need not be asked twice, but no assistant proposal or silence becomes approval.

## Finish without dropping feedback

Prepare the normal learning-review.json with the actual approved final hash, honest draft-to-final summary and sourced corrections. `workflow.py finish ... --review learning-review.json --apply` automatically merges the captured journal even when a manually prepared correction list omitted it. Job-only choices stay local. Existing evidence is enriched with the final hash rather than duplicated, and a learning-receipt.json records evidence IDs, selected track, exact final and any still-open feedback.

The normal finish step saves the approved native artifact, writes/verifies learning, then safely clears known scratch. It does not add another approval stop. A failed learning/cleanup step leaves visible pending state and the final file remains usable. Retry the same finish command after repair. Do not call the process complete while write-back remains pending.

Use `feedback.py audit <job>` before reporting learning saved and when resuming a suspicious handoff. It reports feedback count, unresolved items, missing or mismatched style evidence, pending final write-back and the exact-final receipt. doctor.py also surfaces projects needing learning attention. A retained note is not evidence that a requested visual change was validated. Missing style evidence can be republished by retrying the original journal-backed record; do not silently replace the whole learning file.

Permanent style/rule changes remain scoped to the creator's actual approval and evidence. Retain source quotes and result pointers, run relevant checks, and record what was applied. Never broaden one style's taste to every style or rewrite an existing job's frozen context in the background.
