# Verify a claim by hand

In this tutorial we verify one published number by hand, then confirm it with the gate. We use the registered-tool count as our single scenario. We end with one outcome: the two numbers agree and the gate reports success.

## Scenario

The reference page publishes a registered-tool count. The engine pins an expected count in one constant. We read both, run the gate, and compare them. We change nothing.

## Steps

### Step 1

We open [the tool system reference](../../reference/en/tool-system.md). We find the registered-tool count in the opening paragraph and in the arithmetic line. We note that number.

### Step 2

We open the engine file `backend/src/engrix/tools/registry_check.py`. We find the constant `EXPECTED_REGISTRY_COUNT`. The comment above it records the lineage of earlier pin values. We note that the constant is a pinned contract, not a live measurement. It changes only when someone edits that one file.

### Step 3

We run the gate from the repository root:

```powershell
python scripts/verify_docs_claims.py
```

We find the label in the output that reports the registered-tool count. The gate derives that value from the live registry. It does not read the constant and it does not read the page.

### Step 4

We compare the number from Step 1 with the measured value from Step 3. In this scenario they are the same. The pinned constant from Step 2 agrees with both.

### Step 5

We read the last line of the gate output. It says `RESULT: ALL CLAIMS MATCH`. We check the exit code and see zero.

## Expected result

The published count and the measured count agree. Every check prints `OK`. The gate prints `RESULT: ALL CLAIMS MATCH` and exits with code 0.

## What this does not prove

The gate checks the numbers it knows about. A number that the gate does not check is a number nobody verified. Before publishing such a number, we either add a check for it to `scripts/verify_docs_claims.py` or we remove the claim.

The pinned constant is not proof either. It is a contract that a human edits. The gate is what re-derives the value from source.

## See also

- [How to run the claim gate](../../how-to/en/run-the-claim-gate.md)
- The decision "the gate decides the numbers" (ADR-0017, English and Indonesian editions) — when prose and measurement disagree, the gate wins
