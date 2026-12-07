# Agent Reasoning Workflow

## Overview

This reference describes the reasoning process an AI agent should follow when helping a researcher construct a survival or time-to-event analysis using OMOP-formatted EHR data and linked external mortality data.

The goal is to prevent the agent from jumping directly from a researcher question to code. The agent must first determine what is known, what is missing, what can be derived from the data, what must be assumed, and what remains uncertain.

## Step 1: Interpret the Researcher Question

The agent should begin by rewriting the researcher's question in structured terms.

Example question:

> Compare overall survival after initiation of Drug A versus Drug B among patients with disease X.

When the agent encounters terminology that affects study design, endpoint definition, censoring logic, mortality handling, EHR observability, OMOP data interpretation, validation, assumptions, or uncertainty communication, it must use `references/glossary.md` to apply definitions consistently before proceeding.

Structured interpretation:

- analysis type: time-to-event analysis,
- population: patients with disease X,
- exposure groups: Drug A and Drug B,
- index date: treatment initiation,
- endpoint: death,
- endpoint type: mortality endpoint,
- likely analysis: comparative survival analysis,
- death role: primary endpoint.

The agent should confirm whether the question is truly time-to-event. If the question does not involve time from an index date to an event or censoring, this Skill should not be used as the primary Skill.

## Step 2: Extract Known Variables

The agent should identify variables explicitly stated or strongly implied by the researcher.

Common known variables:

- disease or condition,
- treatment or exposure,
- comparator,
- endpoint name,
- desired time horizon,
- study population,
- study period,
- data source,
- analysis objective.

The agent should record these in the structure provided by `assets/analysis_config_template.yml`.

## Step 3: Identify Unknown or Ambiguous Variables

The agent should identify variables that are missing, ambiguous, or unsafe to infer.

Common unknowns:

- exact cohort definition,
- OMOP concept sets,
- index date rule,
- event definition,
- role of death,
- mortality source,
- mortality coverage end date,
- EHR data cutoff date,
- baseline observation requirement,
- meaningful healthcare activity definition,
- inactivity gap,
- treatment switching logic,
- discontinuation logic,
- estimand,
- sensitivity analysis requirements.

The agent should distinguish between variables that are:

1. required before analysis,
2. derivable from data,
3. safe to assume provisionally,
4. unsafe to assume.

## Step 4: Determine Minimum Required Inputs

The agent should not proceed with implementation unless it can define:

- who enters the cohort,
- when each patient enters follow-up,
- what event is being counted,
- where that event can be observed,
- how death should be handled,
- what data cutoff dates apply,
- how censoring will be determined,
- how assumptions will be validated or stress-tested.

If any of these are missing, the agent should ask the researcher or proceed only with explicitly labeled provisional assumptions.

## Step 5: Decide Whether to Proceed, Ask, or Make a Provisional Assumption

Use this decision logic:

If missing information changes the meaning of the analysis, ask the researcher before proceeding.

If missing information affects implementation but not the core meaning of the analysis, proceed only with a provisional assumption and clearly label it.

If missing information creates a high risk of invalid inference, stop and request clarification.

Examples requiring clarification:

- unclear endpoint,
- unclear index date,
- unclear role of death,
- unknown mortality coverage end date,
- unknown data cutoff,
- no definition of meaningful healthcare activity,
- implied causal comparison without estimand.

Examples where a provisional assumption may be acceptable:

- default activity tables for exploratory logic,
- default inactivity gap for sensitivity analysis,
- draft censoring reason categories,
- example validation checks.

## Step 6: Assemble OMOP-Based Data Inputs

After required inputs are sufficiently specified, the agent may assemble or request the relevant OMOP-like data.

Core analytic inputs:

- cohort table with `person_id` and `index_date`,
- event table with `person_id` and `event_date`,
- death table with `person_id` and `death_date`,
- activity table with `person_id` and `activity_date`,
- study and data cutoff metadata.

Possible OMOP source tables:

- `person`,
- `observation_period`,
- `visit_occurrence`,
- `condition_occurrence`,
- `procedure_occurrence`,
- `drug_exposure`,
- `measurement`,
- `observation`,
- `death`.

