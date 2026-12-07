# OMOP Table Mapping

## Purpose

Use this reference when the agent needs to identify which OMOP Common Data Model tables and fields may support cohort construction, event identification, mortality ascertainment, healthcare activity assessment, censoring, or validation.

This mapping explains:

* what each relevant OMOP table generally represents,
* how the table may contribute to this Skill,
* which dates or identifiers may be useful,
* what the agent must verify before using the table,
* which conclusions cannot be made from the table alone.

This file is a conceptual mapping, not a complete query specification. Actual field availability, ETL conventions, data provenance, table completeness, and OMOP version must be confirmed for the available dataset.

## Core Principle

The presence of an OMOP record is evidence that a record was captured in the available source data.

The absence of an OMOP record is not necessarily evidence that the clinical event did not occur.

An OMOP table may support:

* direct event ascertainment,
* derivation of healthcare activity,
* cohort definition,
* covariate construction,
* data quality review,
* follow-up construction.

However, the table alone does not prove that the patient was fully observable for all relevant outcomes.

### What Each Source Can and Cannot Establish

| Source                           | What it can establish                                                                                          | What it cannot establish                                                                                                         |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| EHR activity                     | A healthcare interaction or clinical event was captured in the available EHR data.                             | That all relevant care was captured or that no care occurred outside the contributing system.                                    |
| `DEATH` or linked mortality data | A death was recorded within the source’s documented population and coverage window.                            | General healthcare observability, complete capture of non-death events, or proof that a patient without a death record is alive. |
| `OBSERVATION_PERIOD`             | The patient was expected to have clinical events captured during a period according to the source’s ETL rules. | Guaranteed continuous or complete event capture during that period.                                                              |


## Analysis-Ready Inputs

The supporting Python code expects simplified analysis-ready extracts rather than raw OMOP tables.

The agent may need to derive the following inputs from OMOP:

| Analysis-ready input | Minimum fields                                   | Purpose                                          |
| -------------------- | ------------------------------------------------ | ------------------------------------------------ |
| Cohort               | `person_id`, `index_date`                        | Defines cohort entry and follow-up start         |
| Comparison groups    | `person_id`, `exposure_group`                    | Identifies treatment or exposure groups          |
| Events               | `person_id`, `event_date`, optional `event_type` | Identifies non-death study endpoints             |
| Death                | `person_id`, `death_date`, optional provenance   | Identifies mortality events                      |
| Activity             | `person_id`, `activity_date`, `source_table`     | Supports last meaningful EHR activity derivation |
| Metadata             | data cutoff and source coverage dates            | Defines administrative follow-up limits          |

These extracts should be created using researcher-approved cohort, phenotype, concept set, and activity definitions.

## Core OMOP Tables

### `PERSON`

#### General role

`PERSON` provides the unique patient identifier used to connect records across OMOP tables. It may also contain demographic attributes used in cohort restrictions, subgroup summaries, or validation.

#### Potential fields

* `person_id`
* `year_of_birth`
* `month_of_birth`
* `day_of_birth`
* `birth_datetime`
* `gender_concept_id`
* `race_concept_id`
* `ethnicity_concept_id`
* `location_id`
* `provider_id`
* `care_site_id`

#### Use in this Skill

Use `PERSON` to:

* anchor one row per patient,
* join cohort members to clinical events,
* check whether identifiers in derived tables resolve to valid people,
* derive age at index when permitted,
* summarize censoring or follow-up patterns across demographic subgroups.

#### Important limitations

* `PERSON` does not establish that the patient was continuously observable.
* A valid `person_id` does not mean all relevant care was captured.
* Demographic completeness and accuracy may vary by source.
* Demographic fields should not be used to infer missing values without a defined method.

---

### `OBSERVATION_PERIOD`

#### General role

`OBSERVATION_PERIOD` represents periods during which a person is considered at risk of having clinical events recorded in the source system.

#### Potential fields

* `person_id`
* `observation_period_start_date`
* `observation_period_end_date`
* `period_type_concept_id`

#### Use in this Skill

