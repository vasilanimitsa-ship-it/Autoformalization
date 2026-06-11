# HANDOFF.md — full project context & execution plan (steps 1.5 → 3)

This file replaces the chat history. Together with `CLAUDE.md` (rules) and
`DECISIONS.md` (adjudicated serialization decisions) it is the complete context
a Claude Code session needs. Read all three before any subtask.

---

## 1 · Project in one paragraph

We are building a validated, machine-readable covenant ontology (87 classes,
5 clusters) for US/LSTA-style loan agreements, wrapped in OASIS LegalRuleML
v1.0, so that real agreements can be auto-formalized (LLM extraction → JSON
manifests → Jinja2 templates → composed LegalRuleML documents → schema gates)
and fed to a neuro-symbolic reasoner. Clusters 3 (Covenants) and 4 (Default &
Remedies) are designed and schema-validated; the remedy loop
(Violation → Reparation → `#accel-penaltyStatement` SuborderList → acceleration)
is the architectural spine. Clusters 1, 2, 5 are out of scope except where
named. The project owner is a business analyst — explain everything plainly.

## 2 · What exists and is trusted

| Artifact | Status |
|---|---|
| `instances/golden/levratio-loop.lrml.xml` | golden #1 — full breach→grace→EoD→acceleration→waiver chain; **XSD VALID** |
| `instances/golden/golden2-real.lrml.xml` | Cluster-5 pilot (in-balance clause from a real construction loan). XSD VALID but **not** an architecture specimen: no reparation hook, demand-condition & lender-discretion dropped, placeholder source URL, unverified `cov:` IRIs. Keep as pilot; do not imitate. |
| `instances/reference/ex3,ex6,ex8…` | official OASIS examples — calibration anchors, read-only |
| `tests/validate_xsd.py` | gate 1: XSD + well-formedness + keyref cross-check (warnings) — proven |
| `tests/validate_rnc.py` | gate 2: jing/RelaxNG — **unfinished, see S0** |
| `schemas/` | pinned OASIS sets: `compact/` (XSD, shelf layout) and `relaxng/` (RNC driver + modules) — never edit |
| `DECISIONS.md` | D-01..D-04 adjudicated; risk register resolved at XSD level; RNC pending |
| `docs/reference/*.xlsx` + research plan | the 87-class enriched ontology workbook, Cluster-3/4 LRML mapping workbooks, research plan — read-only inputs |

Key architecture facts a new session must not re-derive:
- A covenant decomposes across layers: Statement node (Prescriptive /
  Constitutive / Factual / Penalty / Reparation), deontic operator (OBL/PER/
  FOR/RIGHT only; Hohfeldian Powers route through ConstitutiveStatements),
  Roles (Bearer/AuxiliaryParty as slots), Atom (cov: predicates + extraction
  slots), Context (source/temporal/strength).
- The remedy chain: covenant PS violated → SHARED ReparationStatement
  (`appliesPenalty #accel-penaltyStatement`, `toPrescriptiveStatement #ps-…`)
  → PenaltyStatement SuborderList ⟨[OBL] cureOrPay (grace window) ; [RIGHT]
  accelerate⟩ → exercise counts-as `ObligationsImmediatelyDue` → sprung pay-all
  OBL. Grace = Context+TemporalCharacteristics deferring the EoD counts-as.
  Waiver = grant counts-as + Defeater-strength blocking rule + Override.

## 3 · S0 — finish the RNC gate (step 1.5, do first)

Current failure: jing throws `UnknownHostException: deliberation.ruleml.org` —
the OASIS `.rnc` driver includes the RuleML modules by canonical URL and that
host is dead. Local copies exist in `schemas/relaxng/ruleml/`. The owner's
current `validate_rnc.py` already generates an XML catalog
(`rewriteURI http://deliberation.ruleml.org/1.02/relaxng/ → local ruleml/`)
and passes `-C catalog.xml`. Two known gaps to close:

1. **jing's `-C` needs the XML resolver on the classpath.** Copy **ALL** jars
   from the jing-trang zip's `bin/` folder into `tools/` (jing.jar's manifest
   references its sibling jars: resolver, xercesImpl, xml-apis, saxon). If only
   jing.jar is present, the catalog is silently ignored or errors.
2. **Verify the URL prefix actually used** by the includes: open
   `schemas/relaxng/lrml-compact.rnc` and the files in `modules-init/`; the
   `rewriteURI/@uriStartString` must match exactly, and the rewrite target must
   mirror the remote layout (inspect `schemas/relaxng/ruleml/` contents).
   If catalog still fails → fallback: script-generate `schemas/_local_rnc/`
   (copy of relaxng tree with URL includes rewritten to relative local paths;
   originals untouched), point jing at the localized driver.

