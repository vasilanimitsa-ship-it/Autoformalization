#!/usr/bin/env python3
"""
iri_closure.py - S8 gate: IRI closure check.

Collects every `cov:` CURIE from templates/ and instances/ (+ goldens),
and asserts its presence in the generated TTL ontology.
Phantoms are reported with file:line.
"""

import os
import re
import sys
import json
import rdflib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load_prefixes():
    with open(ROOT / "pipeline" / "prefixes.json", "r") as f:
        return json.load(f)["prefixes"]

def load_ontology_classes(ttl_path, cov_ns):
    g = rdflib.Graph()
    try:
        g.parse(ttl_path, format="turtle")
    except Exception as e:
        print(f"Error loading ontology {ttl_path}: {e}")
        sys.exit(2)
        
    classes = set()
    # We look for all subjects of type owl:Class
    from rdflib.namespace import OWL, RDF
    for s in g.subjects(RDF.type, OWL.Class):
        s_str = str(s)
        if s_str.startswith(cov_ns):
            classes.add(s_str[len(cov_ns):])
    return classes

def check_files(directories, valid_classes):
    phantoms = []
    pattern = re.compile(r'cov:([a-zA-Z0-9_.-]+)')
    
    for d in directories:
        dir_path = ROOT / d
        if not dir_path.exists():
            continue
            
        for filepath in dir_path.rglob("*"):
            # Quarantine golden2 per instructions
            if "golden2-real.lrml.xml" in filepath.name:
                continue
                
            if filepath.is_file() and filepath.suffix in (".j2", ".xml", ".lrml"):
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        for i, line in enumerate(f):
                            for match in pattern.finditer(line):
                                class_name = match.group(1)
                                if class_name not in valid_classes:
                                    phantoms.append((filepath.relative_to(ROOT), i + 1, class_name))
                except Exception as e:
                    print(f"Warning: could not read {filepath}: {e}")
                    
    return phantoms

def main():
    prefixes = load_prefixes()
    cov_ns = prefixes["cov"]
    
    ttl_path = ROOT / "ontology" / "covenant-ontology.ttl"
    if not ttl_path.exists():
        print(f"Error: Ontology file {ttl_path} not found. Run S7 first.")
        sys.exit(2)
        
    valid_classes = load_ontology_classes(ttl_path, cov_ns)
    print(f"Loaded {len(valid_classes)} classes from the ontology.")
    
    directories_to_check = [
        "templates",
        "instances/generated",
        "instances/golden"
    ]
    
    phantoms = check_files(directories_to_check, valid_classes)
    
    if phantoms:
        print("\nIRI Closure Gate FAILED. The following `cov:` IRIs are used but not defined in the ontology:")
        print("=" * 70)
        # Group by file
        by_file = {}
        for filepath, line, name in phantoms:
            if filepath not in by_file:
                by_file[filepath] = []
            by_file[filepath].append((line, name))
            
        for filepath, issues in by_file.items():
            print(f"File: {filepath}")
            for line, name in issues:
                print(f"  Line {line}: cov:{name}")
        print("=" * 70)
        print("Adjudicate these: add them to the ontology workbook or fix the templates/instances.")
        sys.exit(1)
    else:
        print("IRI Closure Gate GREEN. All `cov:` IRIs resolve to the ontology.")
        sys.exit(0)

if __name__ == "__main__":
    main()