Use `OBSERVATION_PERIOD` as:

* a candidate baseline observability requirement,
* a source for confirming that index date falls within an expected capture period,
* a possible administrative boundary for follow-up,
* an input to sensitivity analysis,
* a validation signal when derived activity dates fall outside an observation period.

#### Important limitations

The agent must not automatically equate an observation period with complete capture.

Before relying on it, determine:

* how observation periods were generated,
* whether they are enrollment-based, encounter-based, or created through another ETL rule,
* whether gaps are allowed,
* whether different sites use different logic,
* whether linked mortality extends beyond the observation period,
* whether the endpoint can be captured outside the EHR system.

For EHR data, observation periods are often inferred from clinical activity. They may represent an ETL convention rather than direct evidence of continuous enrollment or complete clinical observation.

#### Required agent behavior

If the observation period derivation is unknown, classify its interpretation as an assumption and request source-specific documentation when it materially affects censoring.

---

### `DEATH`

#### General role

`DEATH` contains one death record per person when a death date is available in the transformed data.

#### Potential fields

* `person_id`
* `death_date`
* `death_datetime`
* `death_type_concept_id`
* `cause_concept_id`
* `cause_source_value`
* `cause_source_concept_id`

#### Use in this Skill

Use `DEATH` to:

* identify all-cause mortality events,
* identify death as a component of a composite endpoint,
* identify death as a competing event,
* check for death before index,
* check for clinical activity after death,
* compare death ascertainment with last EHR activity,
* preserve death provenance when available.

#### Important limitations

The agent must determine:

* whether `DEATH` includes EHR-recorded deaths, linked external mortality, or both,
* whether linkage is available for all patients and sites,
* the mortality coverage start and end dates,
* whether mortality data have known reporting lag,
* how multiple or conflicting death dates were reconciled,
* whether cause of death is sufficiently complete for the proposed analysis.

The absence of a `DEATH` record does not prove that a patient is alive. It only means that no death was observed in the available transformed source through its documented coverage period.

If linked mortality remains in a separate source table rather than being transformed into `DEATH`, the agent must map that source into an analysis-ready death extract and preserve provenance.

---

### `VISIT_OCCURRENCE`

#### General role

`VISIT_OCCURRENCE` contains healthcare encounters such as inpatient, outpatient, emergency, or other visits.

#### Potential fields

* `person_id`
* `visit_occurrence_id`
* `visit_concept_id`
* `visit_start_date`
* `visit_start_datetime`
* `visit_end_date`
* `visit_end_datetime`
* `visit_type_concept_id`
* `care_site_id`
* `provider_id`
* `admitted_from_concept_id`
* `discharged_to_concept_id`

#### Use in this Skill

Use `VISIT_OCCURRENCE` to:

* identify encounter-based endpoints such as hospitalization,
* identify care setting,
* contribute candidate healthcare activity dates,
* assess baseline and post-index utilization,
* review gaps in captured care,
* stratify activity by visit type,
* validate endpoint records linked to encounters.

#### Important limitations

* A visit may reflect billing or administrative construction rather than a single clinical interaction.
* Visit capture may vary across health systems and care settings.
* No visit record does not establish that no care occurred elsewhere.
* Visit end date and visit start date serve different purposes and should not be substituted without justification.
* A visit should not automatically count as meaningful activity for every endpoint.

---

### `VISIT_DETAIL`

#### General role

`VISIT_DETAIL` provides more granular information within a broader visit, such as an ICU stay during an inpatient hospitalization.

#### Potential fields

* `person_id`
* `visit_detail_id`
* `visit_occurrence_id`
* `visit_detail_concept_id`
* `visit_detail_start_date`
* `visit_detail_end_date`

#### Use in this Skill

Use `VISIT_DETAIL` when:

* the endpoint requires a more specific care setting,
* the timing of an event within a hospitalization matters,
* ICU or departmental activity affects the endpoint definition,
* detailed encounter timing is needed for validation.

#### Important limitations

