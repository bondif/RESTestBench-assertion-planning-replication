# Confirmatory protocol: quote-gated oracle generation for REST tests

Protocol v1 frozen before the confirmatory Groq calls: 2026-10-05.

### Amendment 1 — data-file inventory correction (2026-10-05 20:12 UTC)

After the first service's model calls began but before any model outputs or
test outcomes were inspected, a programmatic inventory found 29 NestJS
requirement files in the checked-out benchmark snapshot, although its README
and paper report 26. The actual snapshot contains 63 FastAPI, 29 NestJS, and
14 TodoApp JSON files (106 total). No requirement was added or removed from
the implementation's input; the confirmatory count is corrected from 100 to
103 after the predeclared ID-1 exclusion. This amendment corrects descriptive
sample size only; prompts, endpoints, outcomes, hypotheses, exclusions, and
analysis remain unchanged. Per-run manifests retain the upstream commit and
input hashes.

### Amendment 2 — specification-only generation setup (2026-10-05)

The first generation-only attempt for NestJS/TodoApp produced no tests because
the upstream runner unnecessarily starts each service and invokes its reset
script before non-interactive generation. A second attempt was stopped after
13 NestJS requirements when the repeated reset/start path proved excessively
slow and conflicted with an unrelated host MySQL port. No TodoApp outputs and
no NestJS execution outcomes were produced by that attempt. The partial Groq
traces are retained and explicitly treated as discarded diagnostics. For all
generation-only phases, the adapter now bypasses service start/stop/reset
operations: generation is non-interactive and consumes only the public
requirement and OpenAPI specification, so these operations cannot affect the
prompts or results. The three service-specific prompts, model settings,
requirements, and execution/evaluation procedures are unchanged. During
execute/evaluate phases the actual service and benchmark reset behavior remain
required. This operational amendment follows inspection of the first
FastAPI results and is disclosed rather than represented as fully
preregistered.

### Amendment 3 — isolated NestJS database host port (2026-10-05)

The NestJS service maps its container database port 3306 to host port 3307,
which is already occupied by the unrelated `ensapp-db` container. To avoid
stopping or modifying that service, the study uses a separate Compose file
that maps the benchmark's MySQL container to host port 13307. The benchmark
application still connects to MySQL on the same internal container port 3306;
the NestJS API remains on port 3000. This host-only mapping is an execution
environment accommodation and does not change service code, data, prompts, or
outcomes.

### Amendment 4 — TodoApp build-cache reset behavior (2026-10-05)

The first TodoApp execution attempt exposed root-owned `bin/` and `obj/`
artifacts created by its container build, which prevented the upstream reset
helper from overwriting those generated files. For TodoApp execution only, the
adapter restores all pristine source files while excluding `bin/` and `obj/`
build caches. Those directories are compiler outputs rather than application
source; the generated test and service are still run normally, and source
mutations are still reset between benchmark cases. This changes no requirement,
prompt, test code, model setting, or score rule. The failed setup attempt is
retained as a diagnostic and is excluded from analysis.

## Research question

Does a two-stage assertion-planning workflow improve REST API tests over direct
generation, and does requiring exact requirement quotations add benefit over
an otherwise matched two-stage assertion-plan control?

This is an independent method evaluation on the public RESTestBench benchmark,
not a claim that the NAT2TEST legacy parser is improved. RESTestBench is used
because it exposes executable services, precise/vague requirement variants,
and requirement-linked mutants. The primary endpoint is therefore measured by
running tests, not by model self-assessment or reference-frame similarity.

## Design

- Dataset: all requirement files in the checked-out snapshot except
  requirement ID 1 in each service (103 items total). The study author opened FastAPI
  requirement 1 while inspecting the benchmark before this protocol was
  frozen; the same ID is omitted in every service to avoid selective exclusion
  rules. No sampling or prompt tuning based on benchmark outcomes.
- Factors: (a) direct generation, two-stage generation without quotation
  checking, and quote-gated two-stage generation,
  (b) precise vs. vague text, and (c) Groq-served model.
- Models: `openai/gpt-oss-120b` and `qwen/qwen3.8-27b`; inference only, no
  fine-tuning or weight updates.
- Pairing: all three methods see the same service OpenAPI specification and
  requirement. Generation does not query a running SUT; all methods use the
  same downstream evaluator and mutant set.
- Temperature: 0. Completion cap: 1,500 tokens for direct generation and
  600 tokens for the plan plus 1,500 for test code in both two-stage arms.
- Direct baseline: RESTestBench's published single-step zero-shot prompt,
  retaining its instruction to make assertions strict/specific.
- Two-stage control: first produce a JSON plan containing candidate
  assertions; the second prompt generates pytest using that plan, with no
  quotation field or evidence check.
- Quote-gated intervention: the same two-stage structure, but each planned
  assertion also contains an exact verbatim requirement quotation. A
  deterministic lexical gate discards items without an exact substring match.
  This gate checks traceability text, not whether the quoted evidence logically
  entails the assertion. OpenAPI may select paths, methods,
  schemas, and setup values, but cannot authorize assertions about behavior
  absent from the natural-language requirement. No SUT responses are shown to
  either method during generation.

## Outcomes and analysis

