# Implementation in a service: proposed feasibility protocol

**Status:** proposal for institutional discussion. No approved pilot, confirmed partner, recruited sample or demonstrated effectiveness.

## Evaluation question

Is it feasible to integrate collaborative crisis planning, post-crisis review and explicit follow-up into a mental health service while preserving people's choices and privacy?

## Stages

| Stage | Deliverable | Condition for proceeding |
|---|---|---|
| 1. Preparation | Scope, service, coordination, resource map and local law | Institutional lead identifies required approvals, risks and resources |
| 2. Co-design | Tools reviewed with people with lived experience, clinical team and legal support | Review language, accessibility, consent and boundaries |
| 3. Simulation | Fictional pathways, responsibilities and verified contacts | Correct problems before involving real people |
| 4. Pilot | Approved protocol; predefined period, eligibility and data collection | Obtain applicable approvals; voluntary participation; do not alter access to care |
| 5. Evaluation | Aggregate feasibility report, barriers, unintended effects and changes | Independent review and reasoned decision to continue, revise or stop |

Adapt the pathway to existing services; Anchor must not create a parallel urgent response system. The service remains responsible for care. The team should establish a way to report problems and specify in advance who may stop the pilot because of risk, privacy breaches or excessive burden.

Before stage 4, document the review using the [independent review worksheet](revisao-independente.md), including fictional simulations and resolution of critical failures.

## Prepare measurement

1. Define the eligible population, period, counting rule, internal source and cut-off before collection. Distinguish people from crisis episodes.
2. Choose applicable indicators. Record eligible, positive, negative and insufficient-information counts; document exclusions separately.
3. Report raw counts and the documented proportion (positive/eligible). Report unknown counts explicitly. A zero denominator means not calculable.
4. Examine people's experience, non-participation, usability barriers, continuity problems, workload and unintended effects. Do not treat participation or refusal as a clinical outcome.
5. Avoid comparisons between services or periods without comparable context. Improved documentation alone cannot demonstrate clinical improvement or fewer crises.

### Classify each observation

- Positive: sufficient evidence that the documentation criterion is met.
- Negative: sufficient evidence that the documentation criterion is not met within the defined period and scope.
- Unknown: insufficient information to decide. A documentation gap may prevent verification of whether an action occurred.
- Ineligible: exclude only for a predefined and documented reason; do not confuse this with missing information.

Positive, negative and unknown must sum to the eligible count. A person can contribute to person-level indicators and multiple episodes to episode-level indicators; do not sum these denominators.

The report shows the documented positive proportion and information coverage (positive plus negative, divided by eligible). It also shows an arithmetic possibility range: if all unknown observations were negative, the lower bound would be positive/eligible; if positive, the upper bound would be (positive + unknown)/eligible. This is neither a confidence interval nor an estimate of effectiveness.

**Synthetic example, no real data:** 10 eligible observations, 6 positive, 2 negative and 2 unknown. Documented positive proportion: 60%; coverage: 80%; possible range: 60–80%. Do not infer that 40% did not receive care.

[Indicator register](../../registry/indicators.csv) · [Aggregate counts template](../../registry/pilot-counts-template.csv) · [Care process review](auditoria.md) · [Local adaptation](adaptacao-local.md)

The counts file is an empty template. Use a copy within the authorised institutional environment. Do not upload real data to GitHub, even pseudonymised. Before releasing aggregated figures, review re-identification risk and apply local small-cell suppression rules.

## Local validation of counts

From the repository's local copy, run this command with the path to a private copy of the template:

```sh
python3 scripts/pilot-report.py /private/path/counts.csv --lang en
```

The program validates IDs and count totals, reports documented proportions, coverage and arithmetic limits arising from unknown observations; marks zero denominators and incomplete templates. It does not transmit data, store results or implement small-cell suppression. Keep the report in the authorised environment.

## Final decision

Report reach, resources, protocol deviations, limitations, problems, participants' contributions and proposed changes. Without project-specific data, do not claim reductions in admissions, self-harm or mortality. A feasibility evaluation cannot replace effectiveness research.
