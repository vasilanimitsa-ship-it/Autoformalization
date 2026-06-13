# DECISIONS.md — serialization decisions forced by schema validation

Every change the Relax-NG/XSD schemas force on our LegalRuleML templates gets one
entry here: what we wrote → what the schema required → which workbook/template it
back-propagates to. This file is the answer sheet to the open items flagged in the
Cluster-3/Cluster-4 workbooks.

Spec precedence note (Core spec §3.1): where the schemas and the Vocabulary
disagree, the **Vocabulary takes precedence** — log discrepancies, do not silently
bend the model. Where the schema is merely stricter as a dialect matter, fix via a
**semantics-preserving transformation** (e.g. rule-splitting) and record it as such.

Schema pinned: OASIS LegalRuleML Core Spec v1.0, **OASIS Standard, 30 Aug 2021**
(`legalruleml-core-spec-v1.0-os.zip`). Record your file checksums here after
download (the OASIS manifest lists official MD5/SHA-1 values):
- lrml-compact.xsd : sha1 = ____________
- lrml-compact.rnc : sha1 = ____________

---

## Resolved before the first run (settled from the spec text itself)

### D-01 · RuleML slot syntax: attribute form → key-child + filler-child  [APPLIED]
- **We wrote (C3/C4 workbooks):** `<ruleml:slot key="operator"><ruleml:Ind iri="op:LE"/></ruleml:slot>`
- **Spec requires (§5.10.5 + Example 8):** the slot key is the **first child**, the
  filler the second — RuleML slots take no `@key` attribute:
  `<ruleml:slot><ruleml:Ind>operator</ruleml:Ind><ruleml:Ind iri="op:LE"/></ruleml:slot>`
- **Applied in:** golden file #1 throughout (incl. Bearer/AuxiliaryParty slots,
  which follow spec Example 8: `<ruleml:slot><lrml:Bearer iri=…/><ruleml:Ind>X</ruleml:Ind></ruleml:slot>`).
- **Back-propagate to:** ALL 12 templates in both workbooks (C3: T-FIN, T-NEG,
  T-INFO, T-PERM, T-POWER; C4: T-EOD, T-PENALTY, T-GRACE, T-WAIVER, T-CROSS, T-REP)
  once the schema run confirms.

### D-03 · RuleML-namespace `@key` values are CURIEs — leading colon required  [APPLIED, run 1]
- **Schema verdict (run 2026-06-11):** `'rule-levratio' is not a valid value of the
  union type '{http://ruleml.org/spec}key.value'` — on every `ruleml:Rule` and
  `ruleml:Time` key. LegalRuleML-namespace keys (`ps-levratio`,
  `accel-penaltyStatement`, `obl-cure`…) passed untouched: bare xsd:ID is correct THERE.
- **Rule of thumb:** `lrml:* key="x"` (bare) · `ruleml:* key=":x"` (CURIE) ·
  references to either: `keyref="#x"`. Matches spec §5.11–5.12 and its own
  example `key=":ruletemplate3"`.
- **Back-propagate to:** every template that keys a `ruleml:Rule` (all 12).

### D-04 · `ruleml:Ind @iri` rejects `#fragment` — same-document refs become `:name` CURIEs  [APPLIED, run 1]
- **Schema verdict (run 2026-06-11):** `'#grace-levratio-ctx' is not a valid value
  of the union type '{http://ruleml.org/spec}iri.value'`.
- **Applied:** atom-level references to statements/contexts now use empty-prefix
  CURIEs: `iri=":eod-levratio"`, `iri=":grace-levratio-ctx"`. Ontology CURIEs
  (`cov:…`, `party:…`, `op:…`) were accepted as-is (XSD checks CURIE *form*;
  prefix bindings are our job via `lrml:Prefix` — TODO when we add Prefix blocks).
- **Back-propagate to:** T-EOD (guard atom), T-WAIVER (scope/Waived atoms).
- **TODO closed by D-06 (S2):** the `lrml:Prefix` bindings now exist; canonical
  IRIs live in `pipeline/prefixes.json`.