Primary: per-requirement requirement-based mutation score (mutants killed /
all requirement-linked mutants; tests failing on valid get zero), with two
planned paired contrasts: two-stage vs. direct, and quote-gated vs. two-stage.
Report service-stratified scores and requirement-cluster bootstrap 95%
intervals for each difference. Quote-gated vs. direct is a secondary combined
contrast.

Co-primary safety outcome: false-failure rate on the pristine service (number
of generated tests failing pristine / number generated). Also report syntax
validity, test-generation cost, latency, killed/missed/skipped mutant counts,
and performance separately for precise and vague requirements. Models are
strata, not independent requirement samples. A quote-gated mutation-score
superiority claim requires a 95% interval above zero for quote-gated vs.
two-stage and a false-failure risk-difference upper 95% bound no greater than
+5 percentage points. Otherwise report no demonstrated improvement or a
trade-off.

No human labeling, synthetic labels, or LLM-as-judge scoring is used. The
quote gate is not a semantic entailment verifier. Raw
Groq requests/responses, usage metadata, test sources, service/mutant outcomes,
versions, and checksums will be retained. Credentials are never written to the
artifact. The shared Groq expenditure hard stop is $20 including the earlier
NAT2TEST pilot; this experiment's runner reserves a conservative upper-bound
cost before every call and halts when the cap would be exceeded. All three
arms use the same model per comparison; the quotation field is the only
intended difference between the two two-stage arms.

## Exclusions and limitations

Requirement ID 1 in all three services is excluded from confirmatory analysis
for the disclosed design-stage inspection. Failed API requests are reported
and not silently retried; malformed/empty outputs remain failed test artifacts.
This benchmark is three systems, and Groq is one serving provider. Outputs are
single draws at temperature zero; a full stochastic stability analysis is out
of scope. RESTestBench has an AGPL-3.0 license; redistribution must respect
that license and upstream attribution. The earlier NAT2TEST RBUFFER results
remain exploratory pilot evidence and are not pooled into this confirmatory
study.

### Operational amendment 5: narrowly scoped HTTP 429 recovery

During Qwen quote-gated precise FastAPI generation, Groq rejected 25 requests
with HTTP 429 (token-per-minute limit): eight assertion-plan calls and 17
planned-code calls. These are provider failures rather than model completions.
Before inspecting outcomes for this condition, the protocol was amended for a
single recovery attempt per affected request only. Existing successful plans
are reused verbatim for the 17 code-stage failures; the eight failed plan calls
are each repeated once, followed by their code-stage call. Prompts, model,
temperature, completion caps, benchmark inputs, and method are unchanged. The
recovery applies a four-second minimum interval between calls, records original
and recovery traces separately, and makes no further retry after a second
failure. All retry status and costs remain included in the analysis and budget.

### Operational amendment 6: terminate timed-out test process groups

During execution, process inspection showed that the public benchmark's
`subprocess.run(..., shell=True, timeout=60)` could terminate its shell while
leaving the pytest child alive. An orphaned test could therefore overlap the
next mutant execution. To prevent contamination, the study runner now executes
the same test command in a dedicated POSIX process group and kills the entire
group on timeout. The upstream checkout remains unchanged; prompts, generated
tests, service reset/mutation procedure, and score definitions are unchanged.
Because previous execution runs used the upstream timeout behavior, any
condition with a recorded timeout must be rerun under this amendment before it
is included in confirmatory comparisons. Run configurations and the
pre-rerun aggregate analysis remain in the result root; affected service-level
execution/evaluation files are replaced in the canonical run directory by the
corrected rerun, identified by the `timeout-group-v2` run configuration. The
superseded service-level files are not used in confirmatory estimates. The
previous statement that all original execution outputs were retained was
inaccurate and is corrected here.

### Operational amendment 7: generation-attempt audit

The completed trace audit found 2,070 successful API responses and 51 failed
attempts. Failures occurred in four model/method/variant conditions: GPT-OSS
direct/precise (16: eight invalid-header errors, seven HTTP 403 responses, one
URL error), GPT-OSS two-stage/vague (one timeout and one URL error), Qwen
two-stage/precise (eight HTTP 429 responses), and Qwen quote-gated/precise
(25 HTTP 429 responses, handled under amendment 5). The traces also contain
67 above-design API attempts concentrated in GPT-OSS direct/precise (42) and
Qwen quote-gated/precise (25). All attempts are retained in error/response
traces, and successful-response usage totals include repeated successes; the
saved generated test for each case is the output of the latest successful
response available when the condition was executed. No attempt was removed
based on its test outcome. This departs from the nominal one-/two-call
single-draw design and is a limitation; the logged attempt traces, including
failures, are part of the artifact. Response-usage costs sum to $10.83447,
whereas the budget ledger records $10.81109; the $0.02338 discrepancy is
resolved conservatively by reporting the higher trace-summed value. Including
the prior pilot gives $11.83763, below the authorized $20 ceiling.

### Analysis amendment 8: enforce the full requirement denominator

A post-run audit found that the earlier analysis code only counted requirement
records present in evaluator output, despite the frozen protocol requiring all
103 eligible requirements per condition. The analyzer was corrected to load
the roster from the pinned benchmark snapshot and add zero-scored rows for any
missing generation/evaluation. All reported estimates were recomputed; the
final dataset has 12 conditions × 103 requirements = 1,236 rows. This restores
the prespecified denominator and changes no outcome definition or exclusion.
