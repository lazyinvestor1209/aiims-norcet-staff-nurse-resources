# Nursing Research & Statistics Mock 02 — Part 03 (20 original candidates)

Draft only; not historical questions. Plain English. 8 Easy, 8 Medium, 4 Difficult. Evidence accessed 25 December 2026.

### Q041. A hypothetical audit examines 20 independent nursing records. Each record has the same probability of containing one specified omission. Which probability distribution models the number of records with that omission?

**Question ID:** NRS-M02-041 | **Difficulty:** Easy | **Topic:** Binomial distribution | Original exam-style practice

- **A.** Normal
- **B.** Binomial
- **C.** Exponential
- **D.** Uniform continuous

<details><summary>Answer and explanation</summary>

**Correct: B. Binomial**

- **A.** Incorrect: A normal distribution is continuous and not the exact model for these counts.
- **B.** Correct: The binomial distribution counts successes in a fixed number of independent binary trials with a common probability.
- **C.** Incorrect: The exponential distribution represents continuous waiting times under its assumptions.
- **D.** Incorrect: A continuous uniform distribution does not count binary outcomes.

**Key point:** A fixed number of independent binary opportunities gives a binomial count.

**Source:** https://itl.nist.gov/div898/handbook/eda/section3/eda366i.htm

</details>

### Q042. A model assumes call-bell requests arrive independently at a constant average rate. Which distribution represents the number of requests during one fixed hour?

**Question ID:** NRS-M02-042 | **Difficulty:** Easy | **Topic:** Poisson distribution | Original exam-style practice

- **A.** Student t
- **B.** Normal
- **C.** Binomial with fixed number of patients
- **D.** Poisson

<details><summary>Answer and explanation</summary>

**Correct: D. Poisson**

- **A.** Incorrect: Student t is used for certain estimates and tests, not this event count.
- **B.** Incorrect: A normal model is continuous rather than the standard count model.
- **C.** Incorrect: A binomial count requires a specified fixed number of binary trials.
- **D.** Correct: Poisson models counts of events in a fixed interval under the stated rate and independence assumptions.

**Key point:** Poisson is a common model for event counts over a fixed period.

**Source:** https://www.itl.nist.gov/div898/handbook/eda/section3/eda366j.htm

</details>

### Q043. A researcher wants to relate the presence or absence of a pressure injury to age, immobility and nutritional risk simultaneously. Which model is commonly used for this binary outcome?

**Question ID:** NRS-M02-043 | **Difficulty:** Easy | **Topic:** Binary logistic regression | Original exam-style practice

- **A.** Binary logistic regression
- **B.** Ordinary linear regression of a continuous outcome
- **C.** Kaplan–Meier estimation without predictors
- **D.** One-way ANOVA of three continuous outcomes

<details><summary>Answer and explanation</summary>

**Correct: A. Binary logistic regression**

- **A.** Correct: Logistic regression models binary outcome probabilities or odds using predictors.
- **B.** Incorrect: Ordinary linear regression is typically used for continuous outcomes.
- **C.** Incorrect: Kaplan–Meier estimates survival over time without directly modelling these binary predictors.
- **D.** Incorrect: One-way ANOVA compares group means rather than modelling a binary outcome with several predictors.

**Key point:** Binary logistic regression is appropriate when the outcome has two categories.

**Source:** https://stat.ethz.ch/R-manual/R-devel/library/stats/html/family.html

</details>

### Q044. A trial compares the time until first readmission in two treatment groups, with some patients still event-free when follow-up ends. Which test is commonly used to compare the two survival experiences?

**Question ID:** NRS-M02-044 | **Difficulty:** Easy | **Topic:** Log-rank test | Original exam-style practice

- **A.** Paired t test
- **B.** Pearson correlation
- **C.** Log-rank test
- **D.** McNemar test

<details><summary>Answer and explanation</summary>

**Correct: C. Log-rank test**

- **A.** Incorrect: A paired t test compares mean within-pair numerical differences.
- **B.** Incorrect: Pearson correlation measures linear association of numerical variables.
- **C.** Correct: The log-rank test compares time-to-event experience, taking right censoring into account under appropriate assumptions.
- **D.** Incorrect: McNemar compares paired binary events, not event times across follow-up.

**Key point:** The log-rank test compares time-to-event curves.