**DoD-S0:** all 3 official reference examples VALID under jing; golden #1
verdict recorded; if golden #1 fails, apply the documented fallbacks
(DECISIONS.md risk register: RISK-1 → `cov:ViolationOf` bridge atom;
RISK-3 → positive-head `cov:DefaultExcused` + Override) as **D-05**, re-run to
green. Mark RISK-1/RISK-3 fully closed in DECISIONS.md, fill run-log row.

## 4 · Step 2 — the factory (manifests → templates → composer → gated document)

Goal: one command turns N validated JSON manifests into one schema-valid,
multi-covenant LegalRuleML document with the remedy spine intact.

### 4.1 Layout
```
templates/   shell.lrml.j2, singleton-remedy.lrml.j2, t-fin.lrml.j2,
             t-neg.lrml.j2, t-grace.lrml.j2, … (+ macros.j2)
manifests/   schema/*.schema.json (JSON Schema 2020-12, one per template)
             examples/demo-agreement/*.json
pipeline/    prefixes.json, render.py, compose.py, run_pipeline.py
instances/generated/<agreement-id>/agreement.lrml.xml
```

### 4.2 Template cardinality classes (architectural law)
1. **Document shell** (1/agreement): root element + `lrml:Prefix` block
   (NEW — closes the D-04 TODO: declare cov, party, op, agr, time, fact from
   `pipeline/prefixes.json`) + LegalSources (from manifest provenance) + Times +
   TemporalCharacteristics + Contexts + Statements container +
   hasQualification (Override pairs).
2. **Remedy singleton** (1/agreement): `accel-penaltyStatement` +
   `accel-exercise-declared/-automatic` + `accel-pay-now`. Slots:
   defaultRate, votingThreshold, automaticTriggers. NOT per-clause.
3. **Per-clause statements** (N/agreement): T-FIN, T-NEG, T-AFF, T-INFO,
   T-PERM, T-POWER, T-EOD, T-CROSS, T-REP — each instance also emits its
   ReparationStatement pointing at the singleton, and its EoD counts-as rule
   where applicable.
4. **Modifiers** (attach by keyref): T-GRACE (Times + TC + Context inScope →
   the target EoD statement), T-WAIVER (grant + Defeater effect + Override).

The 12 validated patterns from the Cluster-3/4 workbooks are the inventory;
variants are Jinja conditionals inside a pattern, never a new ad-hoc pattern.
Authoritative syntax source: golden #1 (post-S0), not the workbooks (their
template sheets predate D-01/D-03/D-04).

### 4.3 Engineering rules
- **Key generation:** all keys derive from manifest IDs:
  `ps-{cov_id}`, `:rule-{cov_id}`, `eod-{cov_id}`, `grace-{cov_id}-ctx/-tc`,
  `rep-{cov_id}`. `@key` is xsd:ID = document-global → the composer collects
  every key and hard-fails on duplicates before validation.
- **Jinja macros** encode conventions so templates can't violate them:
  `slot(key, filler)`, `bearer(iri)`, `ruleml_key(id)` (prepends `:`),
  `samedoc(id)` (prepends `:` for Ind/@iri), `keyref(id)` (prepends `#`).
- **Manifest schema** (per template) — required blocks:
  - `id` (NCName), `template` (enum),
  - economic slots with explicit typing: `{"value": …, "kind": "literal|iri|keyref"}`
    (golden2's threshold-as-metric confusion is why kind is mandatory; T-FIN
    must support both literal thresholds and metric-vs-metric comparisons as a
    declared variant),
  - `roles` {bearer, auxiliaryParty},
  - `context` {testing basis, grace_days?, notice_required?},
  - `provenance` {source_url (real EDGAR URL), section_id, char_start,
    char_end, verbatim_sha256} — this is the document-annotation linkage; the
    shell turns it into LegalSource/@sameAs + appliesSource.
- **Pipeline flow:** `run_pipeline.py <manifest-dir>` → jsonschema-check every
  manifest → render fragments → compose into shell → key-uniqueness check →
  write to `instances/generated/...` → import & run validate_xsd (and the RNC
  gate when tools present) → non-green = non-zero exit with the gate output.

### 4.4 Subtasks
- **S1 · hygiene:** `git init` + .gitignore (`__pycache__`, `schemas/_rng_build`,
  `schemas/_local_rnc`, `instances/generated`); confirm `docs/reference/` holds
  the enriched workbook, both cluster workbooks, research plan; rename any
  double-extension files. DoD: clean `git status`, both gates still green.
- **S2 · shell + prefixes:** `pipeline/prefixes.json`; `shell.lrml.j2`; add the
  Prefix block to golden #1 and re-run both gates (adjudicates Prefix-block
  syntax — log D-06 if the schema forces a shape). DoD: golden #1 green with
  Prefix block.
- **S3 · T-FIN vertical slice:** `t-fin.lrml.j2` + macros + its manifest schema
  + one example manifest (leverage ratio, real numbers ok) → pipeline renders a
  single-covenant document → both gates green. DoD: one command, green doc.