Do not require `VISIT_DETAIL` unless its granularity is relevant and its capture is sufficiently complete. Its availability may differ across data partners.

---

### `CONDITION_OCCURRENCE`

#### General role

`CONDITION_OCCURRENCE` contains recorded diagnoses, signs, or conditions mapped to standardized condition concepts.

#### Potential fields

* `person_id`
* `condition_occurrence_id`
* `condition_concept_id`
* `condition_start_date`
* `condition_start_datetime`
* `condition_end_date`
* `condition_type_concept_id`
* `condition_status_concept_id`
* `visit_occurrence_id`
* `condition_source_value`

#### Use in this Skill

Use `CONDITION_OCCURRENCE` to:

* define disease cohorts,
* identify diagnosis-based endpoints,
* identify comorbidities,
* contribute candidate healthcare activity dates,
* validate the timing of conditions relative to index and death.

#### Important limitations

* Diagnosis date may represent documentation, billing, rule-out assessment, or historical recording rather than biological disease onset.
* The first observed diagnosis is not necessarily the true onset date.
* Clinical validity depends on the phenotype and concept set.
* A diagnosis record should not automatically be treated as an endpoint without researcher-approved logic.
* Condition records may be duplicated or repeated across visits.

---

### `PROCEDURE_OCCURRENCE`

#### General role

`PROCEDURE_OCCURRENCE` contains diagnostic or therapeutic procedures performed or recorded for a patient.

#### Potential fields

* `person_id`
* `procedure_occurrence_id`
* `procedure_concept_id`
* `procedure_date`
* `procedure_datetime`
* `procedure_end_date`
* `procedure_type_concept_id`
* `visit_occurrence_id`
* `procedure_source_value`

#### Use in this Skill

Use `PROCEDURE_OCCURRENCE` to:

* identify procedure-based endpoints,
* identify index procedures,
* identify surgeries or interventions,
* contribute candidate healthcare activity dates,
* validate procedure timing relative to visits, index, and death.

#### Important limitations

* Ordered, performed, billed, and completed procedures may not always be distinguishable without source-specific information.
* Procedure capture may be incomplete outside the contributing system.
* Repeated records may represent multiple procedure components rather than separate clinical events.
* The agent must use a researcher-approved procedure definition.

---

### `DRUG_EXPOSURE`

#### General role

`DRUG_EXPOSURE` contains records representing prescriptions, dispensing, administration, or other inferred drug exposure.

#### Potential fields

* `person_id`
* `drug_exposure_id`
* `drug_concept_id`
* `drug_exposure_start_date`
* `drug_exposure_start_datetime`
* `drug_exposure_end_date`
* `verbatim_end_date`
* `drug_type_concept_id`
* `stop_reason`
* `refills`
* `quantity`
* `days_supply`
* `route_concept_id`
* `visit_occurrence_id`
* `drug_source_value`

#### Use in this Skill

Use `DRUG_EXPOSURE` to:

* identify treatment cohorts,
* define treatment initiation index dates,
* identify treatment discontinuation or switching when supported,
* contribute candidate healthcare activity dates,
* characterize exposure groups,
* support as-treated or per-protocol analyses when explicitly requested.

#### Important limitations

* Prescription, dispensing, and administration are not interchangeable.
* A drug exposure record does not prove adherence.
* Exposure end dates may be recorded, inferred, or calculated.
* Treatment discontinuation requires explicit gap and exposure logic.
* Drug switching should not automatically censor follow-up unless aligned with the estimand.
* `drug_type_concept_id` and source provenance should be considered.

---

### `MEASUREMENT`

#### General role

`MEASUREMENT` contains quantitative or categorical measurements such as laboratory values, vital signs, and test results.

#### Potential fields

* `person_id`
* `measurement_id`
* `measurement_concept_id`
* `measurement_date`
* `measurement_datetime`
* `measurement_type_concept_id`
* `operator_concept_id`
* `value_as_number`
* `value_as_concept_id`
* `unit_concept_id`
* `range_low`
* `range_high`
* `visit_occurrence_id`
* `measurement_source_value`