**Source:** https://pmc.ncbi.nlm.nih.gov/articles/PMC2654314/

</details>

### Q045. Some completed questionnaires are accidentally lost by a random storage malfunction unrelated to any participant characteristic, response or outcome. Under these assumptions, which missing-data mechanism is described?

**Question ID:** NRS-M02-045 | **Difficulty:** Easy | **Topic:** Missing completely at random | Original exam-style practice

- **A.** Missing not at random
- **B.** Missing completely at random
- **C.** Missing because of measured severity only
- **D.** Informative dropout

<details><summary>Answer and explanation</summary>

**Correct: B. Missing completely at random**

- **A.** Incorrect: Missing not at random depends on missing information even after conditioning on observed information.
- **B.** Correct: Missing completely at random means the probability of missingness is unrelated to the measured and unmeasured study values.
- **C.** Incorrect: The scenario states that loss is unrelated to measured characteristics too.
- **D.** Incorrect: Informative dropout is associated with information relevant to the outcome.

**Key point:** MCAR is an especially strong assumption.

**Source:** https://www.nationalacademies.org/read/12955/chapter/6

</details>

### Q046. What is the main idea of multiple imputation for unavailable study measurements?

**Question ID:** NRS-M02-046 | **Difficulty:** Easy | **Topic:** Multiple imputation | Original exam-style practice

- **A.** Fill every missing value with zero
- **B.** Remove all participants with incomplete records
- **C.** Replace each missing result with one fixed overall mean
- **D.** Generate several plausible completed datasets and combine their analyses

<details><summary>Answer and explanation</summary>

**Correct: D. Generate several plausible completed datasets and combine their analyses**

- **A.** Incorrect: Zero may be a real value and need not represent the missing measurement.
- **B.** Incorrect: Complete-case deletion does not impute data.
- **C.** Incorrect: One fixed mean ignores uncertainty about the absent values.
- **D.** Correct: Multiple imputation creates several plausible replacements under a model, analyses each dataset and combines estimates with uncertainty.

**Key point:** Multiple imputation reflects uncertainty in missing measurements.

**Source:** https://www.nationalacademies.org/read/12955/chapter/6

</details>

### Q047. A study reports the average event-free time during the first 12 months of follow-up, with time capped at that prespecified duration. Which survival measure is being reported?

**Question ID:** NRS-M02-047 | **Difficulty:** Easy | **Topic:** Restricted mean survival time | Original exam-style practice

- **A.** Restricted mean survival time
- **B.** Median event-free survival
- **C.** Unrestricted lifetime survival
- **D.** Hazard ratio

<details><summary>Answer and explanation</summary>

**Correct: A. Restricted mean survival time**

- **A.** Correct: Restricted mean survival time is the expected event-free time up to a chosen horizon.
- **B.** Incorrect: The median is the time at which the estimated survival probability reaches 50%.
- **C.** Incorrect: Unrestricted lifetime survival is not capped at a fixed time.
- **D.** Incorrect: The hazard ratio compares event hazards rather than representing average months.

**Key point:** RMST summarises time accumulated up to a fixed horizon.

**Source:** https://pmc.ncbi.nlm.nih.gov/articles/PMC3922847/

</details>

### Q048. A researcher follows surgical patients to see whether they experience a first nonfatal postoperative infection. What is death before infection, when the infection can no longer occur?

**Question ID:** NRS-M02-048 | **Difficulty:** Easy | **Topic:** Competing event | Original exam-style practice

- **A.** A repeated infection event
- **B.** A baseline exposure
- **C.** A competing event
- **D.** A laboratory measurement error

<details><summary>Answer and explanation</summary>

**Correct: C. A competing event**

- **A.** Incorrect: No infection occurs after death in this defined outcome framework.
- **B.** Incorrect: Death occurring during follow-up is an event, not a baseline characteristic.
- **C.** Correct: Death prevents occurrence of the specified nonfatal event and is therefore a competing risk.
- **D.** Incorrect: Death is a clinical outcome, not a measurement error.

**Key point:** A competing event prevents the event of interest from subsequently happening.

**Source:** https://pmc.ncbi.nlm.nih.gov/articles/PMC2654314/

</details>

### Q049. Units are compared for falls over different total patient-days. In a log-link Poisson model for fall counts, which quantity should be included as a fixed offset to model rates?

