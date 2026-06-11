#!/usr/bin/env python3
"""
validate_rnc.py - covenant-lrml step 1.5: the RelaxNG (second, stricter) gate.

Validates every .xml / .lrml under instances/ against the OASIS RelaxNG
compact schema (lrml-compact.rnc). Two engines, tried in this order:

  ENGINE A  jing  (the reference RelaxNG validator; needs Java + jing.jar)
            - install Java:  https://adoptium.net  (Temurin, MSI, click through)
            - put jing.jar into the tools/ folder (from the jing-trang release zip)
  ENGINE B  rnc2rng + lxml  (pure Python, no Java)
            - install once:  pip install rnc2rng

The verdict line names the engine used - record it in DECISIONS.md (engine
matters: jing is the gold standard; B is a good first pass).

Run from the covenant-lrml folder:   python tests/validate_rnc.py
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTANCE_DIRS = [ROOT / "instances"]
JING_CANDIDATES = [ROOT / "tools" / "jing.jar"]

def find_rnc_driver():
    """The driver is the small lrml-compact.rnc that includes the modules."""
    hits = sorted(ROOT.glob("schemas/**/lrml-compact.rnc"))
    if not hits:
        print("ERROR: lrml-compact.rnc not found under schemas/.")
        print("Copy the WHOLE RelaxNG schema folder from the OASIS zip into")
        print("schemas/, keeping its internal layout (the 1 KB driver file")
        print("includes module files by relative path - shelf rule applies).")
        sys.exit(2)
    # prefer the copy that has sibling module files (a folder with >1 .rnc)
    hits.sort(key=lambda p: -len(list(p.parent.glob("*.rnc"))))
    driver = hits[0]
    siblings = len(list(driver.parent.glob("*.rnc")))
    if siblings <= 1:
        print(f"WARNING: {driver.relative_to(ROOT)} sits alone ({siblings} .rnc")
        print("file in its folder). A 1 KB driver needs its module files next")
        print("to it. If validation fails to load includes, copy the full")
        print("RelaxNG folder from the OASIS zip, preserving layout.")
    return driver

def instance_files():
    return sorted(p for d in INSTANCE_DIRS if d.exists()
                  for p in d.rglob("*") if p.suffix in (".xml", ".lrml"))

def setup_catalog(driver_path):
    """Generates the XML catalog using an ABSOLUTE path so Windows Java doesn't get lost."""
    catalog_path = driver_path.parent / "catalog.xml"
    print("-> Generating absolute offline catalog for Windows...")

    # The driver's RuleML modules are included by a dead canonical URL
    # (http://deliberation.ruleml.org/1.02/relaxng/modules/<x>_expansion_module.rnc).
    # The remote layout put those expansion modules under .../relaxng/modules/,
    # but the OASIS offline copy shelves them under ruleml/modules-deliberation/.
    # So the URL prefix must rewrite to that folder, NOT a literal ".../modules/".
    # Two rules: the specific /modules/ rule (longest-match wins in XML catalogs)
    # plus a general /relaxng/ fallback for any other same-host reference.
    # Absolute file URIs (file:///C:/Users/.../) keep Windows Java from getting lost.
    modules_uri = (driver_path.parent / "ruleml" / "modules-deliberation").as_uri() + "/"
    ruleml_uri = (driver_path.parent / "ruleml").as_uri() + "/"

    catalog_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<catalog xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">
  <rewriteURI uriStartString="http://deliberation.ruleml.org/1.02/relaxng/modules/" rewritePrefix="{modules_uri}"/>
  <rewriteURI uriStartString="http://deliberation.ruleml.org/1.02/relaxng/" rewritePrefix="{ruleml_uri}"/>
