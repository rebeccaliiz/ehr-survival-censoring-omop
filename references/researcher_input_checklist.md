# Researcher Input Checklist

Use this file when the agent is determining whether it has enough information to proceed or needs to ask the researcher clarifying questions.

## Purpose

This checklist helps the agent determine what information must be collected from the researcher before performing or recommending an EHR-based survival or time-to-event analysis.

The agent should use this checklist during question intake and before generating implementation code.

## Research Question

Ask or confirm:

- What is the scientific question?
- Is the analysis descriptive, comparative, or causal?
- What decision or interpretation should the analysis support?
- What is the target population?
- Is there a prespecified protocol or analysis plan?

## Cohort Definition

Ask or confirm:

- What population should enter the cohort?
- What inclusion criteria apply?
- What exclusion criteria apply?
- Are patients required to have a diagnosis, treatment, procedure, lab, or encounter?
- Are OMOP concept sets already available?
- Are there age, sex, geography, site, or disease-stage restrictions?
- Should patients with prior events be excluded?

## Index Date / Time Zero

Ask or confirm:

- What date starts follow-up?
- Is index date based on treatment initiation, diagnosis, procedure, first qualifying record, or cohort entry?
- If multiple qualifying records exist, should the first, last, or most clinically relevant date be used?
- Should patients require baseline observation before index?
- How should same-day events be handled?
- Should index dates after death be excluded or flagged?

## Study Period and Time Windows

Ask or confirm:

- What is the study start date?
- What is the study end date?
- What is the maximum follow-up duration?
- Is there a fixed follow-up horizon, such as 1 year or 2 years?
- What is the EHR database cutoff date?
- What is the mortality coverage end date?
- Are there source-specific cutoff dates?

## Endpoint / Event Definition

Ask or confirm:

- What is the endpoint?
- What clinical event counts?
- Which OMOP tables define the event?
- Which concepts or code sets define the event?
- Is the endpoint death, hospitalization, disease progression, recurrence, lab normalization, discontinuation, adverse event, or something else?
- Is the endpoint encounter-dependent?
- Is the endpoint externally ascertainable?
- Is the endpoint a composite?
- Should only the first event after index count?
- Should events on the index date count?

## Role of Death

Ask or confirm:

- Is death the primary endpoint?
- Is death part of a composite endpoint?
- Is death a competing event?
- Is death an intercurrent event affecting interpretation?
- Is death only used for data quality or follow-up validation?
- Should death end follow-up?
- If death occurs before the non-death endpoint, how should it be handled?

## Mortality Data

Ask or confirm:

- What linked mortality source is available?
- What is the mortality coverage start date?
- What is the mortality coverage end date?
- Is mortality linkage available for all patients or only some sites?
- Does the death table include provenance or death type?
- Are deaths from the EHR, external source, or both?
- Are there known lags in mortality data?
- Should cause of death be used, or only all-cause death?

## EHR Observability and Healthcare Activity

Ask or confirm:

- What counts as meaningful healthcare activity?
- Which OMOP tables should count as activity?
- Should all activity count, or only activity relevant to the endpoint?
- Are administrative records excluded?
- Should activity before index be used to establish baseline observability?
- Should activity after index be used to infer follow-up?
- Is there an inactivity gap threshold for loss to follow-up?
- Should activity be assessed differently by disease area or care setting?

## Censoring Strategy

Ask or confirm:

- What primary censoring strategy should be used?
- Should censoring occur at data cutoff, mortality coverage end, last meaningful EHR activity, last activity plus gap, or study end?
- Should different censoring logic be used for death and non-death endpoints?
- Should there be sensitivity analyses using alternative censoring definitions?
- How should competing events be represented?
- Should censoring reasons be preserved in the output?

## Comparison Groups

Ask or confirm:

- Are there exposure groups?
- What defines each group?
- Is this a new-user design?
- How should treatment switching be handled?
- How should discontinuation be handled?
- Are groups mutually exclusive?
- Should patients be allowed to enter multiple groups?
- Should censoring be compared across groups?

## Estimand and Interpretation

Ask or confirm:

- What is the target estimand?
- Is the researcher estimating a descriptive survival curve, association, or causal effect?
- Should follow-up continue regardless of treatment changes?
- Should follow-up stop at treatment discontinuation?
- Should death be handled as an endpoint, competing event, or intercurrent event?
- What summary measure is desired, such as survival probability, hazard ratio, risk difference, median survival, or cumulative incidence?

## Validation Expectations

Ask or confirm:

- What validation checks are required?
- Should a sample of patient timelines be reviewed manually?
- Should censoring rates be compared by group?
- Should follow-up distributions be reviewed?
- Should alternative censoring rules be compared?
- Are there known data quality issues?
- Are there site-specific differences in data capture?

## Required Before Proceeding

The agent should not proceed without at least provisional answers for:

- cohort definition,
- index date,
- endpoint definition,
- role of death,
- data cutoff date,
- mortality coverage end date,
- primary censoring strategy,
- meaningful activity definition,
- baseline observation requirement or decision not to require one.

## Safe to Propose Provisionally

The agent may propose provisional defaults for researcher review:

- candidate meaningful activity tables,
- candidate censoring reason categories,
- candidate validation checks,
- candidate sensitivity analyses,
- candidate inactivity gap values.

The agent must label these as provisional.

## Must Not Infer Without Researcher Confirmation

The agent must not infer without confirmation:

- clinical validity of a phenotype,
- final OMOP concept sets,
- causal estimand,
- treatment switching policy,
- whether death is a competing event or endpoint when unclear,
- mortality data completeness,
- database cutoff date,
- whether a lack of EHR activity means loss to follow-up.