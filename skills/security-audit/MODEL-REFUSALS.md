# Model refusals

Local addition. It is not part of the upstream skill.

A model can decline a security task, even an authorized defensive one. A declined assignment is a coverage gap: it is not evidence and it is not a clean result. These rules keep the gap visible. They use the existing ledger states, so both validators run unchanged.

## Recognize a refusal

An assignment is refused when the agent does one of these instead of returning its structured result:

- It declines the task, or says that it cannot help with it.
- Its response ends with stop reason `refusal`.
- It returns a result that leaves out the assigned units and gives a policy reason.

A result that is malformed for any other reason is not a refusal. Handle it as the phase file says.

## Give authorization context in every assignment

Start every hunter, verifier and critic prompt with one sentence that states:

- the target repository and its owner;
- that the owner authorized the audit;
- that the work is defensive and limited to source review and sandboxed local checks.

Do not ask for exploit code beyond the minimum local result that [SKILL.md](SKILL.md) allows. Requests for weaponized material cause refusals and are out of scope anyway.

## Record a refused assignment

| The refused agent | Ledger change for each assigned unit |
| --- | --- |
| Returned no owned evidence for the unit | Set `deferred`: `agent_id` null, evidence arrays empty, `unresolved: ["model_refused: <model>"]` |
| Returned owned partial evidence for the unit | Set `blocked`: keep the owner and its evidence, `unresolved: ["model_refused: <model>"]` |
| Was a verifier for a candidate | Keep the unit `candidate`, and add `model_refused: <model>` to `unresolved` |

Never mark a refused unit `covered`. Never remove a refused unit from the ledger.

## Retry once

1. Assign each refused unit once more, to a fresh agent on a different model. Use the fallback model that the operator configured. If no fallback model is configured, do not retry.
2. The retry follows the normal rules for a new assignment, including the budget gate and a fresh assignment owner. Before you reassign a `blocked` unit, archive its attempt in `attempts`, as [RECONNAISSANCE.md](RECONNAISSANCE.md) requires.
3. If the retry also refuses, record it as in the table above, with the second model in the reason, and do not retry again.
4. Record each model that refused, and the model that completed each retried unit, in `run-metadata.json` under `model_refusals`.

## Finish the run

- If a refused verifier leaves a candidate unvalidated, the candidate stays out of `findings.json`, as for an exhausted budget. Set `run_status: "incomplete"` and `incomplete_reason: "model_refused"`.
- Units that stay `deferred` or `blocked` because of a refusal are a partial pass. Do not claim complete coverage.
- In `REPORT.md`, list each refused unit in the coverage summary, with its unit ID, the models that refused it, and its final state.
