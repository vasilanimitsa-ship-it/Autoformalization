#!/usr/bin/env python3
"""
validate_xsd.py - covenant-lrml step-1 validation harness.

What it does, in order, for every .xml / .lrml file under instances/ :
  GATE 1  Well-formedness   - is it parseable XML at all?
  GATE 2  XSD validation    - does it conform to schemas/lrml-compact.xsd?
  GATE 3  key/keyref check  - does every keyref="#x" point to an existing key="x"?
                              (the XSD cannot check this in the compact dialect,
                               so we do it ourselves)

How to run (from the covenant-lrml folder, in the VS Code terminal):
    python tests/validate_xsd.py

Exit code 0 = everything green. Non-zero = something to fix; read the output.
"""
import sys
import re
from pathlib import Path

# ---------------------------------------------------------------- setup
ROOT = Path(__file__).resolve().parent.parent
# the schema set keeps RELATIVE includes (e.g. ../datatypes/...), so the files
# must keep the official shelf layout. We auto-discover it in these spots:
SCHEMA_CANDIDATES = [
    ROOT / "schemas" / "compact" / "lrml-compact.xsd",                 # recommended
    ROOT / "schemas" / "xsd-schema" / "compact" / "lrml-compact.xsd",  # full-zip copy
    ROOT / "schemas" / "lrml-compact.xsd",                             # flat (works only if includes resolve)
]
INSTANCE_DIRS = [ROOT / "instances"]

try:
    from lxml import etree
except ImportError:
    print("ERROR: the 'lxml' library is not installed.")
    print("Fix:   open the VS Code terminal and run:   pip install lxml")
    sys.exit(2)

# ---------------------------------------------------------------- load schema
def load_schema():
    """Try each candidate location; return (schema, path) for the first that
    loads. If a candidate exists but its includes fail, say which file to
    move where."""
    existing = [p for p in SCHEMA_CANDIDATES if p.exists()]
    if not existing:
        print("ERROR: lrml-compact.xsd not found. Expected in one of:")
        for p in SCHEMA_CANDIDATES:
            print(f"       - {p.relative_to(ROOT)}")
        print("Recommended layout inside schemas/ :")
        print("       compact/lrml-compact.xsd , compact/ruleml.xsd ,")
        print("       datatypes/SimpleWithAttributes.xsd")
        sys.exit(2)

    attempts = []
    for cand in existing:
        try:
            schema = etree.XMLSchema(etree.parse(str(cand)))
            return schema, cand
        except (etree.XMLSchemaParseError, etree.XMLSyntaxError) as e:
            attempts.append((cand, str(e)))

    print("ERROR: found schema file(s) but none would load:\n")
    for cand, msg in attempts:
        print(f"  tried {cand.relative_to(ROOT)}")
        print(f"        {msg}")
        m = re.search(r"Failed to load the document '([^']+)'", msg)
        if m:
            missing = re.sub(r"^file:/+", "", m.group(1))
            print(f"        -> it wants a companion file at exactly:")
            print(f"           {missing}")
            print(f"        -> move/copy that file so this path exists, keeping")
            print(f"           the official folder names (compact/, datatypes/).")
        print()
    print("Shelf rule: the .xsd files reference each other by RELATIVE paths,")
    print("so they must keep the layout they were published in:")
    print("    schemas/compact/lrml-compact.xsd")
    print("    schemas/compact/ruleml.xsd")
    print("    schemas/datatypes/SimpleWithAttributes.xsd")
    sys.exit(2)

# ---------------------------------------------------------------- gates
def gate_wellformed(path):
    try:
        return etree.parse(str(path)), []
    except etree.XMLSyntaxError as e:
        return None, [f"not well-formed XML: {e}"]

def gate_xsd(schema, tree):
    if schema.validate(tree):
        return []
    errs = []
    for e in schema.error_log:
        errs.append(f"line {e.line}: {e.message}")
    return errs

XML_ID = "{http://www.w3.org/XML/1998/namespace}id"

def gate_keyrefs(tree):
    """Cross-check same-document references against defined identifiers.

    LegalRuleML uses several coreferring conventions (spec 5.11-5.12):
      lrml @key="x"            (xsd:ID, bare)
      ruleml @key=":x"         (CURIE, empty prefix)
      @xml:id="x"
    are all addressed by   keyref/over/under = "#x"  or  ":x".
    Unresolved references are reported as WARNINGS (cross-document references
    are legitimate in LRML), never as failures.
    """
    keys, refs, warns = set(), [], []
    for el in tree.iter():
        if not isinstance(el.tag, str):
            continue  # skip comments
        k = el.get("key")
        if k:
            keys.add(k.lstrip(":"))
        xid = el.get(XML_ID)
        if xid:
            keys.add(xid)
        for attr in ("keyref", "over", "under"):
            v = el.get(attr)
            if v and v[0] in "#:":
                refs.append((el.sourceline, attr, v[1:]))
    for line, attr, target in refs:
        if target not in keys:
            warns.append(f"line {line}: {attr}='{target}' not defined in this "
                         f"document (external/cross-doc reference? note it in "
                         f"DECISIONS.md; mistyped? fix it)")
    return warns

# ---------------------------------------------------------------- run
def main():
    schema, schema_path = load_schema()
    files = sorted(p for d in INSTANCE_DIRS if d.exists()
                   for p in d.rglob("*") if p.suffix in (".xml", ".lrml"))
    if not files:
        print("No instance files found under instances/ - nothing to validate.")
        sys.exit(2)

    print(f"Schema : {schema_path.relative_to(ROOT)}  (loaded OK)")
    print(f"Files  : {len(files)}\n" + "=" * 70)
    failures = 0
    for f in files:
        rel = f.relative_to(ROOT)
        tree, errs = gate_wellformed(f)
        warns = []
        if not errs:
            errs += [f"[XSD] {m}" for m in gate_xsd(schema, tree)]
            warns = [f"[keyref-warn] {m}" for m in gate_keyrefs(tree)]
        if errs:
            failures += 1
            print(f"FAIL   {rel}")
            for m in errs[:50]:
                print(f"       - {m}")
            if len(errs) > 50:
                print(f"       ... and {len(errs)-50} more")
        else:
            tag = f"VALID  {rel}"
            if warns:
                tag += f"   ({len(warns)} keyref warning(s) - see below)"
            print(tag)
            for m in warns[:10]:
                print(f"       ~ {m}")
    print("=" * 70)
    if failures:
        print(f"{failures} file(s) need fixes. Copy the lines above into the")
        print("chat with Claude - each error maps to one entry in DECISIONS.md.")
        sys.exit(1)
    print("All green. Record the run date in DECISIONS.md and move to step 2.")
    sys.exit(0)

if __name__ == "__main__":
    main()