#### Use in this Skill

Use `MEASUREMENT` to:

* define measurement-based endpoints,
* identify lab normalization or abnormality,
* contribute candidate healthcare activity dates,
* establish baseline values,
* validate endpoint timing and availability.

#### Important limitations

* Missing measurements do not imply normal results.
* Different sites may use different units, assays, reference ranges, or frequencies.
* Measurement-based endpoints require unit normalization and explicit threshold logic.
* Patients with frequent testing may appear to have events sooner because of greater observation intensity.
* The absence of a post-index measurement may reflect missing follow-up rather than failure to achieve the endpoint.

---

### `OBSERVATION`

#### General role

`OBSERVATION` stores clinical facts that do not fit more specific OMOP domains.

#### Potential fields

* `person_id`
* `observation_id`
* `observation_concept_id`
* `observation_date`
* `observation_datetime`
* `observation_type_concept_id`
* `value_as_number`
* `value_as_string`
* `value_as_concept_id`
* `qualifier_concept_id`
* `visit_occurrence_id`
* `observation_source_value`

#### Use in this Skill

Use `OBSERVATION` to:

* identify relevant clinical facts not represented elsewhere,
* contribute activity dates when justified,
* support endpoint definitions that use observation-domain concepts,
* validate other event records.

#### Important limitations

Because `OBSERVATION` is broad, records should not automatically count as meaningful activity. The agent must identify the concepts and provenance relevant to the analysis.

---

### `NOTE` and Derived Note Information

#### General role

`NOTE` may contain clinical narrative documentation. Information extracted from notes may also be provided through derived or NLP-related tables.

#### Use in this Skill

Use note-derived information only when:

* the endpoint is not adequately captured in structured data,
* a validated abstraction or NLP pipeline is available,
* provenance and extraction performance are documented,
* the researcher approves the use of note-derived events.

Examples may include:

* disease progression,
* recurrence,
* hospice referral,
* clinical assessment dates.

#### Important limitations

* Raw notes require specialized extraction.
* Documentation date may differ from event date.
* NLP output may contain false positives, negation errors, temporality errors, or duplicated mentions.
* Note-derived events should preserve extraction provenance and confidence.
* This supporting Skill does not independently validate an NLP model.

---

### `EPISODE` and `EPISODE_EVENT`

#### General role

These tables may represent higher-level disease phases, treatments, or outcomes and link them to lower-level clinical events.

#### Use in this Skill

Use these tables when:

* oncology or disease-specific episodes are available,
* progression or treatment episodes have been derived,
* the endpoint relies on episode-level abstraction,
* links to underlying clinical events are preserved.

#### Important limitations

* Availability may vary by dataset and CDM implementation.
* Episode construction logic is source-specific.
* The agent must determine whether the episode is directly observed, abstracted, or algorithmically derived.
* Episode dates should not be treated as raw source facts without reviewing derivation logic.

## Vocabulary and Concept Set Tables

### `CONCEPT`

Use `CONCEPT` to resolve concept identifiers, names, domains, vocabularies, and standard concept status.

### `CONCEPT_ANCESTOR`

Use `CONCEPT_ANCESTOR` when an approved concept set includes descendants of selected standard concepts.

### `CONCEPT_RELATIONSHIP`

Use `CONCEPT_RELATIONSHIP` when mappings or relationships between concepts must be inspected.

### Concept set guardrail

The agent may help structure or inspect concept sets, but it must not declare a clinical phenotype valid solely because its concepts map to the expected OMOP domain.

Final endpoint and cohort concept sets require researcher, informatics, or clinical review.

## Metadata and Provenance Tables

### `CDM_SOURCE`

Use `CDM_SOURCE` to identify available CDM version and source metadata when populated.

### `METADATA`

Use `METADATA` when local metadata entries document:

* data refresh dates,
* source coverage,
* vocabulary versions,
* ETL versions,
* quality information.

### Important limitation

Do not assume that database cutoff, source completeness, mortality coverage, or linkage coverage are available in standard metadata tables. These may need to be obtained from local data documentation or the researcher.

