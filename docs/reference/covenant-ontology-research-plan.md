# Research Plan — A Validated, Coverage-Measured Covenant Ontology for Neurosymbolic Legal Reasoning

*Synthesis of two prior studies in this project: Study A (LSTA-anchored 5-cluster ontology, N=10 corpus) and Study B (2025–2026 construction/development gold-standard attempt, verified N=12, with a 15-class construction-overlay extension). This plan keeps Study A's cluster-table-with-definitions format and coverage-threshold framing, and folds in Study B's deeper construction overlay, EDGAR harvest recipe, fit-label stratification, and observed-vs-projected discipline.*

**Scope:** Ontology engineering only. The downstream neurosymbolic pipeline (Neo4j load, extraction loop, SMT/defeasible reasoners, banking-data integration, LLM Q&A) is explicitly out of scope here, but the ontology is designed as the vocabulary layer that pipeline will consume — see Objective O8 and the multi-axis design note.

---

## PART I — THE PLAN

### 1. Task

Construct a single, validated, machine-readable ontology (OWL 2 DL + SHACL) that represents the covenant structure of US-LSTA-style loan agreements, with first-class depth in construction/development lending, such that the ontology can serve as the symbolic vocabulary layer for a downstream neurosymbolic legal-reasoning system. The task consolidates the two existing draft ontologies, validates them empirically against a 2025–2026 gold-standard corpus of real executed agreements sourced from SEC EDGAR, extends the construction overlay where the corpus exposes gaps, and packages the result with definitions, external alignments, and a coverage metric.

### 2. Aim

A single ontology that simultaneously satisfies four aims: (a) **coverage** — ≥95% of covenant clauses observed in real construction/development agreements resolve to a defined class; (b) **interoperability** — every class either reuses a FIBO/LKIF/BOT concept by IRI or is explicitly flagged bespoke; (c) **reasoning-readiness** — the ontology cleanly separates deontic, numeric, and temporal semantics so downstream symbolic engines can attach without re-modelling; (d) **auditability** — every class carries a definition, an observed frequency band, an applicability label, and a provenance flag (established practice vs engineering judgment), so a domain lawyer can review it and an auditor can trace it.

### 3. Hypotheses

Falsifiable claims the empirical work will confirm or refute:

- **H1 (size–coverage).** A superset ontology of ~85–90 classes, with an MVP working subset of ~38–41 classes, covers ≥95% of covenant clauses in real construction/development loan agreements. *Refuted if* the MVP subset clears <90% on the N=50 corpus.
- **H2 (the bottleneck is construction, not corporate).** The corporate covenant taxonomy (affirmative, negative, financial, default/remedy) is near-saturated by the existing draft; the coverage bottleneck is the construction overlay, which requires ~15 additional classes beyond the original 8. *Refuted if* corporate clusters show <90% coverage at MVP size, or if construction overlay additions plateau coverage below target.
- **H3 (semantic separation is necessary and sufficient).** Representing each covenant along three orthogonal axes — deontic modality (obligation/permission/prohibition/power), scope (affirmative/negative/financial/information), and testing mechanic (maintenance/incurrence/springing, frequency, look-back) — is sufficient to capture covenant meaning for downstream reasoning, and avoids the combinatorial class explosion of deep inheritance. *Refuted if* clauses are systematically encountered that cannot be expressed on these three axes.
- **H4 (upper ontologies cover backbone + deontic, not construction).** FIBO and LKIF-Core provide reusable IRIs for the domain backbone and the deontic layer, but the construction overlay is largely bespoke (BOT covers only physical topology, not budget/draw/lien mechanics). *Refuted if* a maintained upper ontology is found that already models retainage, in-balance, draw conditions, or recourse carve-outs.

### 4. Objectives

Each objective states a deliverable and a success criterion.

- **O1 — Build the N=50 gold-standard corpus.** Execute the EDGAR harvest recipe (Appendix A) to assemble 50 real, full-text, executed construction/development loan agreements filed 2025–2026 (late-2024 permitted, capped at 5), each with a verified working `sec.gov` URL and a fit-label. *Success:* 50 documents pass the inclusion gate with ≥12 in the CORE + CRE-DEV strata; every URL resolves by direct fetch. *Current state:* 12 verified (Appendix B); 38 to harvest.
- **O2 — Code the corpus and produce stratified frequency tables.** For every document, record presence/absence of each clause type across all five clusters, including the candidate new construction clauses. Produce frequency tables pooled and broken out by fit-label cohort. *Success:* a clause × document coding matrix with inter-annotator agreement (κ) ≥ 0.75 on a 10-document double-coded subset.
- **O3 — Consolidate the two draft ontologies into one master class list.** Merge Study A's five clusters with Study B's 15 new construction classes into a single superset, deduplicated, with one-line definitions, parents, key properties, and alignment IRIs (Part II). *Success:* a single class list with no duplicate or contradictory parentage, every class defined.
- **O4 — Refine by observed frequency.** Promote any recurring uncoded clause into a class; demote rarely-observed classes (current candidates: CapExLimit, ERISA-as-standalone, SaleLeaseback) to conditional or to a `BespokeCovenant` free-text payload. *Success:* every promoted class appears in ≥3 documents; every demoted class justified by <30% pooled frequency.
- **O5 — Formalize in OWL 2 DL + SHACL with the multi-axis design.** Encode classes and subclass axioms in OWL; encode the orthogonal axes and required-property constraints (e.g., a `FinancialCovenant` must carry a threshold, an operator, a tested metric, and a testing mechanic) as SHACL shapes rather than deep OWL inheritance. *Success:* the ontology passes an OWL 2 DL reasoner (HermiT/ELK/Pellet) with no unsatisfiable classes, and SHACL validation flags every malformed instance in a planted-error test set.
- **O6 — Align to FIBO / LKIF / BOT.** Attach `skos:exactMatch` / `skos:closeMatch` (or `owl:equivalentClass` where defensible) IRIs to every class with a real external counterpart; mark the rest bespoke. Pin a specific FIBO release and cache the LKIF-Core and BOT sources locally. *Success:* every backbone and deontic class carries an external IRI; coverage of the alignment is documented.
- **O7 — Validate.** Run four validation gates: (i) **coverage** — re-run the size-vs-coverage curve on N=50; (ii) **reasoner consistency** — DL satisfiability; (iii) **constraint correctness** — SHACL against planted errors; (iv) **expert review** — a domain lawyer (or the user acting in that role) confirms definitions and parentage on a stratified sample. *Success:* MVP subset ≥90% coverage, ≥95% at ~41 classes; zero unsatisfiable classes; expert sign-off on ≥95% of reviewed classes.
- **O8 — Package for the neurosymbolic handoff.** Produce a short interface spec stating what the ontology exposes to the downstream system: typed homes for deontic content (so a defeasible engine can attach rules), numeric-constraint slots (threshold/operator/metric, so an SMT/Python layer can compute pass/breach), and temporal-trigger slots (test dates, cure periods, step-downs, so a temporal layer can sequence them). *Success:* the spec lets the pipeline team attach reasoners without modifying the ontology.