### D-06 · `lrml:Prefix` block — CURIE bindings for ontology namespaces  [APPLIED, S2 / run 2026-06-11]
- **We wrote (S2):** one empty `lrml:Prefix` per namespace, placed at the top of
  the root before `LegalSources`:
  `<lrml:Prefix pre="cov" refID="https://example.org/covenant-lrml/covenant#"/>`
  for `cov, party, op, agr, time, fact` (canonical IRIs in `pipeline/prefixes.json`;
  base host `example.org` chosen as a swappable placeholder per owner).
- **Schema verdict:** **ACCEPTED as written — no shape forced.** Both gates green
  (XSD + RNC). Confirmed against `modules/prefix_module.rnc` and `lrml-compact.xsd`:
  `Prefix` is an empty element with optional CURIE-form `@pre` and **required**
  `@refID` (datatype pattern `[^:].*`); root content model places `hasPrefix*`
  first, before the collections — no `<Prefixes>` wrapper in compact syntax. No
  OASIS reference example exercises Prefix, so this is the project's own
  precedent.
- **Authoritative note:** the `cov` IRI here is the one the S7 ontology TTL
  namespace and the S8 IRI-closure gate must match exactly.
- **Back-propagate to:** the document shell (`templates/shell.lrml.j2`) emits this
  block for every generated agreement; closes the D-04 prefix-binding TODO.

### D-02 · `ruleml:Or` in a rule body → split into two rules  [APPLIED, semantics-preserving]
- **We wrote (C4 T-PENALTY part B):** one `accel-exercise` rule with
  `Or(DeclaredDue, AutomaticTrigger)` in the body.
- **Concern:** LRML profiles *Consumer* RuleML 1.02; disjunctive bodies in the
  deontic dialect are a known restriction risk.
- **Applied:** two rules — `accel-exercise-declared` and `accel-exercise-automatic`
  — with the same head. Logically equivalent (body disjunction ≡ rule set).
- **Status:** keep split regardless (also cleaner for the defeasible engine).

---

## Risk register — adjudicated by run 1 (2026-06-11, XSD gate)

| # | Construct under test | Verdict (XSD) | Status |
|---|---|---|---|
| RISK-1 | `<lrml:Violation keyref="#ps-levratio"/>` in a rule body | **ACCEPTED as written** — no error raised on the construct | **CLOSED** — RNC gate green (jing), 2026-06-11 run 2 |
| RISK-2 | (retired — pre-resolved as D-02) | — | — |
| RISK-3 | `<ruleml:Neg>` head + `lrml:Defeater` strength (waiver) | **ACCEPTED as written** | **CLOSED** — RNC gate green (jing), 2026-06-11 run 2 |
| RISK-4 | Root child order: LegalSources → Times → TemporalCharacteristics → Context×2 → Statements | **ACCEPTED** — this order is canonical-compatible | resolved |
| RISK-5 | `closure="universal"` / key value forms | closure **ACCEPTED**; key form was the real finding → split into **D-03** | resolved via D-03 |
| RISK-6 | Leaf edges (`appliesSource`, `inScope`, `appliesPenalty`, `toPrescriptiveStatement`, `forStatus`, `hasStatusDevelopment`, `atTime`) with `@iri`/`@keyref` | **ACCEPTED as written** — entire Penalty/Reparation/Override/Temporal wiring validated | resolved |

Calibration anchors (official OASIS examples in instances/reference/):
ex8-defeasible **VALID** end-to-end; ex3-deontic & ex6-temporal pass the XSD —
their flagged refs were my keyref gate not understanding LRML's coreferring
conventions (lrml `key="x"` ↔ ruleml `key=":x"` ↔ `xml:id="x"` ↔ `keyref="#x"`),
fixed in validate_xsd.py run 2; residual unresolved refs there are genuine
fragment-level external references and now surface as warnings, not failures.

## Run log

