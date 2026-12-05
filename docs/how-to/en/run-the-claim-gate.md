# How to run the claim gate

Check that every measured number published in this repository still matches the private engine source.

## Prerequisites

- Python 3.12 on PATH.
- A checkout of this repository.
- A checkout of the private engine at the default path, or an explicit path to it. The gate reads engine source; that source is not published here.

## Steps

1. Open a shell at the repository root.

2. Run the gate with the default engine path:

   ```powershell
   python scripts/verify_docs_claims.py
   ```

3. If the engine lives elsewhere, set the environment variable before the run. In PowerShell:

   ```powershell
   $env:ENGRIX_REPO = "D:\path\to\engrix-agent"
   ```

   In a POSIX shell:

   ```bash
   ENGRIX_REPO=/path/to/engrix-agent python scripts/verify_docs_claims.py
   ```

4. Read the measured block. It opens with the line `=== measured from engine source ===`. It lists the values the gate derived from the engine: tool counts, category counts, file and line counts, and AST-derived metrics.

5. Read the labeled check lines. Each one starts with `OK` or `FAIL` and names the claim it tests. A `FAIL` line also carries a detail string with the expected value.

6. Read the summary line. It has the form `checks=N passed=N failed=N`, where `N` is the number of checks the gate ran. The next line is `RESULT: ALL CLAIMS MATCH`.

7. Check the exit code. Zero means every claim matched. One means at least one check failed.

## Expected result

The measured block appears first. Every check prints `OK`. The summary line has the form `checks=N passed=N failed=0`, followed by `RESULT: ALL CLAIMS MATCH`. The process exits with code 0.

The exact value of `N` depends on the engine checkout. The gate counts the checks it actually runs, so do not expect a fixed number of lines. Read the shape of the output, not a memorized count.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `FATAL: engine source not found` and exit code 2 | The engine checkout is not at the default path | Set `ENGRIX_REPO` to the real checkout path and rerun, or move the checkout to the default path |
| A `FAIL` line with a detail string | A published page disagrees with the engine | Read the label and the detail, find the page that cites the claim, and update it in both editions |
| An `ImportError` traceback from the engine bootstrap | The engine checkout is incomplete, or its virtualenv is missing | Complete the checkout or create the virtualenv, then rerun the gate |
| A stale-looking failure, such as a count mismatch | The engine changed and the page did not | Update the citing page in the same commit as the engine change, in both editions |

## See also

- [Documentation standard](../../DOCS-STANDARD.md)
- The decision "the gate decides the numbers" (ADR-0017, English and Indonesian editions) — when prose and measurement disagree, the gate wins
- [Verify a claim by hand](../../tutorials/en/verify-a-claim.md)