**Question ID:** NRS-M02-049 | **Difficulty:** Medium | **Topic:** Poisson rate offset | Original exam-style practice

- **A.** The logarithm of observed patient-days
- **B.** The ward identifier as a numerical count
- **C.** The number of falls added to itself
- **D.** The raw patient-days treated as an outcome

<details><summary>Answer and explanation</summary>

**Correct: A. The logarithm of observed patient-days**

- **A.** Correct: The log of exposure time as an offset relates expected counts to the amount of observation time.
- **B.** Incorrect: The ward identifier does not represent patient exposure time.
- **C.** Incorrect: Doubling falls alters the outcome rather than adjusting the denominator.
- **D.** Incorrect: Patient-days provide exposure, not the fall outcome.

**Key point:** Log exposure time is a standard offset for count rates.

**Source:** https://stat.ethz.ch/R-manual/R-devel/library/stats/html/glm.html

</details>

### Q050. A Poisson model for the number of call-bell requests displays substantial remaining variability above the model's expected variance. Which modelling issue should be assessed?

**Question ID:** NRS-M02-050 | **Difficulty:** Medium | **Topic:** Count overdispersion | Original exam-style practice

- **A.** Perfect linear correlation
- **B.** Complete separation in a binary model
- **C.** Overdispersion
- **D.** Absence of all random variation

<details><summary>Answer and explanation</summary>

**Correct: C. Overdispersion**

- **A.** Incorrect: The problem concerns variance of event counts, not perfect correlation.
- **B.** Incorrect: Complete separation concerns prediction of binary outcomes.
- **C.** Correct: Overdispersion occurs when variability exceeds what the specified count model expects.
- **D.** Incorrect: The observed excess variance is the opposite of absent variation.

**Key point:** The standard Poisson variance equals its mean conditional on predictors.

**Source:** https://stat.ethz.ch/R-manual/R-devel/library/stats/html/family.html

</details>

### Q051. A time-to-death trial reports a treatment-to-control hazard ratio of 0.75 under a reasonable proportional hazards assumption. How should this be described?

**Question ID:** NRS-M02-051 | **Difficulty:** Medium | **Topic:** Hazard ratio interpretation | Original exam-style practice

- **A.** Exactly 25 percentage points fewer deaths in each month
- **B.** About 25% lower instantaneous death hazard among participants still alive at a given time
- **C.** Exactly 25% longer median survival
- **D.** Exactly 75% of the treated patients survived

<details><summary>Answer and explanation</summary>

**Correct: B. About 25% lower instantaneous death hazard among participants still alive at a given time**

- **A.** Incorrect: A hazard ratio is not an absolute difference in probabilities.
- **B.** Correct: A hazard of 0.75 times control corresponds to a relative hazard reduction of 25%.
- **C.** Incorrect: The hazard ratio does not determine the relative median survival in general.
- **D.** Incorrect: The survival proportion is not the hazard ratio.

**Key point:** Do not confuse a relative hazard with absolute survival probability.

**Source:** https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-06

</details>

### Q052. In a trial, treatment has a strong benefit early in follow-up but a possible adverse effect later. Which assumption of a standard Cox model with a fixed treatment coefficient is most directly in question?

**Question ID:** NRS-M02-052 | **Difficulty:** Medium | **Topic:** Proportional hazards | Original exam-style practice

- **A.** All subjects have equal ages
- **B.** The survival curve must be a straight line
- **C.** Every observation must have the same event time
- **D.** The hazard ratio is constant over time

<details><summary>Answer and explanation</summary>

**Correct: D. The hazard ratio is constant over time**

- **A.** Incorrect: Cox models can incorporate participants of different ages.
- **B.** Incorrect: The baseline survival curve need not be straight.
- **C.** Incorrect: Time-to-event data contain varying event and censoring times.
- **D.** Correct: Proportional hazards means the relative hazards do not vary with time under the fixed-coefficient model.

**Key point:** A changing treatment effect can violate proportional hazards.

**Source:** https://pmc.ncbi.nlm.nih.gov/articles/PMC3922847/

</details>

### Q053. A study wants to estimate the real-world probability of transplant before a fixed date among patients on a waiting list. Some patients die before transplant. Which quantity directly answers the question?

**Question ID:** NRS-M02-053 | **Difficulty:** Medium | **Topic:** Competing-risk probability | Original exam-style practice