| Date | Schema file(s) used | Result | Errors → decisions |
|---|---|---|---|
| 2026-06-11 | schemas/compact/lrml-compact.xsd (+ruleml.xsd, datatypes/SimpleWithAttributes.xsd) | golden FAIL (13 errors, all one class) · ex8 VALID · ex3/ex6 XSD-clean | 13 errors → D-03 (9 ruleml keys) + D-04 (4 Ind iris); RISK-1/3/4/6 accepted as written |
| 2026-06-11 (run 2, after fixes) | same | golden #1 VALID · golden2 VALID · ex3/ex6/ex8 XSD-clean (ref-example keyref warnings only) | — (no new schema-forced change) |
| 2026-06-11 (run 2, RNC gate) | schemas/relaxng/lrml-compact.rnc via **jing** (offline catalog → ruleml/modules-deliberation) | **ALL 5 VALID**: ex3 · ex6 · ex8 · golden #1 · golden2 | S0 gate fix (catalog rewrite target + UTF-8 console); no instance change needed → RISK-1/RISK-3 CLOSED, no D-05 |
| 2026-06-11 (S2, both gates) | XSD + RNC, same schemas | golden #1 VALID **with Prefix block** · all 5 still VALID both gates | added `lrml:Prefix` block (cov/party/op/agr/time/fact) → **D-06** accepted as written, no shape forced; closes D-04 prefix-binding TODO |
| 2026-06-11 (S3, factory) | same | generated agreement VALID | structural discovery → **D-07** (Context vs Contexts wrapper) |
| 2026-06-11 (S4-S6) | same | generated agreements VALID | expanded templates to support singletons, modifiers, and multiple covenants. |
| 2026-06-11 (S7-S9) | OWL 2 DL + SHACL | ontology generated, IRI gate green, pyshacl green | added 16 predicates/individuals used in golden #1 as documented exclusions in the ontology build script to satisfy IRI closure gate. Quarantined golden2 per instructions. |

## Resolved in Step 2 (Factory & Composition)

### D-07 · Root-level collection wrappers in compact syntax  [APPLIED, S3 / 2026-06-11]
- **Schema verdict (run 2026-06-11):** `Element 'Contexts': This element is not
  expected.` and `Element 'LegalSource': This element is not expected. Expected
  is one of (... LegalSources ...)`
- **Rule of thumb:**
  - `LegalSources`, `Times`, `TemporalCharacteristics`, `Statements` ARE
    wrappers (collections) and must contain their respective items.
  - `Prefix` and `Context` are **naked siblings** under the root — they have
    NO `<Prefixes>` or `<Contexts>` wrapper in the compact dialect.
- **Applied in:** `templates/shell.lrml.j2` now wraps sources/times/TCs but
  emits Prefixes and Contexts directly.
- **Back-propagate to:** Document composer logic.

### D-08 · S8 IRI-Closure Gate Redesign (Separation of Authority)  [APPLIED, S8-FIX / 2026-06-13]
- **Problem:** The IRI-closure gate was vacuous. `build_ttl.py` harvested operational terms (`cov:cureOrPay`, `cov:ViolationOf`, etc.) used in the templates and injected them as generic `owl:Class` into the ontology purely to satisfy the gate. The artifact defined its own validator.
- **Applied:** 
  1. **Separation of Authority:** `build_ttl.py` now only generates classes from the core workbook. A hand-authored, explicit `ontology/supplemental-vocab.ttl` file was created for operational terms.
  2. **Strict Typing:** `tests/iri_closure.py` was rewritten to assert that a term's use matches its OWL type. `ruleml:Rel` requires `owl:ObjectProperty` (or `owl:Class` for unary predicates); `ruleml:Ind` requires `owl:Class` or `owl:NamedIndividual`.
  3. **Red-Team Test:** Added `tests/fixtures/phantom.lrml` with a fake term (`cov:__PHANTOM_PROBE__`). The gate is accepted *only* because it provably fails this fixture.
  4. **Per-Term Dispositions:** 
     - 4 terms (`LeverageRatio`, `TotalNetDebt`, `LoanToValueRatio`, `IncurDebt`) were staged in the supplemental vocab pending owner addition to the core workbook.
     - 12 terms (`cureOrPay`, `accelerate`, `DeclaredDue`, `ObligationsImmediatelyDue`, `payAll`, `Obligations`, `TestTriggered`, `CureWindowExpired`, `ConsentGiven`, `Waived`, `ViolationOf`, `DefaultExcused`) were formally defined in the supplemental vocabulary with their correct structural types (`owl:ObjectProperty` or `owl:NamedIndividual`).
- **Status:** D-05 remains void. The gate now legitimately validates instances against an authoritative source.