### 5. Resources

**Data (free).** SEC EDGAR full-text search and the EDGAR archive; the SIC-code list and Boolean query set in Appendix A. No paid data subscription required for the corpus.

**Upper-ontology sources.** FIBO (pin a named release, e.g. a recent Production build, from the EDM Council/OMG distribution); LKIF-Core (retrieve from the Rinke Hoekstra GitHub mirror and cache — the Estrella project is dormant); BOT (`https://w3id.org/bot#`). All three are free.

**Tooling.** Protégé for authoring the ontology in OWL/Turtle; an OWL 2 reasoner (HermiT, ELK, or Pellet) for consistency; a SHACL engine (pySHACL or TopBraid) for constraint validation. Neo4j + the neosemantics (n10s) plugin are needed only at the eventual load stage, not for authoring — note that n10s should import the small authored module, not the full external ontologies. A defeasible-rule engine (SPINdle or a DDLogic implementation) belongs to the downstream system, not this plan, but is named so the multi-axis design stays compatible with it.

**LLM assistance (the user's current stack).** Colab plus Gemini and Claude chat subscriptions are sufficient for *assisted clause coding* — using an LLM to pre-tag clauses in each agreement, which a human then verifies. The honest caveat carried from earlier in the project: chat subscriptions are not API access; if clause-coding is to be done programmatically at scale with controlled, repeatable sampling, a modest amount of API credit is required. For a 50-document corpus, manual-plus-LLM-assisted coding in the chat tools is workable.

**Human resource.** A legal domain reviewer (commercial real-estate / construction finance) for O7's expert-review gate, even if only for a stratified sample. This is the single resource most likely to be under-budgeted and most important to ontology quality.

**Starting artifacts.** The two prior research files in this project (Study A and Study B) are the consolidation inputs for O3.

### 6. Requirements and Limitations

**Requirements (binding on the deliverable).**
- Every class has a one-sentence definition. No undefined classes.
- Every class carries: a parent, key properties, an external alignment IRI **or** an explicit `bespoke` tag, an observed-frequency band, and an applicability label (All / Corporate / CRE-DEV / CORE-construction / HB-REV).
- The multi-axis design (modality × scope × testing-mechanic) is implemented via SHACL shapes, not deep inheritance, to prevent combinatorial class explosion (per H3).
- A `BespokeCovenant` escape valve exists with a free-text payload and a deontic-modality property, for the long tail (~2–5% of clauses per agreement) that should not be forced into named classes.
- Imports are release-pinned and cached; the ontology is versioned.
- Provenance flagging is preserved throughout: each design choice is marked **established practice (citable)** or **engineering judgment** (Part IV).

**Limitations (carried forward honestly from both studies).**
- **EDGAR self-selection.** The corpus is US public filers, which over-represents homebuilders and REIT-borrower CRE (who reliably file Exhibit-10 agreements) and under-represents private bank-club construction loans. The harvest consciously targets "Building Loan Agreement" exhibits in small-issuer 10-Qs to counterbalance, but the bias cannot be fully removed.
- **Sample-size confidence.** Mid-frequency clauses (30–70%) have wide confidence intervals until N=50 is reached and stratified. Study B reached only N=12 verified; this plan's frequency claims remain *estimates* until O1–O2 complete.
- **FIBO LOAN maturity.** Several FIBO LOAN ontologies are marked provisional; alignments to them must be re-validated when FIBO promotes LOAN to release maturity.
- **LKIF-Core dormancy.** LKIF is stable but unmaintained; it is reused as a namespace/IRI source, cached locally.
- **OWL is not a temporal or defeasible logic.** The ontology cannot itself express "if the cure period expires without cure, the event of default becomes exercisable," or baskets that grow over time, or the sequencing of default and acceleration. Those live in SHACL plus a downstream defeasible-rule layer. The ontology's job is to provide the *typed homes* for these, not to reason over them. This is a deliberate boundary, not a gap.
- **Jurisdiction.** US-LSTA for the MVP. European LMA and Russian-law differences are modelled as `governingLaw` properties and alignment annotations, **not** as new top-level classes (the deontic structure is identical; only headings and a few mechanics differ). The LMA/Russian extension is deferred until US coverage is stable at ≥95%.
- **The ontology is necessary but not sufficient** for the neurosymbolic system. It is the vocabulary layer; correctness of covenant evaluation comes from the downstream deterministic layers attaching to it.

### 7. Final Output Structure

The project produces six deliverables:

1. **The ontology file** — `covenant-ontology.ttl` (OWL 2 DL in Turtle), the machine artifact, with SHACL shapes either inline or in a companion `covenant-shapes.ttl`.
2. **The ontology specification document** — human-readable, in the five-cluster table format of Part II below: each cluster a table of Class · Definition · Parent · Key properties · Alignment IRI · Frequency band · Applicability. This is the reviewable artifact.
3. **The corpus appendix** — the N=50 document register: borrower, lender/agent, document type, date, fit-label, and verified `sec.gov` URL (Appendix B is its current 12-row seed).
4. **The frequency analysis** — the clause × document coding matrix, the pooled and per-cohort frequency tables, and the size-vs-coverage curve (Part III is the current projected version).
5. **The validation report** — results of O7's four gates (coverage, reasoner consistency, SHACL correctness, expert review), with κ for inter-annotator agreement.
6. **The neurosymbolic handoff spec** — O8's interface document.

---

## PART II — CONSOLIDATED TARGET ONTOLOGY (current draft, to be validated at N=50)

This is the merged superset of Study A and Study B. Total ≈ **87 classes** across five clusters; the **MVP working subset is ≈ 38–41 classes** (the Universal- and Common-band classes plus the CORE/CRE-DEV construction overlay). Frequency bands are current best estimates pending the N=50 re-run: **U** = Universal (≥90%), **C** = Common (50–90%), **L** = long-tail (<50%). Applicability: **All**, **Corp** (corporate-style deals), **CRE** (CRE-DEV facilities), **CORE** (ground-up construction loans), **HB** (homebuilder revolvers).

**Alignment prefix legend.** `fibo-fnd-agr-ctr:` = FIBO Agreements/Contracts; `fibo-loan-*` = FIBO LOAN module; `fibo-fbc-dae-dbt:` = FIBO Debt; `fibo-fnd-acc-cur:` = FIBO Currency/Amount; `fibo-fbc-fct-be:` = FIBO Business Entities; `lkif-norm:` = LKIF-Core norm.owl; `lkif-action:` = LKIF-Core action.owl; `bot:` = Building Topology Ontology. "bespoke" = no standard match.

### Cluster 1 — Domain Backbone (10 classes)

| Class | Definition | Parent | Key properties | Alignment | Band · Applic. |
|---|---|---|---|---|---|
| CreditAgreement | The master written agreement among borrower(s), lender(s) and agent(s) establishing facilities, pricing, repayment, covenants, representations, conditions and default mechanics. | `fibo-fnd-agr-ctr:MutualContractualAgreement` | hasParty, hasFacility, hasCovenant, hasRepresentation, hasEventOfDefault, governingLaw, effectiveDate, maturityDate | `fibo-fnd-agr-ctr:MutualContractualAgreement` | U · All |
| Facility | A specific credit line/tranche under a CreditAgreement with a commitment amount, purpose and tenor. | `fibo-loan-loan-loan:LoanContract` | commitmentAmount, currency, tenor, purpose, interestRate, hasDrawdown | `fibo-loan-loan-loan:LoanContract` | U · All |
| RevolvingFacility | A Facility whose drawn amount may be repaid and re-borrowed up to the commitment. | Facility | commitmentTerminationDate, swinglineSublimit, lcSublimit | bespoke | C · All |
| TermFacility | A Facility repaid on a fixed amortization (TLA) or single bullet (TLB), without re-borrowing. | Facility | amortizationSchedule, tlaOrTlb | bespoke | C · All |
| ConstructionFacility | A Facility advanced in scheduled draws against construction progress, with completion deadlines and budget controls. | Facility | constructionBudget, interestReserve, completionDate, inspectingEngineer | bespoke | C · CORE/CRE |
| Party | A natural or legal person bound by the agreement. Subclasses: Borrower, Lender, AdministrativeAgent, CollateralAgent, Guarantor, IssuingBank, SwinglineLender. | `fibo-fnd-agr-ctr:ContractParty` | playsRole, isOrganizedUnder | `fibo-fnd-agr-ctr:ContractParty` | U · All |
| Collateral | An asset or right pledged to secure repayment (real property, equity, accounts, IP). | `fibo-loan-typ-sec:Collateral` | securedAmount, hasLien, appraisedValue | `fibo-loan-typ-sec:Collateral` | C · All |
| Lien | A legal claim or encumbrance on Collateral securing the lender's repayment right. | (FIBO debt-security analog) | priority, liensOn, perfectionStatus | bespoke | C · All |
| Drawdown | A single advance of principal under a Facility, with a settlement date and amount. | `fibo-loan-loan-loan:LoanDrawdown` | drawdownDate, amount, borrowingType, interestPeriod | `fibo-loan-loan-loan:LoanDrawdown` | U · All |
| Indebtedness | The outstanding principal, interest, fees and other obligations owed under the agreement. | `fibo-fbc-dae-dbt:Debt` | principalOutstanding, accruedInterest, feesOwed | `fibo-fbc-dae-dbt:Debt` | U · All |

### Cluster 2 — Deontic / Hohfeldian Layer (8 classes)

| Class | Definition | Parent | Key properties | Alignment | Band · Applic. |
|---|---|---|---|---|---|
| NormativeProvision | Umbrella for any clause whose semantics is a deontic modality — obligation, permission, prohibition, or a normative power. | `fibo-fnd-agr-ctr:ContractualCommitment` | hasBearer, hasContent, hasCondition, hasException | `lkif-norm:Norm` | U · All |
| Obligation | A deontic state requiring its bearer to perform (or refrain); the deontic content of an affirmative covenant. | NormativeProvision | obligatedAction, dueBy, obligor, obligee | `lkif-norm:Obligation` | U · All |
| Prohibition | A deontic state forbidding an action; the deontic content of a negative covenant. | NormativeProvision | prohibitedAction | `lkif-norm:Prohibition` | U · All |
| Permission | An explicit permission for an otherwise-prohibited action; the semantics of baskets and carve-outs. | NormativeProvision | permittedAction, permittedUpTo | `lkif-norm:Permission` | U · All |
| ClaimRight | A first-order right to performance by another (correlative of an Obligation). | bespoke (Hohfeld) | correlativeDuty, holder | bespoke | C · All |
| Power | A second-order ability to alter another party's legal position (e.g. acceleration). | bespoke (Hohfeld) | exercisableUpon, correlativeLiability | bespoke | U · All |
| Liability | The correlative of Power — being subject to a legal-position change. | bespoke (Hohfeld) | liableTo | C · All |
| Immunity | The correlative of Disability — not being subject to a particular Power (e.g. release/waiver). | bespoke (Hohfeld) | immuneFrom | L · All |

### Cluster 3 — Covenant Layer (33 classes)

**3a — Covenant roots**

| Class | Definition | Parent | Key properties | Alignment | Band · Applic. |
|---|---|---|---|---|---|
| Covenant | A binding promise as to conduct or financial condition during the loan, breach of which may trigger an Event of Default. | NormativeProvision; `fibo-fnd-agr-ctr:ContractualCommitment` | hasModality, hasScope, hasTestingMechanic | `fibo-fnd-agr-ctr:ContractualCommitment` (breach via `BreachOfCovenant`) | U · All |
| AffirmativeCovenant | A Covenant requiring the borrower to *do* something. | Covenant; Obligation | — | bespoke | U · All |
| NegativeCovenant | A Covenant restricting borrower action. | Covenant; Prohibition | — | bespoke | U · All |
| InformationCovenant | Affirmative covenants requiring delivery of statements, certificates, budgets and notices. | AffirmativeCovenant | deliverable, frequency | bespoke | U · All |
| RegulatoryComplianceCovenant | Parent for compliance-with-law obligations (ERISA, sanctions/AML, anti-corruption, environmental) folded under one root rather than separate top-level classes. | AffirmativeCovenant | regulatoryRegime | bespoke | U · All |

**3b — Financial covenants**

| Class | Definition | Parent | Key properties | Alignment | Band · Applic. |
|---|---|---|---|---|---|
| FinancialCovenant | A Covenant expressed as a numerical test on financial metrics, tested on specified dates against thresholds. | Covenant | testedMetric, threshold, operator, testingMechanic | bespoke | U · All |
| MaintenanceCovenant | A FinancialCovenant tested periodically regardless of borrower action; breach is automatic on failure. | FinancialCovenant | testFrequency | bespoke | C · CRE/Corp |
| IncurrenceCovenant | A FinancialCovenant tested only on a specified borrower action (debt, dividend, acquisition); dominant in cov-lite. | FinancialCovenant | triggeringAction | bespoke | C · Corp |
| LeverageRatioCovenant | Caps Debt (Total/Senior/Secured/First-Lien) to EBITDA. | MaintenanceCovenant / IncurrenceCovenant | debtVariant, ebitdaDefinition | bespoke | C · Corp |
| InterestCoverageCovenant | Minimum ratio of EBITDA (or EBIT) to interest expense. | FinancialCovenant | period | bespoke | C · Corp |
| FixedChargeCoverageCovenant | Minimum ratio of EBITDA-less-capex to fixed charges (interest + scheduled principal + rent). | FinancialCovenant | fixedChargeDefinition | bespoke | C · Corp/MM |
| DebtServiceCoverageCovenant | Minimum ratio of NOI (or EBITDA) to scheduled debt service; the dominant CRE financial covenant. | FinancialCovenant | noiDefinition, debtServiceDefinition | bespoke | C · CRE |
| LoanToValueCovenant | Maximum ratio of outstanding loan to appraised value (LTV) or cost (LTC). | FinancialCovenant | valuationBasis, appraisalFrequency | bespoke | C · CRE |
| DebtYieldCovenant | Minimum ratio of NOI to outstanding loan balance — a rate-independent stress test. | FinancialCovenant | noiDefinition | bespoke | L · CRE |
| MinimumNetWorthCovenant | Floor on borrower/guarantor (tangible) net worth, often closing-date plus a share of cumulative net income. | FinancialCovenant | baseAmount, buildUpPercent | bespoke | C · All |
| MinimumLiquidityCovenant | Floor on cash + equivalents (sometimes + undrawn revolver). | FinancialCovenant | liquidityDefinition | bespoke | C · All |
| CapExLimitCovenant | Caps annual capital expenditure (sometimes with carry-forward). *Demotion candidate (see Part II note).* | NegativeCovenant; FinancialCovenant | annualCap, carryForward | bespoke | L · Corp/MM |

**3c — Negative covenants**

| Class | Definition | Parent | Key properties | Alignment | Band · Applic. |
|---|---|---|---|---|---|
| NegativePledge | Prohibits Liens other than Permitted Liens. | NegativeCovenant | permittedLiens | bespoke | U · All |
| IndebtednessLimit | Restricts additional Indebtedness outside Permitted Indebtedness. | NegativeCovenant | permittedDebt | bespoke | U · All |
| RestrictedPaymentsLimit | Restricts dividends, buybacks, and subordinated-debt prepayment. | NegativeCovenant | permittedPayments | bespoke | C · Corp |
| InvestmentsLimit | Restricts loans, advances, acquisitions and equity investments. | NegativeCovenant | permittedInvestments | bespoke | C · All |
| AssetDispositionLimit | Restricts sales/transfers outside thresholds and ordinary-course carve-outs. | NegativeCovenant | dispositionThreshold | bespoke | C · All |
| FundamentalChangesLimit | Restricts mergers, consolidations, liquidation, dissolution. | NegativeCovenant | — | bespoke | U · All |
| AffiliateTransactionsLimit | Requires affiliate transactions at arm's length, subject to carve-outs. | NegativeCovenant | dollarThreshold | bespoke | C · All |
| RestrictiveAgreementsLimit | Anti-burden clause restricting new third-party restrictions that impair the loan. | NegativeCovenant | — | bespoke | C · Corp |
| SaleLeasebackLimit | Restricts sale-and-leaseback transactions. *Conditional on fit-label.* | NegativeCovenant | — | bespoke | C · CRE/Corp |

**3d — Affirmative covenants & mechanics**

| Class | Definition | Parent | Key properties | Alignment | Band · Applic. |
|---|---|---|---|---|---|
| UseOfProceedsCovenant | Restricts use of proceeds to specified purposes (project-specific in construction). | AffirmativeCovenant | permittedUses | bespoke | U · All |
| InsuranceMaintenanceCovenant | Requires specified insurance (incl. builder's risk on construction deals). | AffirmativeCovenant | requiredCoverages | bespoke | U · All |
| Basket | A dollar/percentage allowance for an otherwise-prohibited action; types: general, ratio-based, grower, available-amount, starter. | Permission | basketType, capAmount, growerFormula | bespoke | U (mechanism) · All |
| EquityCure | A sponsor/borrower power to inject equity that retroactively cures a financial-covenant breach; usually capped (e.g. 5 over life, ≤2 consecutive). | Power | cureCap, consecutiveLimit | bespoke | L · Corp |
| StepDown | A scheduled tightening/loosening of a financial-covenant threshold over time. | bespoke | schedule | bespoke | L · CRE/Corp |
| CovenantTestingMechanic | The metadata of a financial test: frequency, test date, look-back (TTM/LTM), pro-forma adjustments. | bespoke | frequency, testDate, lookbackPeriod, proFormaAdjustments | bespoke | (intrinsic) · All |
| ComplianceCertificate | A periodic officer's certificate evidencing covenant computation and absence of default. | Document; evidences InformationCovenant | period, signatory | bespoke | U · All |

### Cluster 4 — Default & Remedy Layer (13 classes)

| Class | Definition | Parent | Key properties | Alignment | Band · Applic. |
|---|---|---|---|---|---|
| EventOfDefault | A defined occurrence that, after any grace period, entitles lenders to remedies including acceleration. | `fibo-fnd-agr-ctr:BreachOfContract` | hasGracePeriod, triggersRemedy | FIBO BreachOfContract analog | U · All |
| PaymentDefault | Failure to pay principal, interest or fees when due (often with grace for non-principal). | EventOfDefault | gracePeriodDays | bespoke | U · All |
| CovenantBreach | Failure to comply with an affirmative, negative or financial covenant, subject to cure. | EventOfDefault | breachedCovenant, cureWindow | `fibo-fnd-agr-ctr:BreachOfCovenant` | U · All |
| CrossDefault | Default triggered by default/acceleration under other debt above a threshold. | EventOfDefault | threshold, crossAccelerationOnly | bespoke | U · All |
| InsolvencyEvent | Bankruptcy filing, receiver appointment, general assignment, or similar. | EventOfDefault | automaticAcceleration | bespoke | U · All |
| JudgmentDefault | Entry of an unsatisfied money judgment above a threshold, undischarged/unstayed for a period. | EventOfDefault | threshold, stayPeriod | bespoke | U · All |
| ChangeOfControlDefault | Ownership change above a threshold (typically 35–50%) triggers default or mandatory prepayment. | EventOfDefault | controlThreshold | bespoke | U · All |
| InvalidityEvent | A Loan Document becomes unenforceable or a Lien ceases to be perfected/first-priority. | EventOfDefault | — | bespoke | C · All |
| MaterialAdverseEffect | A materiality qualifier and/or standalone EoD: an event materially adversely affecting business, condition, performance ability, or the Lien. | qualifier / EventOfDefault | definitionScope | bespoke | C (as EoD) / U (as qualifier) · All |
| GracePeriod | A defined window after a default trigger during which the borrower may cure before remedies become exercisable. | bespoke | durationDays, appliesTo | bespoke | U · All |
| AccelerationRemedy | The lender power (majority vote; automatic on bankruptcy) to declare obligations immediately due. | Power | votingThreshold, automaticTriggers | bespoke | U · All |
| Waiver | A lender consent modifying or excusing compliance; voting thresholds vary (majority / supermajority / unanimous "sacred rights"). | bespoke | votingThreshold, scope | bespoke | U (mechanism) · All |
| RepresentationAndWarranty | A factual statement made at closing (and brought down at each borrowing) that, if materially false, is an EoD. | `fibo-fnd-agr-ctr:Representation` | broughtDownAt, materialityQualifier | `fibo-fnd-agr-ctr:Representation` | U · All |

### Cluster 5 — Construction Overlay (23 classes: 8 original + 15 added)

*Original overlay (Study A).*

| Class | Definition | Parent | Key properties | Alignment | Band · Applic. |
|---|---|---|---|---|---|
| Project | The real-property project financed — land plus improvements under construction. | `bot:Site` | siteArea, improvements | `bot:Site` | C · CORE/CRE |
| ConstructionMilestone | A defined construction-progress event (foundation, top-out, C/O, completion) conditioning draws or extensions. | bespoke | milestoneType, targetDate | loosely `bot:Element` | C · CORE |
| CompletionGuaranty | A guarantor obligation to complete construction lien-free if the borrower fails. | Power/Obligation (third-party) | guarantorParty, scope | bespoke | C · CORE/CRE |
| InBalanceTest | A continuous test that undrawn commitment + equity + pre-leasing income suffice to complete on budget. | MaintenanceCovenant | balanceFormula | bespoke | C · CORE |
| DrawAdvanceCondition | Conditions to each construction draw (inspector cert, lien waivers, no default, in-balance). | `fibo-fnd-agr-ctr:ConditionPrecedent` | requiredItems | `fibo-fnd-agr-ctr:ConditionPrecedent` | C · CORE |
| LienWaiver | Contractor/subcontractor waivers of mechanics'-lien rights through a date, required for draws. | bespoke | throughDate, conditionalOrUnconditional | bespoke | C · CORE |
| LeasingCovenant | Requires achieving pre-leasing or post-stabilization leasing thresholds by dates. | AffirmativeCovenant | leasingThreshold, deadline | bespoke | L · CRE |
| CompletionDeadline | The drop-dead date for substantial completion; failure is an EoD. | bespoke | deadlineDate, extensionRights | bespoke | C · CORE |

*Added overlay (Study B; each justified by the verified cohort and citable construction-finance practice — AIA G702/G703, ABA Model Construction Loan Agreement, ALTA endorsements, rating-agency SPE criteria).*

| Class | Definition | Parent | Key properties | Alignment | Band · Applic. |
|---|---|---|---|---|---|
| Retainage | A percentage (typically 5–10%) of each progress payment withheld pending substantial completion and lien-waiver delivery. | DrawAdvanceCondition | retainagePercent, releaseTrigger, holder | bespoke (rel. `fibo-fnd-acc-cur:MonetaryAmount`) | L/U-in-CORE · CORE |
| StoredMaterials | Conditions for advancing against materials purchased and stored but not yet installed. | DrawAdvanceCondition | storedOnSite, bailmentRequired, insuredFor, inspectionRequired | bespoke | L · CORE |
| ChangeOrderLimit | Per-change and cumulative thresholds above which a change order needs lender consent. | NegativeCovenant ∩ overlay | singleOrderCap, cumulativeCap, consentParty | bespoke | C-in-CORE · CORE |
| ContingencyReserve | A budget line for unanticipated overruns, usable only with lender consent. | BudgetLineItem | initialAmount, reallocationConsent, hardOrSoft | bespoke | C-in-CORE · CORE |
| HardSoftCostSegregation | Requirement to separate hard from soft costs with sub-limits and reallocation limits. | ConstructionBudget | hardSubLimit, softSubLimit, crossReallocationProhibited | bespoke | C-in-CORE · CORE |
| BalancingPayment | Borrower obligation, on an out-of-balance determination, to deposit the projected deficiency before further advances. | AffirmativeCovenant ∩ overlay (complements InBalanceTest) | deficiencyFormula, depositDeadline, depositAccount | bespoke | C-in-CORE · CORE |
| ForceMajeureCompletionExtension | Defined causes (weather, strike, supply chain) that toll the completion deadline within a hard cap. | CompletionDeadline | eligibleCauses, noticeDays, outsideCapDays | `lkif-action:Excuse` (loose) | C · CORE |
| ContractorArchitectConsentAndAssignment | Tri-party consent under which contractor/architect continue for the lender on takeover and assign plans/contracts as collateral. | CollateralAssignment ∩ overlay | consentingParty, continuationObligation, lienSubordination | bespoke | C · CORE |
| PaymentAndPerformanceBond | A surety bond from the GC naming the lender as dual obligee. | CreditSupport (sibling of Guaranty) | suretyRating, penalSum, dualObligee | `fibo-fnd-agr-ctr:Suretyship` (close) | L · CORE |
| MechanicsLienIndemnity | Borrower/guarantor obligation to discharge or bond any mechanic's lien within a period and indemnify the lender. | IndemnityClause | dischargeDeadline, bondingPermitted, indemnifiedParties | bespoke | C · CORE |
| SinglePurposeEntityCovenant | Bankruptcy-remoteness restrictions: single asset, no other debt, separateness covenants, independent director. | NegativeCovenant ∩ EntityIntegrity | independentDirectorRequired, separatenessCovenants, singleAssetRequired | bespoke (rel. `fibo-fbc-fct-be:LegalEntity`) | C · CRE |
| RecourseCarveOutGuaranty | "Bad-boy" guaranty springing the non-recourse loan into recourse on enumerated bad acts (fraud, voluntary bankruptcy, prohibited transfer, misapplication, environmental). | Guaranty | triggeringActs, springingScope, guarantorParty | bespoke | C · CRE |
| InterestReserveReplenishment | A reserved sub-limit paying interest during construction, requiring replenishment/recourse if depleted before stabilization. | Reserve ∩ overlay | initialReserve, depletionTrigger, replenishmentSource | bespoke | C-in-CORE · CORE |
| CashManagementLockbox | Direction of project income into a lender-controlled account with soft/hard/springing control. | CollateralControl | lockboxType, controlTrigger, permittedDisbursements | `fibo-fnd-acc-cur:DepositAccount` (rel.) | C · CRE |
| SpringingRecourse | Full conversion to recourse on catastrophic events (voluntary bankruptcy, prohibited transfer), distinct from per-loss carve-outs. | RecourseCarveOutGuaranty (subclass) | catastrophicTriggers | bespoke | L · CRE |

### Multi-axis design note (implements H3)

Rather than minting classes like `AffirmativeFinancialMaintenanceCovenant`, each covenant instance is typed on three orthogonal axes enforced by SHACL: **modality** (Obligation / Prohibition / Permission / Power), **scope** (Affirmative / Negative / Financial / Information), and **testing mechanic** (Maintenance / Incurrence / Springing; frequency; look-back; pro-forma). Plus boolean flags `isSpringing`, `isIncurrenceOnly` capture the cov-lite shift without new classes. This keeps the class count at ~87 instead of exploding into the hundreds, and it gives the downstream reasoners exactly the slots they need (see O8).

### Demotions (from O4)

`CapExLimitCovenant` (implicitly handled by budget + change-order clauses in CRE/construction), standalone `ERISA` covenant (folded under `RegulatoryComplianceCovenant`), and `SaleLeasebackLimit` (frequent in CRE/REIT, absent in single-asset construction) are marked **conditional**: retained in the superset but excluded from the MVP subset and tagged for the `BespokeCovenant` payload when they appear rarely.

---

## PART III — COVERAGE TARGETS & VALIDATION GATES (projected; to be re-run at N=50)

Merged from both studies. Study A's N=10 curve, shifted right by Study B's N=12 observation that the construction tail needs more classes for the last few percent:

| Coverage target | Study A (N=10) | Current projection (toward N=50) | MVP implication |
|---|---|---|---|
| 70% | 14 classes | ~16 classes | LSTA backbone + affirmatives + standard negatives + EoD |
| 90% | 22 classes | ~26 classes | + core financial covenants + key construction overlay |
| 95% | 30 classes | ~34 classes | + CRE/CORE construction overlay |
| 98% | 36 classes | ~41 classes | + rare bespoke (debt yield, equity cure, FCCR, SPE, bad-boy) |
| ceiling | 55+ | 55+ | long tail → `BespokeCovenant` free-text, not new classes |

**Validation gates (O7):** (i) coverage — MVP subset ≥90%, ~41 classes ≥95% on N=50, stratified by fit-label; (ii) reasoner — zero unsatisfiable classes under HermiT/ELK/Pellet; (iii) SHACL — 100% detection on a planted-error set (e.g. a FinancialCovenant missing its threshold); (iv) expert review — ≥95% of a stratified class sample signed off by a construction-finance lawyer; inter-annotator κ ≥ 0.75 on the double-coded subset.

---

## PART IV — ESTABLISHED PRACTICE vs ENGINEERING JUDGMENT

**Established practice (citable).**
- Ontology *module extraction* (build a small module, map into the big standards) — Grau, Horrocks, Sattler et al., locality-based modules / conservative extensions (~2007–2009).
- T-Box / A-Box separation — core OWL / description-logic practice.
- SKOS `exactMatch` / `closeMatch` alignment — W3C SKOS Recommendation.
- FIBO modular architecture and Contract/Covenant/Representation/ConditionPrecedent classes — EDM Council / OMG FIBO.
- LKIF-Core Obligation/Permission/Prohibition + Norm pattern — Hoekstra, Breuker et al. (LKIF-Core).
- Hohfeldian Power/Liability for second-order relations — Hohfeld (1913) and successor literature.
- LSTA covenant taxonomy (affirmative/negative/financial; maintenance vs incurrence) — Bellucci & McCluskey, *The LSTA's Complete Credit Agreement Guide*, 2nd ed.
- Cov-lite incidence/trajectory — PitchBook LCD; Federal Reserve Bank of Dallas WP 2311 (Bräuning, Ivashina & Ozdagli, 2023); Ivashina & Vallée, *Weak Credit Covenants* (HBS/NBER WP w27316, 2024); Paul Weiss; Proskauer Private Credit Insights (14th–15th).
- Construction-loan mechanics (retainage, stored materials, draw conditions, lien waivers, in-balance, completion guaranty, SPE, bad-boy/recourse carve-out) — AIA G702/G703, ABA Model Construction Loan Agreement commentary, ALTA endorsements, rating-agency SPE criteria.
- Defeasible deontic logic as the downstream target — Governatori et al.; Horner, Mateis, Governatori & Ciabattoni, *Toward Robust Legal Text Formalization into Defeasible Deontic Logic using LLMs*, arXiv:2506.08899 (2025).

**Engineering judgment (no clean citation; recommended on functional grounds, open to debate).**
- The multi-axis (modality × scope × testing-mechanic) design instead of deep inheritance.
- The Hohfeldian Power/Liability extension to LKIF (LKIF lacks first-class Powers; without them, acceleration/equity-cure/waiver can't be modelled consistently).
- `Basket` as a `Permission` rather than a NegativeCovenant exception (baskets are permissive and often grow).
- MAE as both a standalone EoD and a qualifier on other provisions.
- Folding ERISA/sanctions/anti-corruption under one `RegulatoryComplianceCovenant` root.
- The specific demotions in Part II.
- The right-shift of the coverage curve toward N=50 (based on N=12, pending confirmation).

---

## APPENDIX A — N=50 EDGAR Harvest Recipe (executes O1)

**Primary tool:** SEC EDGAR full-text search (`https://efts.sec.gov/LATEST/search-index?q=...`) opened in a browser, or the human UI at `https://www.sec.gov/cgi-bin/browse-edgar` filtered by SIC. (Note from Study B: the bare-URL fetcher could not reliably pass the `q` query string to the `efts` endpoint; use the browser UI, a `User-Agent`-tagged direct call, or a JSON wrapper such as `sec-api.io`.)

**SIC codes to enumerate (2025–2026 10-K/10-Q/8-K/S-1 exhibits):** 1521 (single-family contractors), 1531 (operative builders / homebuilders), 6552 (land subdividers & developers), 6770 (blank-check / development SPACs), 6798 (REITs, incl. development REITs), 6500/6512 (operators of apartment/commercial buildings), 1623 (water/sewer/pipeline construction).

**Boolean queries (date 2025-01-01 → 2026-06-06; forms 8-K, 10-K, 10-Q, S-1):** "construction loan agreement"; "building loan agreement"; "development loan agreement"; "acquisition and development" loan; "construction-to-permanent"; "completion guaranty" AND "construction loan"; "in-balance" AND "construction loan"; "retainage" AND "loan agreement"; "bad boy" guaranty; "recourse carve-out" guaranty; "interest reserve" "construction".

**Inclusion gate (each candidate must pass all five):** (1) executed agreement, not a summary or 8-K narrative; (2) borrower is a construction co., RE developer, homebuilder, or development-stage RE entity; (3) lender side is a bank, insurer, debt fund, or syndicate; (4) filed/executed 2025-01-01 → 2026-06-06 (late-2024 OK, capped at 5); (5) URL resolves to `https://www.sec.gov/Archives/edgar/data/<CIK>/<ACCESSION>/<file>.htm`.

**Fit labels:** CORE (titled Construction/Building Loan Agreement; draw schedule, in-balance, completion deadline, retainage, lien waivers); A&D (acquisition & development); HB-REV (homebuilder revolver with stage-based borrowing base); CRE-DEV (CRE ground-up development facility); CRE-TERM (general CRE term loan with construction sub-facility or completion guaranty). Do **not** pad with pure corporate revolvers lacking a construction/RE nexus; stratify reporting by label.

**Next 38 issuers to enumerate (CIK lookup → Exhibit-10 scan):** D.R. Horton (882184), PulteGroup (822416), Toll Brothers (794170), Tri Pointe (1561680), Meritage (833079), Beazer (915840), M/I Homes (799292), M.D.C. (773141), LGI (1580670), Dream Finders (1825088), Century Communities (1576940), Green Brick (1373670), Landsea (1721386), Hovnanian (357294), Forestar (1406587), Five Point (1574197), Howard Hughes (1498828), St. Joe (745308), AvalonBay (915912), plus Mid-America Apartment, Camden, BRT Apartments, NexPoint Real Estate Finance, Plymouth Industrial, Rexford, Terreno, Phillips Edison, Whitestone, Saul Centers, Urstadt Biddle, Acadia Realty, Roberts Realty, Wheeler REIT, Power REIT, Generation Income Properties, Postal Realty, NetSTREIT, Modiv, One Liberty Properties. Scan each FY2025 10-K and 2026 10-Q exhibit list for construction/building/development loan agreements or credit agreements with construction sub-facilities.

---

## APPENDIX B — Verified Seed Cohort (N=12 of target 50; real `sec.gov` URLs)

These are the documents whose URLs were directly returned by EDGAR search and inspected in Study B. They are the harvest's confirmed starting point; 38 more are required to reach N=50 via Appendix A, each URL verified by direct fetch before being added.

| # | Borrower | Lender / Agent | Document | Date | Fit | URL |
|---|---|---|---|---|---|---|
| 1 | Sugar Phase 1, LLC (Safe & Green Development) | Construction Loan Services II, LLC | Loan Agreement No. 75002 (residential development) | Jan 16 2025 | CORE | https://www.sec.gov/Archives/edgar/data/0001959023/000121390025005547/ea022831801ex10-1_safe.htm |
| 2 | RPT Terra Nova Plaza LLC et al. (RREEF Property Trust) | Wells Fargo Bank NA (Admin Agent) | Fifth Amendment to Second A&R Revolving Loan Agreement | Aug 25 2025 | CRE-TERM | https://www.sec.gov/Archives/edgar/data/0001542447/000154244725000098/fifthamendmenttosecondarlo.htm |
| 3 | FNLR Logistics / FNLR Grocery LLC (Fortress Net Lease REIT) | Bank of America NA (Admin Agent) | Loan Agreement ($347.5M) | Sep 19 2025 | CRE-DEV | https://www.sec.gov/Archives/edgar/data/1966394/000119312526126080/ck0001966394-ex10_25.htm |
| 4 | 3D Printing Dev, LLC (Northann Corp.) | 3DFLOR Opportunity, LP | EB-5 Loan Agreement ($24M, construction) | Jan 21 2025 | CORE | https://www.sec.gov/Archives/edgar/data/0001923780/000157587225000217/or076_ex10-1.htm |
| 5 | Champion Home Builders, Inc. (Champion Homes) | Wells Fargo Bank NA (Admin/Collateral Agent) | Second A&R Credit Agreement | Jul 28 2025 | HB-REV | https://www.sec.gov/Archives/edgar/data/0000090896/000095017025099643/sky-ex99_1.htm |
| 6 | KB Home | Bank of America NA (Admin Agent) + syndicate | Credit Agreement (revolving) | Nov 12 2025 | HB-REV | https://www.sec.gov/Archives/edgar/data/0000795266/000079526626000017/kbh-113025x10kexhibit1024.htm |
| 7 | TopBuild Corp. | Bank of America NA (Admin Agent) | Amendment No. 5 to A&R Credit Agreement | May 16 2025 | CRE-TERM (tangential) | https://www.sec.gov/Archives/edgar/data/0001633931/000155837025007965/bld-20250516xex10d16.htm |
| 8 | Lennar Corporation | JPMorgan Chase Bank NA (Admin) + JLAs | Delayed Draw Term Loan Credit Agreement ($1.61B) | May 14 2025 | HB-REV | https://www.sec.gov/Archives/edgar/data/0000920760/000162828025026533/len-20250514.htm |
| 9 | VineBrook Homes Trust, Inc. | Ohio State Life Insurance Co. | Secured $10M Revolving Credit Loan Agreement | Feb 28 2025 | HB-REV (SFR) | https://www.sec.gov/Archives/edgar/data/0001755755/000143774925005898/vhti20250228_8k.htm |
| 10 | VineBrook Homes Operating Partnership, L.P. | Admin Agent (syndicate) | Credit Agreement | Sep 11 2025 | HB-REV (SFR) | https://www.sec.gov/Archives/edgar/data/0001755755/000175575525000018/vhti-2025930x10qxex103.htm |
| 11 | 65 E. Adams (ACRES Commercial Realty as Guarantor) | DL RCF I Loan Holdings, LLC (Agent) | Guaranty of Completion + Repayment & Completion Guaranty (Chicago hotel/retail) | Sep 12 2025 | CRE-DEV | https://www.sec.gov/Archives/edgar/data/0001332551/000119312525207376/acr-ex10_1.htm · https://www.sec.gov/Archives/edgar/data/0001332551/000119312525207376/acr-ex10_6.htm |
| 12 | Lennar / U.S. Home LLC (Millrose Properties) | Millrose Properties, Inc. (Owner) | Payment & Performance Guaranty + Master Construction Agreement | Feb 7 2025 | CORE (land-bank construction) | https://www.sec.gov/Archives/edgar/data/0002017206/000119312525022336/d760441dex1013.htm |

*Exclusions noted in Study B (do not re-add):* Construction Partners 8-Ks (registrant signatures, not credit-agreement exhibits); Wells Fargo Commercial Mortgage Trust series (securitization PSAs, not borrower-side loans); Sunrise Realty Trust (a CRE *lender*, not a borrower); amendments (#2, #7) must be paired with their underlying base agreements for coding.

— End of research plan —
