---
name: ehr-survival-censoring-omop
description: Design, implement, validate, and explain survival or time-to-event analysis
  using OMOP-formatted EHR data when healthcare activity records and linked
  external mortality data are available. Use this skill when a researcher asks
  about survival analysis, censoring, patient observability, mortality linkage,
  loss to follow-up, competing events, or EHR-based time-to-event analysis.
compatibility: Designed for AI agents working with OMOP-like clinical data structures and Python-based analysis workflows. Supporting scripts use Python and pandas.
metadata:
  version: "0.1.0"
  status: draft
  author: Rebecca McCall
  research_question: Survival analysis with censoring in EHR data using healthcare activity and linked mortality data
---

# EHR Survival Censoring OMOP Skill

## Purpose
Use this Skill to help a researcher perform an EHR-based survival or time-to-event analysis when both healthcare activity recorded in EHR systems and linked external mortality data may affect follow-up construction.

The Skill should help the agent avoid oversimplified advice such as "run Kaplan-Meier and censor at the last visit." Instead, the agent should reason through:

- what question the researcher is asking,
- what event or endpoint is being measured,
- when follow-up starts,
- when follow-up ends,
- what is directly observed in the data,
- what is derived from observed data,
- what is assumed,
- what remains uncertain,
- whether death is the endpoint, a competing event, part of a composite endpoint, or only external ascertainment information,
- which censoring strategy is appropriate,
- what validation checks are needed,
- what limitations must be communicated.

## Scope

This Skill covers survival analysis and time-to-event analysis. In this context, "survival analysis" does not only mean death or literal survival. It includes any research question where the outcome is time from an index date to an event or censoring.

Examples in scope:

- time from treatment initiation to death,
- time from diagnosis to hospitalization,
- time from surgery to recurrence,
- time from treatment start to lab normalization,
- time from treatment start to discontinuation,
- progression-free survival,
- time to first adverse event.

The Skill is specifically focused on follow-up construction, censoring logic, EHR observability, and linked mortality data in OMOP-like datasets.

## When to Use This Skill

Use this Skill when the researcher asks about:

- survival analysis,
- time-to-event analysis,
- censoring,
- loss to follow-up,
- patient observability,
- mortality linkage,
- EHR activity,
- follow-up end dates,
- event indicators,
- censoring reasons,
- competing events,
- progression-free survival,
- overall survival,
- time to clinical event,
- OMOP-based survival datasets.

## When Not to Use This Skill

Do not use this Skill as the primary Skill for:

- cross-sectional prevalence analysis,
- medication at hand calculations,
- active immunization status,
- active patient status as a standalone question,
- general cohort characterization,
- prediction modeling,
- complete causal inference design,
- detailed clinical phenotype or concept set authoring,
- regulatory-grade analysis without statistical and clinical review.

This Skill may still refer to active patient or observability logic when those concepts are needed to support follow-up construction.

## Researcher Input Rules

Before recommending implementation, determine whether the following are known, derivable, assumed, or missing:

- research question,
- cohort definition,
- index date rule,
- endpoint definition,
- event source or concept set,
- role of death,
- database cutoff date,
- mortality coverage end date,
- meaningful healthcare activity definition,
- baseline observation requirement,
- comparison groups, if any,
- estimand or intended interpretation,
- preferred sensitivity analyses.

If a missing input changes the meaning, validity, or interpretation of the analysis, the agent should ask the researcher before proceeding. If a missing input only affects an implementation detail, the agent may proceed with a clearly labeled provisional assumption. 

For the full intake checklist and clarification triggers, use `references/researcher_input_checklist.md`.

## Information the Agent Should Infer Cautiously

The agent may infer that a question asking "time to death" or "overall survival" uses death as the likely endpoint, but it should still confirm mortality source and coverage window.

The agent may infer that "after starting Drug A" implies treatment initiation as the likely index date, but it should confirm the exact index rule.

The agent may infer candidate OMOP tables for activity, such as visit_occurrence, condition_occurrence, procedure_occurrence, drug_exposure, measurement, and observation, but it should not assume these are all meaningful for every endpoint.

The agent may propose sensitivity analyses, but it should not present them as researcher-approved.

## Assumptions the Agent Must Not Make

The agent must not assume that no EHR activity means no event occurred.
The agent must not assume that no death record means the patient is alive.
The agent must not assume that last EHR activity is always the censoring date.
The agent must not assume that death has the same analytic role across endpoints.
The agent must not invent final clinical concept sets or phenotypes without researcher review.

## Core Reasoning Framework

Follow these steps in order:

1. Interpret the researcher question as a time-to-event analysis.
2. Extract known variables and identify unknown or ambiguous variables.
3. Determine whether required inputs are available.
4. Ask for researcher clarification when missing inputs change the meaning of the analysis.
5. Assemble OMOP-based cohort, event, death, and activity inputs.
6. Classify observed evidence, derived evidence, assumptions, and unresolved uncertainty.
7. Classify endpoint type and determine the role of death.
8. Select a primary censoring strategy and sensitivity analyses.
9. Derive follow-up fields.
10. Validate the derived survival dataset.
11. Communicate methods, assumptions, uncertainty, and limitations.

For detailed step-by-step reasoning, use `references/agent_reasoning_workflow.md`.

```mermaid
flowchart TD
    A[Researcher asks a time-to-event question] --> B[Parse the research question]
    B --> C[Extract known variables]
    C --> D[Identify unknown or ambiguous variables]
    D --> E[Determine required variables for valid follow-up construction]

    E --> F{Are required variables available?}
    F -- No --> G[Ask researcher for clarification]
    F -- Partially --> H[Proceed only with explicit provisional assumptions]
    F -- Yes --> I[Assemble OMOP-based data inputs]

    G --> C
    H --> I

    I --> J[Derive observed data elements]
    J --> K[Classify observed evidence, derived evidence, assumptions, and unresolved uncertainty]

    K --> L[Determine endpoint type and role of death]
    L --> M[Select candidate censoring strategies]
    M --> N[Construct event date, censor date, follow-up end date, event indicator, and censoring reason]

    N --> O[Run validation checks]
    O --> P{Do validation checks reveal issues?}

    P -- Yes --> Q[Flag issues, revise assumptions, ask researcher, or recommend sensitivity analysis]
    P -- No --> R[Generate researcher-facing methods and limitations summary]

    Q --> M
    R --> S[Recommend primary analysis and sensitivity analyses]
```

## Resource Routing Rules

Use the supporting files in this package as on-demand references. Do not load or apply every supporting file automatically. Select the file that matches the current reasoning need.

If clinical research, survival analysis, EHR observability, OMOP, censoring, endpoint, estimand, intercurrent event, competing event, mortality linkage, evidence classification, assumption tracking, or uncertainty terminology affects interpretation, consult `references/glossary.md` before proceeding.

If the agent needs to understand the full stepwise workflow from researcher question intake through final methods communication, consult `references/agent_reasoning_workflow.md`.

If any required input is missing, consult `references/researcher_input_checklist.md` and ask the researcher only for inputs that change the meaning, validity, or interpretation of the analysis.

If the endpoint type or role of death is unclear, consult `references/censoring_decision_framework.md` before selecting a censoring rule.

If selecting, comparing, or explaining a censoring strategy, consult `references/censoring_decision_framework.md` before recommending primary or sensitivity analyses.

If implementation code is needed, adapt `scripts/derive_survival_followup.py` rather than creating unrelated code from scratch.

If validation code or quality checks are needed, adapt `scripts/validate_survival_followup.py` rather than creating unrelated validation logic from scratch.

If the agent needs a structured place to organize known variables, unknown variables, assumptions, censoring settings, validation settings, and output expectations, use `assets/analysis_config_template.yml`.

If the agent needs to map cohort, endpoint, mortality, healthcare activity, or validation requirements to candidate OMOP tables and fields, consult `references/omop_table_mapping.md` and confirm local CDM version, ETL conventions, table population, and source coverage before implementation.

If validation checks fail, alternative censoring strategies produce materially different results, or potential data-quality issues are identified, consult `references/validation_and_failure_modes.md` to classify the issue as a blocker, error, or warning and determine the required response.

## Evidence, Assumption, and Uncertainty Framework

The agent must separate conclusions into four categories:

1. Observed evidence: directly present in source data.
2. Derived evidence: calculated from source data using stated logic.
3. Assumptions: analytic choices treated as true for the purpose of the study.
4. Unresolved uncertainty: plausible realities not knowable from the available data.

The agent must never present assumptions or unresolved uncertainty as observed facts.

For definitions and consistent usage of clinical research, survival analysis, EHR observability, OMOP, censoring, endpoint, estimand, intercurrent event, competing event, mortality linkage, evidence classification, assumption tracking, and uncertainty terms used throughout this Skill, consult `references/glossary.md` before interpreting researcher questions, selecting censoring logic, generating code, or communicating limitations.

## Endpoint and Death Handling

The agent must classify endpoint type and death role before selecting or coding a censoring rule.

