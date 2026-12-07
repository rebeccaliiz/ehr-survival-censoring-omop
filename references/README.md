# Reference Files

## Purpose

The `references/` directory contains detailed reasoning resources for the EHR Survival Censoring OMOP Skill.

These files support progressive disclosure:

1. The agent first uses the metadata and instructions in `SKILL.md`.
2. `SKILL.md` identifies the current reasoning need.
3. The agent opens only the reference file relevant to that need.
4. The agent applies the detailed guidance without treating every reference as required for every task.

The reference files are explanatory and decision-oriented. They are not executable code.

## How the Agent Should Use This Directory

The agent should not load all references automatically.

The agent should:

* follow the high-level workflow in `SKILL.md`,
* identify the current question or decision,
* open the matching reference,
* return to `SKILL.md` for the next workflow step,
* use scripts only when implementation or validation code is needed,
* state any assumptions or unresolved uncertainty introduced while applying a reference.

## Reference Inventory

### `glossary.md`

#### Use when

Use when terminology affects:

* interpretation of the research question,
* study design,
* endpoint definition,
* role of death,
* censoring logic,
* EHR observability,
* mortality linkage,
* evidence classification,
* assumption tracking,
* uncertainty communication.

#### Contains

Definitions and consistent usage for terms including:

* survival analysis,
* time-to-event analysis,
* estimand,
* endpoint,
* event,
* index date,
* follow-up,
* censoring,
* informative censoring,
* intercurrent event,
* competing event,
* composite endpoint,
* observability,
* mortality linkage,
* observed evidence,
* derived evidence,
* assumption,
* unresolved uncertainty.

#### Do not use it to

* select a censoring strategy by itself,
* define a clinical phenotype,
* determine data completeness.

---

### `agent_reasoning_workflow.md`

#### Use when

Use when the agent needs the detailed end-to-end workflow from researcher question intake through final communication.

#### Contains

* question interpretation,
* extraction of known and unknown variables,
* readiness assessment,
* clarification logic,
* OMOP-based data assembly,
* evidence and assumption classification,
* endpoint and death-role classification,
* follow-up construction,
* validation,
* researcher-facing communication.

#### Do not use it to

* replace endpoint-specific censoring decisions,
* replace executable implementation or validation code.

---

### `researcher_input_checklist.md`

#### Use when

Use when required information is missing, ambiguous, or insufficient to proceed safely.

#### Contains

Questions covering:

* research objective,
* cohort,
* index date,
* study dates,
* endpoint,
* death,
* mortality data,
* healthcare activity,
* censoring,
* comparison groups,
* estimand,
* validation expectations.

#### Required behavior

Ask the researcher only for information that changes the meaning, validity, implementation, or interpretation of the analysis.

The agent may propose provisional assumptions for lower-risk implementation details, but must label them clearly.

---

### `censoring_decision_framework.md`

#### Use when

Use after the agent has identified:

* endpoint type,
* role of death,
* available mortality data,
* meaningful EHR activity definition,
* database cutoff,
* mortality coverage end date.

Use it to:

* select a primary censoring strategy,
* compare candidate strategies,
* recommend sensitivity analyses,
* explain tradeoffs,
* distinguish mortality, encounter-dependent, composite, and competing-event settings.

#### Do not use it to

* invent missing endpoint definitions,
* assume mortality completeness,
* select a causal estimand without researcher input.

---

### `omop_table_mapping.md`

#### Use when

Use when the agent needs to identify which OMOP tables and fields may support:

* cohort construction,
* index date derivation,
* event ascertainment,
* mortality ascertainment,
* healthcare activity derivation,
* covariates,
* data quality checks,
* source metadata.

#### Contains

Mappings for:

* `PERSON`,
* `OBSERVATION_PERIOD`,
* `DEATH`,
* `VISIT_OCCURRENCE`,
* `VISIT_DETAIL`,
* `CONDITION_OCCURRENCE`,
* `PROCEDURE_OCCURRENCE`,
* `DRUG_EXPOSURE`,
* `MEASUREMENT`,
* `OBSERVATION`,
* optional note and episode information,
* vocabulary and metadata tables.

It also explains how to transform OMOP records into simplified cohort, event, death, and activity extracts.

#### Required behavior

Treat table mappings as candidate sources. Confirm local CDM version, ETL conventions, table population, data coverage, and phenotype logic before implementation.

---

### `validation_and_failure_modes.md`

#### Use when

Use when the agent needs to:

* design validation checks,
* interpret validation output,
* classify blockers, errors, and warnings,
* identify edge cases,
* compare alternative censoring assumptions,
* decide when expert review is required.