## Mapping OMOP Events to a Unified Activity Table

The implementation script expects a simplified activity table:

| Field                    | Meaning                                    |
| ------------------------ | ------------------------------------------ |
| `person_id`              | OMOP patient identifier                    |
| `activity_date`          | Normalized date of candidate activity      |
| `source_table`           | OMOP table from which activity was derived |
| `activity_type`          | Optional activity category                 |
| `source_record_id`       | Optional source table record identifier    |
| `is_meaningful_activity` | Optional inclusion flag                    |

Example candidate date mapping:

| OMOP table             | Candidate activity date    |
| ---------------------- | -------------------------- |
| `VISIT_OCCURRENCE`     | `visit_start_date`         |
| `CONDITION_OCCURRENCE` | `condition_start_date`     |
| `PROCEDURE_OCCURRENCE` | `procedure_date`           |
| `DRUG_EXPOSURE`        | `drug_exposure_start_date` |
| `MEASUREMENT`          | `measurement_date`         |
| `OBSERVATION`          | `observation_date`         |

The agent must not combine all records automatically. The meaningful activity definition must specify:

* included tables,
* included concepts or record types,
* excluded administrative records,
* date selection,
* handling of duplicates,
* handling of records after death,
* whether endpoint-specific activity is required.

## Mapping Events to an Analysis-Ready Event Table

The event extract should contain:

| Field                      |    Required | Meaning                                    |
| -------------------------- | ----------: | ------------------------------------------ |
| `person_id`                |         Yes | Patient identifier                         |
| `event_date`               |         Yes | Candidate endpoint date                    |
| `event_type`               | Recommended | Endpoint component                         |
| `source_table`             | Recommended | OMOP source table                          |
| `source_record_id`         |    Optional | Original OMOP row identifier               |
| `event_definition_version` | Recommended | Phenotype or concept set version           |
| `event_provenance`         | Recommended | Structured, linked, abstracted, or derived |

For composite endpoints, preserve the event component that determined the final event date.

## Mapping Death to an Analysis-Ready Death Table

The death extract should contain:

| Field                         |                Required | Meaning                                                 |
| ----------------------------- | ----------------------: | ------------------------------------------------------- |
| `person_id`                   |                     Yes | Patient identifier                                      |
| `death_date`                  |                     Yes | Selected death date                                     |
| `death_source`                |             Recommended | EHR, linked mortality, or combined                      |
| `death_type_concept_id`       |                Optional | OMOP death provenance                                   |
| `mortality_coverage_end_date` | Recommended as metadata | Latest reliable mortality date                          |
| `linkage_available`           |             Recommended | Whether linkage was available for the patient or source |

If multiple death records exist, use documented reconciliation logic and preserve disagreement as a validation flag where possible.

## Date Selection Rules

The agent should:

1. Use the date field appropriate to the endpoint and source.
2. Prefer datetime when clinically meaningful and consistently populated.
3. Normalize to date only when time-of-day is not needed.
4. Document whether same-day index and event records are allowed.
5. Exclude or flag dates outside plausible patient or study timelines.
6. Do not substitute record creation dates for clinical event dates without justification.
7. Preserve source date provenance where possible.

## Minimum Mapping Questions

Before generating queries or extracts, determine:

* Which OMOP CDM version is used?
* Which tables are populated?
* How is `OBSERVATION_PERIOD` derived?
* How is linked mortality represented?
* What are the EHR and mortality coverage dates?
* Which concept sets define the cohort and endpoint?
* Which tables count as meaningful activity?
* Are source-specific data lags known?
* Are any sites or patients missing mortality linkage?
* Are note-derived or episode-derived events available?
* Which date fields should define events and activity?

## Required Output From the Agent

When using this mapping, the agent should report:

1. Tables selected.
2. Fields selected.
3. Purpose of each selected table.
4. Any table-specific assumptions.
5. Source coverage and provenance limitations.
6. Required researcher confirmations.
7. How raw OMOP records will be transformed into cohort, event, death, and activity extracts.