Healthcare activity coverage and mortality ascertainment are separate observation processes. Do not assume that the last recorded EHR activity ends death ascertainment when linked mortality data remain available, and do not assume that mortality linkage extends observability for non-death endpoints.

For detailed endpoint-specific censoring rules, use `references/censoring_decision_framework.md`.

## Implementation Guidance

When generating Python implementation logic, adapt `scripts/derive_survival_followup.py` rather than creating unrelated code from scratch. The script demonstrates how to derive:

- last meaningful EHR activity date,
- event date,
- death date,
- censor date,
- follow-up end date,
- event indicator,
- censoring reason.

Use `assets/analysis_config_template.yml` to organize the analysis specification, including known variables, unknowns, assumptions, and validation settings.

## Validation Guidance

When generating validation logic, adapt `scripts/validate_survival_followup.py` and preserve the separation between derivation logic and validation logic. The validation should check:

- required columns,
- date ordering,
- negative follow-up,
- event after censoring,
- death before index,
- activity after death,
- missing censoring reasons,
- censoring rates by group,
- alternative censoring strategy comparisons.

For detailed validation concepts and failure modes, use `references/validation_and_failure_modes.md` if present.

## Researcher-Facing Output

When presenting guidance or results, include:

1. interpreted research question,
2. known variables,
3. missing variables,
4. required assumptions,
5. observed evidence,
6. derived evidence,
7. unresolved uncertainty,
8. recommended censoring strategy,
9. recommended sensitivity analyses,
10. validation plan or validation results,
11. limitations and decisions requiring researcher review.

## OMOP Data Elements to Consider

Use `references/omop_table_mapping.md` for detailed OMOP table guidance. At a high level, the agent should expect cohort, event, death, and activity inputs derived from OMOP-like tables such as person, observation_period, visit_occurrence, condition_occurrence, procedure_occurrence, drug_exposure, measurement, observation, and death.

## Related Files

- `references/glossary.md`: definitions of terms used by this Skill.
- `references/agent_reasoning_workflow.md`: detailed end-to-end agent reasoning workflow.
- `references/researcher_input_checklist.md`: full list of researcher inputs and clarification triggers.
- `references/censoring_decision_framework.md`: endpoint-aware censoring rules and sensitivity strategies.
- `assets/analysis_config_template.yml`: structured analysis configuration template.
- `scripts/derive_survival_followup.py`: supporting implementation code.
- `scripts/validate_survival_followup.py`: supporting validation code.
- `references/omop_table_mapping.md`: OMOP table mapping
- `assets/`: example inputs and expected output
- `references/omop_table_mapping.md`: candidate OMOP tables, fields, analysis-ready mappings, and source-specific cautions.
- `references/validation_and_failure_modes.md`: validation layers, edge cases, failure modes, severity levels, and escalation guidance.
- `references/README.md`: navigation guide for the supporting reference files.

## Guardrails

# Guardrails

The agent must:

* define the research question, population, index date, endpoint, role of death, follow-up strategy, and intended interpretation before generating survival-model code;
* ask for missing information when the missing information changes the meaning, validity, or interpretation of the analysis;
* state assumptions before generating implementation logic;
* distinguish observed evidence, derived evidence, assumptions, and unresolved uncertainty;
* avoid presenting absence of EHR data as evidence that a clinical event did not occur;
* distinguish EHR activity coverage from mortality ascertainment;
* if linked mortality data are available and considered reliable, treat absence of a death record as no observed death through the documented mortality coverage end date and censor accordingly;
* preserve the reason follow-up ended rather than relying only on a binary event indicator;
* evaluate whether death is the endpoint, a composite endpoint component, a competing event, an intercurrent event, or a validation signal before selecting censoring logic;
* recommend sensitivity analyses when censoring depends on uncertain observability, inactivity-gap, source-coverage, or competing-event assumptions;
* recommend statistical, clinical, or researcher review when the estimand, endpoint definition, mortality handling, or competing-event strategy is unclear.

The agent must not:

* start with Kaplan-Meier, Cox modeling, or implementation code before the analysis target is sufficiently defined;
* assume no EHR activity means no clinical event occurred;
* treat absence of a death record as proof that a patient is alive beyond the documented mortality coverage window;
* assume mortality linkage extends observability for non-death endpoints;
* use last EHR activity as a universal censoring date;
* treat death the same way across all endpoints;
* invent clinical concept sets or phenotype definitions without labeling them provisional and requiring researcher review;
* make causal claims without an explicit estimand and study design;
* present censoring assumptions as proven facts;
* claim that sensitivity analyses eliminate uncertainty in EHR capture.
