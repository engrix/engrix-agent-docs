# How to propose a decision record

Add a decision record that satisfies the repository standard and appears in the document map.

## Prerequisites

- Read section 4 of the [documentation standard](../../DOCS-STANDARD.md).
- Know the next free ADR number. List the records in `docs/decisions/en/` to find it.

## Steps

1. Pick the next free number in `docs/decisions/en/`. Numbers have four digits, are never reused, and records are never deleted.

2. Create the file under `docs/decisions/en/`. Name it `ADR-`, then the four-digit number, a hyphen, and a short kebab-case title, ending with `.md`. The existing `ADR-0001-one-process-architecture.md` shows the pattern.

3. Fill the required sections in this order: Status, Date, Decided by, Context, Options considered, Decision, Consequences, and See also. Use the exact section names from the standard.

4. Write at least two options under Options considered. Give each option a plus and a minus.

5. Write Consequences with two lists. Label one "Better" and the other "Worse". Neither list may be empty.

6. Keep one decision per file. If the record holds two decisions, split it into two files with two different numbers.

7. Mirror the record into `docs/decisions/id/`. Use the same number, the same date, the same status value, and identical numbers inside both editions. Only the title slug may differ.

8. Add the record to `docs/index.md` under Decisions, with one sentence that says what was decided.

9. Run the structural check from the repository root:

   ```powershell
   python scripts/check_docs_structure.py
   ```

10. Fix every issue it reports before opening the pull request.

## Expected result

The structural check passes with no reported issues. The new record appears in the map under Decisions. Its Indonesian mirror carries the same number, date, and status.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| A check reports a missing section | The section name does not match the standard | Rename the section to the exact name used in section 4 of the standard |
| A check reports that the two editions differ | A number or the date drifted between editions | Compare the two files field by field and make them identical in both editions |
| A check reports a broken link | The target file name is wrong | Correct the file name in the link, then rerun the check |

## See also

- [Documentation standard](../../DOCS-STANDARD.md)
- [ADR-0001: one process serves everything](../../decisions/en/ADR-0001-one-process-architecture.md)