#### Contains

* configuration validation,
* schema checks,
* identifier checks,
* timeline checks,
* event and death validation,
* activity and observability validation,
* censoring checks,
* group-level comparisons,
* sensitivity analyses,
* manual timeline review,
* failure mode matrix,
* validation report structure.

#### Relationship to code

Use this reference to understand and extend `../scripts/validate_survival_followup.py`.

The reference explains why checks are needed. The script demonstrates how selected checks may be implemented.

## Recommended Routing Sequence

The typical sequence is:

```text
Researcher question
    ↓
agent_reasoning_workflow.md
    ↓
researcher_input_checklist.md, if inputs are missing
    ↓
glossary.md, if terminology affects interpretation
    ↓
censoring_decision_framework.md
    ↓
omop_table_mapping.md
    ↓
analysis_config_template.yml
    ↓
derive_survival_followup.py
    ↓
validation_and_failure_modes.md
    ↓
validate_survival_followup.py
    ↓
Researcher-facing methods and limitations summary
```

This sequence is not mandatory for every request. The agent should open only the files needed for the current task.

## Reference Selection Matrix

| Agent need                            | Reference to use                  |
| ------------------------------------- | --------------------------------- |
| Understand a term                     | `glossary.md`                     |
| Follow the complete reasoning process | `agent_reasoning_workflow.md`     |
| Determine what to ask the researcher  | `researcher_input_checklist.md`   |
| Select or explain censoring logic     | `censoring_decision_framework.md` |
| Map analysis concepts to OMOP         | `omop_table_mapping.md`           |
| Design checks or interpret failures   | `validation_and_failure_modes.md` |

## Relationship to Other Package Files

### Root `SKILL.md`

`SKILL.md` is the primary agent instruction and routing file.

It should:

* define scope,
* provide the concise workflow,
* specify guardrails,
* route the agent to these references,
* define the expected researcher-facing output.

Detailed logic should not be duplicated unnecessarily between `SKILL.md` and the reference files.

### `assets/analysis_config_template.yml`

The configuration template provides a structured place to record:

* known variables,
* missing variables,
* assumptions,
* endpoint settings,
* mortality settings,
* censoring strategies,
* validation expectations.

References explain how to make decisions. The configuration records those decisions.

### `scripts/derive_survival_followup.py`

This script provides implementation scaffolding for deriving:

* event date,
* death date,
* last meaningful activity,
* censor date,
* follow-up end date,
* event indicator,
* censoring reason.

### `scripts/validate_survival_followup.py`

This script provides executable validation scaffolding.

Use `validation_and_failure_modes.md` to interpret, extend, and communicate its checks.

### Root `README.md`

The root README is written for the human reviewer. It explains the package, files, chosen question, and review order.

This reference README is written primarily to explain how the agent should navigate the `references/` directory.

## Duplication Rules

To keep the Skill concise:

* Put the short operating rule in `SKILL.md`.
* Put detailed reasoning in the relevant reference.
* Put structured settings in `assets/analysis_config_template.yml`.
* Put executable logic in `scripts/`.
* Put package-level reviewer guidance in the root `README.md`.

Do not copy the full censoring framework into `SKILL.md`.

Do not copy the complete researcher checklist into `SKILL.md`.

Do not copy Python implementation into a reference file.

Short reminders and routing statements may be repeated when they help the agent select the correct resource.

## Source and Assumption Discipline

Each reference should distinguish:

* general methodological guidance,
* OMOP conventions,
* local dataset facts,
* provisional assumptions,
* researcher-confirmed decisions.

The agent must not treat general reference guidance as proof of local data quality or completeness.

Examples:

* An OMOP table definition does not prove that the table is populated.
* An observation period does not prove complete capture.
* A death table does not prove complete mortality ascertainment.
* A recommended inactivity gap does not make that gap clinically correct.
* A candidate concept set does not make an endpoint valid.

## Maintenance Rules

When updating the package:

1. Update `SKILL.md` routing if a reference is added, removed, or renamed.
2. Update this README inventory.
3. Keep relative file paths valid.
4. Avoid references to files that do not exist.
5. Update version metadata when logic changes materially.
6. Keep reference files focused on one primary purpose.
7. Preserve the distinction between implementation and validation.
8. Document any source-specific assumptions introduced into the references.

## Expected Agent Behavior

After consulting a reference, the agent should be able to state:

* why the reference was needed,
* what decision it informed,
* what information was still missing,
* what assumptions were introduced,
* whether researcher confirmation is required,
* what the next workflow step is.

The reference directory should improve reasoning quality without allowing the agent to hide assumptions behind generic methodology.
