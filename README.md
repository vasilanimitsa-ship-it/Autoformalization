# covenant-lrml — Step 1: validation harness + golden file

You are holding the starter kit. Goal of step 1: get **one complete LegalRuleML
document** (the Leverage-Ratio default-and-remedy loop) to validate **green**
against the official OASIS schema, logging every change the schema forces in
`DECISIONS.md`.

No programming knowledge needed. Follow the numbered steps.

---

## 0 · What is in this folder

```
covenant-lrml/
├── schemas/                  ← YOU put the OASIS schema files here (step 2 below)
├── instances/
│   ├── golden/
│   │   └── levratio-loop.lrml.xml   ← golden file #1 (already written)
│   └── reference/            ← OPTIONAL: official OASIS examples go here (step 3)
├── tests/
│   └── validate_xsd.py       ← the checking script (already written)
├── DECISIONS.md              ← the decision log (pre-seeded; fills up as we go)
└── README.md                 ← this file
```

## 1 · One-time setup (~15 min)

1. **Open the folder in VS Code:** File → Open Folder → select `covenant-lrml`.
2. **Install Python** (if not installed): https://www.python.org/downloads/ —
   during install, tick "Add Python to PATH".
3. **Open the terminal inside VS Code:** menu View → Terminal. A text window
   appears at the bottom. Type commands there and press Enter.
4. **Install the XML library:** in that terminal type
   ```
   pip install lxml
   ```
5. *(Recommended)* Install the VS Code extension **"XML" by Red Hat**
   (left sidebar → Extensions icon → search "XML" → Install). It underlines
   schema problems live in the editor, like spell-check.

## 2 · Put the schema files in place

You already downloaded `lrml-compact.xsd` and `lrml-compact.rnc`.

1. Copy **both** into the `schemas/` folder.
2. **Important:** `lrml-compact.xsd` may *import* companion files (e.g.
   `ruleml.xsd`, `xml.xsd`, a `datatypes/SimpleWithAttributes.xsd`). If the
   validator later says the **schema itself failed to load**, download the full
   official package and copy the WHOLE contents of its `xsd-schema/compact/`
   folder (plus `xsd-schema/datatypes/` if present) into `schemas/`, keeping
   subfolder names:

   > Full package (zip): https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/os/legalruleml-core-spec-v1.0-os.zip

   (`.rnc` is the second, stricter rulebook — it needs a Java tool called
   `jing` and is deferred to a later gate. It just sits in `schemas/` for now.)

## 3 · (Recommended) Calibrate the harness with an official example

The zip above also contains `examples/compactified/` — files **published by the
standard's authors**, guaranteed valid. Copy two or three of them (start with
`ex3-deontic-compact.lrml` — it is the penalty/reparation case our remedy layer
is modeled on) into `instances/reference/`.

Why: if the official examples come out VALID, the harness itself is proven, and
any failure on our golden file is genuinely about *our* file — not the setup.

## 4 · Run the validation

In the VS Code terminal (make sure you are in the `covenant-lrml` folder):

```
python tests/validate_xsd.py
```

You will see one line per file: `VALID` or `FAIL` with numbered reasons.

## 5 · Read the result — what is expected

- **Official examples (`instances/reference/`): expected VALID.** If not, the
  schema files in `schemas/` are incomplete — see step 2.2.
- **Our golden file: expected to FAIL on its first run — that is its job.**
  It deliberately contains constructs the spec text leaves ambiguous (marked
  `RISK-…` inside the file and listed in `DECISIONS.md`). Each error message is
  the schema answering one open question.

## 6 · Then

**Copy the full output from the terminal and paste it into the chat with
Claude.** Each error becomes a fix + one entry in `DECISIONS.md`; after 1–3
rounds the golden file goes green, and the corrected syntax is back-propagated
into all 12 templates in the two Excel workbooks.

---

### Definition of done for step 1
- [ ] `validate_xsd.py` prints VALID for the official reference examples
- [ ] `validate_xsd.py` prints VALID for `levratio-loop.lrml.xml`
- [ ] every forced change is logged in `DECISIONS.md` (run log filled)
- [ ] golden file #2 (same templates filled from a REAL agreement clause out of
      the research corpus, with `appliesSource` pointing at the actual SEC
      section) added and VALID
- [ ] corrected syntax back-propagated to both workbooks' template sheets