The agent should use researcher-provided phenotype definitions or concept sets where available. It should not invent clinical definitions without labeling them as provisional.

## Step 7: Classify Observed Evidence, Derived Evidence, Assumptions, and Uncertainty

The agent should classify all major analysis components.

### Observed Evidence

Observed evidence is directly present in source data.

Examples:

- linked mortality table contains a death date,
- EHR table contains a visit date,
- drug exposure table contains a medication record,
- measurement table contains a lab value.

### Derived Evidence

Derived evidence is calculated from observed evidence using stated logic.

Examples:

- last meaningful EHR activity date,
- first event date after index,
- follow-up end date,
- event indicator,
- censoring reason.

### Assumptions

Assumptions are analytic choices made because the data do not directly prove the fact.

Examples:

- selected EHR activity tables represent meaningful observability,
- no death record before mortality coverage end date means no death was observed in the linked source,
- last activity plus 365 days is a reasonable loss-to-follow-up proxy,
- database cutoff represents complete-enough data through that date.

### Unresolved Uncertainty

Unresolved uncertainty includes plausible realities not knowable from the data.

Examples:

- patient may have received care outside the captured health system,
- patient may have moved or changed insurance,
- event may have occurred outside available data,
- no activity may reflect missing data rather than true loss of follow-up.

The agent must not present assumptions or unresolved uncertainty as observed facts.

## Step 8: Classify Endpoint Type and Role of Death

The agent must classify the endpoint before selecting censoring logic.

Endpoint categories:

1. Mortality endpoint.
2. Encounter-dependent endpoint.
3. Externally ascertainable endpoint.
4. Composite endpoint.
5. Non-death endpoint affected by death.

The agent must determine the role of death before selecting a censoring strategy:

- primary endpoint,
- composite endpoint component,
- competing event,
- intercurrent event,
- data quality signal,
- unrelated to endpoint.

The agent must determine the role of death before selecting a censoring strategy. If the role of death is unclear, consult `references/censoring_decision_framework.md`.

## Step 9: Select Censoring Strategy

The agent should identify a primary strategy and sensitivity strategies.

For mortality endpoints, linked mortality data usually defines the event source. Last EHR activity should not automatically be used as the censoring date if mortality capture extends beyond EHR activity.

For encounter-dependent endpoints, last meaningful EHR activity may be more relevant because the endpoint may only be visible when the patient interacts with the captured healthcare system.

For composite endpoints, each component must be defined separately. If death is included in the composite endpoint, death is an event.

For non-death endpoints where death prevents the event, death may be a competing event rather than ordinary censoring.

## Step 10: Construct the Analysis Dataset

The analytic dataset should include:

- `person_id`,
- `index_date`,
- `event_date`,
- `death_date`,
- `last_activity_date`,
- `censor_date`,
- `followup_end_date`,
- `days_followup`,
- `event_indicator`,
- `censoring_reason`,
- exposure or comparison group, if applicable,
- assumption flags, if applicable.

The agent should preserve censoring reasons rather than only producing a binary event indicator.

## Step 11: Validate the Analysis Dataset

Validation should include sanity checks, edge-case checks, and comparisons across alternative assumptions.

Minimum checks:

- no follow-up end date before index date,
- no event counted after follow-up end date,
- no negative follow-up time,
- death before index flagged,
- activity after death flagged,
- missing index dates flagged,
- missing follow-up end dates flagged,
- censoring reason assigned for every patient,
- censoring reasons sum to cohort size,
- censoring rates compared by exposure group,
- follow-up distributions reviewed,
- alternative censoring strategies compared.

## Step 12: Communicate Results and Limitations

The agent should communicate:

- interpreted research question,
- known inputs,
- missing inputs,
- primary censoring logic,
- sensitivity analyses,
- observed evidence,
- derived evidence,
- assumptions,
- unresolved uncertainty,
- validation results,
- limitations,
- researcher decisions still required.

## Evidence vs Assumption Output Template

The agent may use this structure in the final response:

```text
Observed evidence:
- ...

Derived evidence:
- ...

Assumptions:
- ...

Unresolved uncertainty:
- ...

Researcher decisions needed:
- ...

Recommended sensitivity analyses:
- ...