</catalog>"""

    # Overwrite every time to ensure the path is correct
    catalog_path.write_text(catalog_content, encoding="utf-8")
    return catalog_path

# ------------------------------------------------------------- ENGINE A: jing
def try_jing(driver, files):
    java = shutil.which("java")
    jar = next((j for j in JING_CANDIDATES if j.exists()), None)
    if not java or not jar:
        return None  # engine unavailable
        
    catalog = setup_catalog(driver)
    
    print(f"Engine : jing (reference)  |  Schema: {driver.relative_to(ROOT)}")
    print("=" * 70)
    failures = 0
    for f in files:
        rel = f.relative_to(ROOT)
        # -c specifies compact syntax, -C specifies the catalog file
        cmd = [java, "-jar", str(jar), "-c", "-C", str(catalog), str(driver), str(f)]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode == 0:
            print(f"VALID  {rel}")
        else:
            failures += 1
            print(f"FAIL   {rel}")
            msgs = (r.stdout + r.stderr).strip().splitlines()
            for m in msgs[:50]:
                # Clean up file paths for readability
                clean_m = m.replace(str(f), "line").replace(str(ROOT), "")
                print(f"       - {clean_m}")
    return failures

# ----------------------------------------------- ENGINE B: rnc2rng + lxml
def try_rnc2rng(driver, files):
    try:
        import rnc2rng
        from lxml import etree
    except ImportError as e:
        print(f"Engine B unavailable ({e.name} not installed).")
        print("Either:  pip install rnc2rng        (no Java needed)")
        print("Or:      install Java from adoptium.net and put jing.jar in tools/")
        sys.exit(2)
    from lxml import etree

    # convert every module in the driver's folder .rnc -> .rng, fix include hrefs
    folder = driver.parent
    work = ROOT / "schemas" / "_rng_build"
    work.mkdir(parents=True, exist_ok=True)
    for rnc in folder.glob("**/*.rnc"):
        try:
            rng_xml = rnc2rng.dumps(rnc2rng.load(str(rnc)))
        except Exception as e:
            print(f"Engine B cannot convert this schema set.")
            print(f"  failed on : {rnc.relative_to(ROOT)}")
            print(f"  reason    : {type(e).__name__}: {e}")
            print()
            print("This is a known limitation of the pure-Python converter with")
            print("the LRML/RuleML modules. Use Engine A (the reference engine):")
            print("  1. install Java:  https://adoptium.net  (Temurin LTS, MSI)")
            print("  2. download jing: https://github.com/relaxng/jing-trang/releases")
            print("     -> jing-20181222.zip -> unzip -> copy bin/jing.jar")
            print("  3. put jing.jar into the tools/ folder of this project")
            print("  4. re-run:  python tests/validate_rnc.py")
            sys.exit(2)
        rng_xml = re.sub(r'href="([^"]+)\.rnc"', r'href="\1.rng"', rng_xml)
        out = work / rnc.relative_to(folder).with_suffix(".rng")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(rng_xml, encoding="utf-8")
    driver_rng = work / driver.relative_to(folder).with_suffix(".rng")
    try:
        relaxng = etree.RelaxNG(etree.parse(str(driver_rng)))
    except Exception as e:
        print(f"ERROR: converted schema failed to load: {e}")
        print("The pure-Python converter could not handle this schema set.")
        print("Fall back to Engine A: install Java (adoptium.net) and put")
        print("jing.jar into tools/, then re-run.")
        sys.exit(2)

    print(f"Engine : rnc2rng+lxml (good first pass; confirm with jing later)")
    print(f"Schema : {driver.relative_to(ROOT)} (converted)")
    print("=" * 70)
    failures = 0
    for f in files:
        rel = f.relative_to(ROOT)
        tree = etree.parse(str(f))
        if relaxng.validate(tree):
            print(f"VALID  {rel}")
        else:
            failures += 1
            print(f"FAIL   {rel}")
            for err in relaxng.error_log[:50]:
                print(f"       - line {err.line}: {err.message}")
    return failures

def main():
    # jing's diagnostics carry localized, non-ASCII OS text (e.g. a translated
    # "file not found"). On a non-UTF-8 Windows console (cp1251 here) printing
    # that raised UnicodeEncodeError and killed the whole gate. Force UTF-8 with
    # replacement so the gate always reports its verdict instead of crashing.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    driver = find_rnc_driver()
    files = instance_files()
    if not files:
        print("No instance files under instances/ - nothing to validate.")
        sys.exit(2)
    failures = try_jing(driver, files)
    if failures is None:
        print("Engine A (jing) not available: needs java on PATH AND tools/jing.jar.")
        print("Trying Engine B (rnc2rng + lxml)...\n")
        failures = try_rnc2rng(driver, files)
    print("=" * 70)
    if failures:
        print(f"{failures} file(s) flagged by the RelaxNG gate. Paste the output")
        print("into the chat - each finding becomes a DECISIONS.md entry")
        print("(this gate is the final word on RISK-1 and RISK-3).")
        sys.exit(1)
    print("RelaxNG gate green. Record engine + date in DECISIONS.md;")
    print("RISK-1 / RISK-3 can be marked fully closed. Proceed to step 2.")
    sys.exit(0)

if __name__ == "__main__":
    main()