- **A.** One minus Kaplan–Meier survival treating deaths as ordinary censoring
- **B.** The overall all-cause mortality percentage
- **C.** The cumulative incidence of transplant accounting for deaths as competing events
- **D.** The mean transplant time among recipients only

<details><summary>Answer and explanation</summary>

**Correct: C. The cumulative incidence of transplant accounting for deaths as competing events**

- **A.** Incorrect: Treating deaths as ordinary censoring when estimating actual cumulative incidence can overestimate transplant probability.
- **B.** Incorrect: Mortality does not directly estimate transplant occurrence.
- **C.** Correct: The competing-risk cumulative incidence estimates the probability of transplant while accounting for death that prevents it.
- **D.** Incorrect: Recipient-only averages omit people who die or never receive a transplant.

**Key point:** Use event-specific cumulative incidence for the actual probability in the presence of competing events.

**Source:** https://pmc.ncbi.nlm.nih.gov/articles/PMC3130669/

</details>

### Q054. A follow-up questionnaire is more often missing among younger participants than older participants. Assume that within recorded age groups and other observed covariates, response no longer depends on the unavailable score. Which working assumption fits?

**Question ID:** NRS-M02-054 | **Difficulty:** Medium | **Topic:** Missing at random | Original exam-style practice

- **A.** Missing at random conditional on observed information
- **B.** Missing completely at random in the whole sample
- **C.** Missing not at random under the stated assumption
- **D.** No missing-data mechanism applies

<details><summary>Answer and explanation</summary>

**Correct: A. Missing at random conditional on observed information**

- **A.** Correct: Under MAR, missingness can depend on observed information but not on the missing values after conditioning appropriately.
- **B.** Incorrect: Overall missingness differs by recorded age, so unconditional MCAR is not supported.
- **C.** Incorrect: MNAR would allow dependence on missing values after conditioning; the stated assumption excludes that.
- **D.** Incorrect: Missingness is present and has a described mechanism.

**Key point:** MAR does not mean missingness is unrelated to all recorded values.

**Source:** https://www.nationalacademies.org/read/12955/chapter/6

</details>

### Q055. A trial's primary analysis assumes follow-up scores are missing at random. Investigators examine a range of plausible ways missing scores might be worse than observed scores after adjustment. What is the purpose?

**Question ID:** NRS-M02-055 | **Difficulty:** Medium | **Topic:** Missing-data sensitivity analysis | Original exam-style practice

- **A.** Choose the model that gives the largest treatment effect
- **B.** Reconstruct every missing person's exact measurement
- **C.** Prove that missingness is completely at random
- **D.** Assess whether the main conclusion depends on unverifiable missing-data assumptions

<details><summary>Answer and explanation</summary>

**Correct: D. Assess whether the main conclusion depends on unverifiable missing-data assumptions**

- **A.** Incorrect: Selecting the most favourable result would introduce bias.
- **B.** Incorrect: The true unrecorded values cannot be reconstructed with certainty.
- **C.** Incorrect: Sensitivity analysis cannot prove MCAR.
- **D.** Correct: Varying plausible missing-data assumptions shows how robust the conclusion is to those assumptions.

**Key point:** Sensitivity analysis examines how a conclusion changes when assumptions change.

**Source:** https://www.nationalacademies.org/read/12955/chapter/7

</details>

### Q056. Why should a multiple-imputation analysis combine within-dataset and between-dataset uncertainty rather than report the standard error from only one completed dataset?

**Question ID:** NRS-M02-056 | **Difficulty:** Medium | **Topic:** Uncertainty in imputed estimates | Original exam-style practice

- **A.** Because the original observed data should be deleted
- **B.** Because the plausible missing-value replacements differ, creating extra uncertainty
- **C.** Because all completed datasets must provide identical estimates
- **D.** Because imputation always makes results statistically significant

<details><summary>Answer and explanation</summary>

**Correct: B. Because the plausible missing-value replacements differ, creating extra uncertainty**

- **A.** Incorrect: Observed data remain the basis of the analysis.
- **B.** Correct: Proper pooling accounts for sampling variability and uncertainty from the different imputations.
- **C.** Incorrect: Completed dataset estimates may differ because of the imputed values.
- **D.** Incorrect: Imputation does not guarantee a significant result.