- **S4 · remedy singleton + composer (the core):** singleton template;
  composer aggregates fragments, generates Reparations per covenant, enforces
  key uniqueness; demo manifest set = T-FIN + T-NEG. DoD (step-2 acceptance):
  one command → document with ≥2 covenants, 1 singleton penalty,
  ≥2 Reparations, VALID, zero keyref warnings.
- **S5 · modifiers + breadth:** t-grace.lrml.j2 wired to a covenant's EoD rule;
  t-neg/t-aff/t-eod variants as needed by the demo. DoD: full demo doc green
  incl. grace context.
- **S6 · golden #2-bis (the original purpose, now via the factory):** owner
  supplies one LSTA-style credit agreement HTML from the research corpus;
  fill manifests from its leverage covenant + one negative covenant + remedies
  article (real EDGAR provenance, real thresholds); pipeline renders; gates
  green. Log fidelity notes (anything the templates couldn't express → open
  items, not silent bending). DoD: generated real-agreement doc green + notes.

## 5 · Step 3 — ontology side + the bridge

Goal: the `cov:` terms templates use stop being faith and become a checked
vocabulary.

- **S7 · TTL from the enriched workbook:** `ontology/build_ttl.py` reads
  `docs/reference/Covenant-Ontology-Enriched_1.xlsx` (sheets = clusters;
  columns: #, Concept, Definition, Sits under, Applies to, How common,
  Modality, Scope, Hohfeldian, LRML Statement Type, Expected Sub-Atoms,
  FIBO/LKIF alignment) → `ontology/covenant-ontology.ttl`: OWL 2 DL T-Box,
  namespace must equal the `cov:` IRI in `pipeline/prefixes.json`;
  rdfs:subClassOf from "Sits under"; definitions as skos:definition; modality/
  scope/Hohfeldian/statement-type as annotation properties (NOT class axioms);
  alignments as skos:closeMatch (exactMatch only where the workbook says so).
  Consistency check via a reasoner (owlready2+HermiT — Java already present
  after S0 — or report if unavailable). Workbook stays read-only; TTL is
  generated. DoD: TTL loads, reasoner-consistent, class count reconciles to
  the workbook (87 ± documented exclusions).
- **S8 · IRI-closure gate:** `tests/iri_closure.py` — collect every `cov:`
  CURIE from `templates/` and `instances/generated/` (+ goldens), expand via
  prefixes.json, assert presence in the TTL; phantoms reported with file:line.
  Wire into run_pipeline. First run will flag golden2's
  `cov:InBalanceTest/BalancingPayment/UndisbursedLoanPortion/BorrowersFundsAccount`
  — adjudicate with the owner: add to Cluster-5 T-Box or quarantine golden2.
  DoD: gate green on golden #1 + generated docs; golden2 adjudicated.
- **S9 · SHACL + review views (closing the loop):**
  `ontology/covenant-shapes.ttl` — shapes validating extraction A-Box graphs
  (e.g., a FinancialCovenant node requires metric/operator/threshold/testing
  basis); run pyshacl on a small sample graph built from a demo manifest.
  Optional: script to regenerate the Excel review workbooks from repo (the
  lawyer sign-off view; never hand-edited again). DoD: pyshacl green on the
  sample; one regenerated review sheet demonstrated.

Step 4 (preview only, not in scope): LLM extraction clause→manifest. The
manifest JSON Schemas ARE the extraction target format by design — do not
change them casually once S6 lands.

## 6 · Working protocol for Claude Code sessions

1. One subtask per session. Open with: "Read CLAUDE.md, DECISIONS.md,
   docs/HANDOFF.md. Execute subtask S<n>. Plan first, then implement."
2. Explore → plan → implement → **run both gates yourself** → iterate to green
   → summarize in plain language → update DECISIONS.md if any schema forced a
   change → `git commit` (message: `S<n>: <what> [gates: xsd ✓ rnc ✓]`).
3. Never mark a subtask done with a red gate or an unrecorded decision.
4. If a needed decision isn't in DECISIONS.md/HANDOFF.md — stop and ask the
   owner; do not improvise architecture.
5. Calibration invariant: official reference examples must remain VALID after
   any change to gate scripts.

## 7 · Model guidance

- Default executor: **Sonnet 4.6** — S1, S2, S3, S5, S8 and the mechanical
  parts of S4/S7 are precisely specified here; the spec, not the model, is the
  quality lever.
- Escalate to **Opus 4.8** (low effort is fine) for: S0 adjudication if golden
  #1 fails the RNC gate (choosing/logging fallbacks), S4 composer design
  decisions, S7 ontology modeling judgment, S6 fidelity calls on real clause
  language.
- Switch mid-session with `/model`. If output starts violating CLAUDE.md
  conventions or hand-waving gate results, escalate model or restart the
  session with a smaller scope.
