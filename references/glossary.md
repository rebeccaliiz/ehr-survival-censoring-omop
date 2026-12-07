# Glossary

## Survival Analysis

A statistical approach for studying time from a starting point to an event. The event may be death, but it can also be hospitalization, recurrence, discontinuation, lab normalization, or another clinical outcome.

## Time-to-Event Analysis

A broader and often clearer term for survival analysis. It emphasizes that the analysis measures time until an event, not necessarily time until death.

## Research Question

The scientific question the researcher wants to answer. The agent must translate this into structured analysis components before recommending a method.

## Estimand

The exact quantity the study is trying to estimate. It defines the population, treatment or exposure condition, endpoint, handling of events that affect interpretation, and summary measure.

Plain language: the estimand is the precise target of the analysis.

Example:

> Among adults with disease X who initiate Drug A or Drug B, what is the difference in 2-year all-cause survival from treatment initiation, regardless of later treatment discontinuation?

## Endpoint

The formal outcome used in the study.

Examples:

- all-cause death,
- first hospitalization,
- disease recurrence,
- progression or death,
- treatment discontinuation,
- lab normalization.

## Event

The occurrence of the endpoint for a patient.

Example:

If the endpoint is all-cause death, the event is death.

## Index Date

The date when follow-up starts for a patient.

Examples:

- treatment initiation date,
- diagnosis date,
- procedure date,
- cohort entry date,
- first qualifying lab date.

## Time Zero

Another term for index date. It is the starting point of follow-up.

## Follow-Up

The period during which the patient is observed for the event.

Example:

From treatment initiation to death, censoring, study end, or data cutoff.

## Follow-Up End Date

The date when observed follow-up ends for a patient. This may be the event date, censoring date, competing event date, study end date, database cutoff date, or mortality coverage end date.

## Censoring

Censoring occurs when the event is not observed during the available follow-up period. The patient contributes time until the censoring date, but their event status after that date is unknown.

Plain language: censored means "we stopped observing before we saw the event."

## Right Censoring

The common survival-analysis situation where a patient is observed for some time but the event has not occurred by the end of available follow-up.

## Administrative Censoring

Censoring caused by the study ending, the data extract ending, or the mortality linkage ending.

## Loss to Follow-Up

A situation where a patient stops being observable before the planned end of follow-up. In EHR data, this is often inferred from lack of activity rather than directly observed.

## Informative Censoring

Censoring is informative when the reason follow-up stops is related to the patient's risk of the event.

Example:

Very sick patients may enter hospice outside the health system and stop appearing in EHR data.

## Non-Informative Censoring

Censoring is non-informative when the reason follow-up stops is unrelated to the patient's risk of the event.

Example:

The database extract ends on the same date for all patients.

## Intercurrent Event

An event after index date that affects the interpretation or measurement of the endpoint.

Examples:

- treatment switching,
- treatment discontinuation,
- starting rescue therapy,
- entering hospice,
- death before a non-death endpoint.

## Competing Event

An event that prevents the event of interest from occurring or being observed in the same way.

Example:

Death before hospitalization when the endpoint is time to hospitalization.

## Competing Risk

The analytic setting where competing events exist and must be handled explicitly.

## Composite Endpoint

An endpoint made up of multiple event types.

Example:

Progression-free survival may be defined as time to disease progression or death.

## Mortality Linkage

A process that connects EHR data to an external source of death information. Mortality linkage may identify deaths that are not directly recorded in EHR encounters.

## Mortality Coverage End Date

The latest date through which linked mortality data are considered complete enough for analysis.

This is not necessarily the same as the EHR database cutoff date.

## Database Cutoff Date

The latest date through which EHR data are considered complete enough for analysis.

## Study End Date

The analytic end date selected by the researcher or protocol.

## Current Runtime Date

The date the agent is running or generating the analysis. This may be useful for documentation, but it should not be treated as the data cutoff date unless explicitly stated.

## Healthcare Activity

Evidence that the patient interacted with the healthcare system.

Examples:

- visit,
- diagnosis,
- procedure,
- medication exposure,
- lab measurement,
- clinical observation.

## Meaningful Healthcare Activity

Healthcare activity that is considered sufficient evidence that the patient was still observable in the captured data source.

This is an analytic definition and should be specified by the researcher or justified by the agent.

## Observability

The degree to which the dataset can capture relevant clinical events for a patient during a time period.

Plain language: whether the patient is still visible to the data source.

## Observation Period

An OMOP concept representing a period when a patient is expected to have clinical events captured in the source data. Its reliability depends on source data and ETL logic.

## Event Indicator

A binary variable showing whether the event was observed during follow-up.

Common coding:

- `1` = event observed,
- `0` = censored or no event observed before follow-up ended.

## Censoring Reason

A categorical variable explaining why follow-up ended without observing the event.

Examples:

- censored at data cutoff,
- censored at mortality coverage end,
- censored at last meaningful activity,
- censored after inactivity gap,
- competing event observed.

## Observed Evidence

Information directly present in source data.

Example:

A death date recorded in the death table.

## Derived Evidence

Information calculated from observed evidence.

Example:

Last meaningful activity date calculated from visits, procedures, medications, measurements, conditions, and observations.

## Assumption

An analytic choice treated as true for the purpose of the analysis but not directly proven by the data.

Example:

A 365-day inactivity gap is sufficient to define likely loss to follow-up.

## Unresolved Uncertainty

A plausible reality that cannot be confirmed from the available data.

Example:

The patient may have received care outside the captured health system.

## Sensitivity Analysis

An analysis that repeats the primary analysis using alternative reasonable assumptions to test whether conclusions are robust.

Example:

Compare survival estimates using censoring at data cutoff, last activity, and last activity plus 365 days.