**Key point:** Pooling uncertainty is as important as pooling the point estimates.

**Source:** https://www.nationalacademies.org/read/12955/chapter/6

</details>

### Q057. Suppose each of four independently checked records has a 0.2 probability of a specified omission. Under the binomial model, what is the chance exactly one record contains the omission?

**Question ID:** NRS-M02-057 | **Difficulty:** Difficult | **Topic:** Binomial exact probability | Original exam-style practice

- **A.** 0.1024
- **B.** 0.4096
- **C.** 0.0016
- **D.** 0.5904

<details><summary>Answer and explanation</summary>

**Correct: B. 0.4096**

- **A.** Incorrect: 0.1024 is not the exact probability for one omission.
- **B.** Correct: There are four choices for the omitted record: 4 × 0.2 × 0.8³ = 0.4096.
- **C.** Incorrect: 0.0016 is the probability that all four contain omissions.
- **D.** Incorrect: 0.5904 is the probability that at least one record contains an omission.

**Key point:** Exactly one success differs from at least one success.

**Source:** https://itl.nist.gov/div898/handbook/eda/section3/eda366i.htm

</details>

### Q058. A hypothetical stable Poisson model predicts an average of two events per shift. What is the approximate probability of no events in one shift, using e⁻² ≈ 0.1353?

**Question ID:** NRS-M02-058 | **Difficulty:** Difficult | **Topic:** Poisson zero-event probability | Original exam-style practice

- **A.** 0.2706
- **B.** 0.5000
- **C.** 0.8647
- **D.** 0.1353

<details><summary>Answer and explanation</summary>

**Correct: D. 0.1353**

- **A.** Incorrect: This is twice the probability of no events.
- **B.** Incorrect: The probability of zero is not the inverse of the event rate.
- **C.** Incorrect: This is approximately the probability of one or more events.
- **D.** Correct: For a Poisson mean of two, P(0) = e⁻² × 2⁰/0! = 0.1353.

**Key point:** For Poisson counts, zero has probability e to the negative mean.

**Source:** https://www.itl.nist.gov/div898/handbook/eda/section3/eda366j.htm

</details>

### Q059. A binary logistic model estimates the coefficient for a nursing intervention as ln(0.60), holding the other predictors fixed. What adjusted odds ratio does this coefficient imply?

**Question ID:** NRS-M02-059 | **Difficulty:** Difficult | **Topic:** Logistic coefficient to odds ratio | Original exam-style practice

- **A.** 0.60
- **B.** −0.51
- **C.** 1.67
- **D.** 0.40

<details><summary>Answer and explanation</summary>

**Correct: A. 0.60**

- **A.** Correct: Exponentiating ln(0.60) gives the adjusted odds ratio 0.60.
- **B.** Incorrect: This approximates the log-odds coefficient, not its exponentiated value.
- **C.** Incorrect: This is approximately the reciprocal, representing the reverse comparison.
- **D.** Incorrect: 0.40 represents a relative decrease in odds, not the odds ratio itself.

**Key point:** Exponentiate the log-odds coefficient to get the odds ratio.

**Source:** https://stat.ethz.ch/R-manual/R-devel/library/stats/html/family.html

</details>

### Q060. In a trial with a prespecified 12-month horizon, the estimated restricted mean event-free survival is 9.4 months for an intervention and 8.1 months for control. What is the difference?

**Question ID:** NRS-M02-060 | **Difficulty:** Difficult | **Topic:** Restricted mean survival difference | Original exam-style practice

- **A.** 17.5 event-free months
- **B.** 0.86 event-free months
- **C.** 1.3 additional event-free months within the first year
- **D.** An absolute risk reduction of 13 percentage points

<details><summary>Answer and explanation</summary>

**Correct: C. 1.3 additional event-free months within the first year**

- **A.** Incorrect: Adding means does not compare the groups.
- **B.** Incorrect: Dividing the estimates produces a ratio rather than a time difference.
- **C.** Correct: The difference is 9.4 − 8.1 = 1.3 months on the specified 12-month horizon.
- **D.** Incorrect: A time difference cannot be directly converted to a risk difference at a single date.

**Key point:** RMST differences use units of time and a specified horizon.

**Source:** https://pmc.ncbi.nlm.nih.gov/articles/PMC3922847/

</details>
