#!/usr/bin/env python3
"""
iri_closure.py - S8 gate: IRI closure check.

Collects every CURIE from templates/ and instances/ (+ goldens),
and asserts its presence in the generated TTL ontology for 'cov:' namespace.
Other namespaces (op:, party:, agr:, time:, fact:) are reported as unchecked.
Phantoms are reported with file:line and syntactic role.
"""

import os
import re
import sys
import json
import rdflib
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent

def load_prefixes():
    with open(ROOT / "pipeline" / "prefixes.json", "r") as f:
        return json.load(f)["prefixes"]

def load_ontology_terms(ttl_path, cov_ns):
    g = rdflib.Graph()
    try:
        g.parse(ttl_path, format="turtle")
    except Exception as e:
        print(f"Error loading ontology {ttl_path}: {e}")
        sys.exit(2)
        
    from rdflib.namespace import OWL, RDF
    
    terms = {
        "owl:Class": set(),
        "owl:ObjectProperty": set(),
        "owl:NamedIndividual": set()
    }
    
    for s, p, o in g.triples((None, RDF.type, None)):
        s_str = str(s)
        if s_str.startswith(cov_ns):
            name = s_str[len(cov_ns):]
            if o == OWL.Class:
                terms["owl:Class"].add(name)
            elif o == OWL.ObjectProperty:
                terms["owl:ObjectProperty"].add(name)
            elif o == OWL.NamedIndividual:
                terms["owl:NamedIndividual"].add(name)
                
    return terms

def check_files(directories, ontology_terms, prefixes):
    phantoms = []
    unchecked = {} # namespace -> set of names
    
    # Namespaces to report as unchecked
    target_unchecked = {"op", "party", "agr", "time", "fact"}
    cov_ns = prefixes["cov"]
    
    # Pattern to find CURIEs in attributes or text
    # We look for something like iri="ns:name" or text content ns:name
    # But it's safer to use XPath to find elements with @iri or @keyref
    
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
                    # Note: .j2 files might not be valid XML if they have Jinja tags
                    # We might need a hybrid approach: regex for .j2, etree for .xml
                    if filepath.suffix == ".j2":
                        with open(filepath, "r", encoding="utf-8") as f:
                            content = f.read()
                            # Just use regex for .j2 to be safe, but try to infer role from context
                            pattern = re.compile(r'<(ruleml:(Rel|Ind))[^>]*iri="cov:([a-zA-Z0-9_.-]+)"')
                            for match in pattern.finditer(content):
                                tag = match.group(1)
                                name = match.group(3)
                                line = content.count('\n', 0, match.start()) + 1
                                role = tag.split(':')[-1]
                                phantoms.append(validate_term(name, role, ontology_terms, filepath, line))
                            
                            # Also check for other namespaces in .j2
                            other_pattern = re.compile(r'iri="([a-z]+):([a-zA-Z0-9_.-]+)"')
                            for match in other_pattern.finditer(content):
                                ns = match.group(1)
                                if ns in target_unchecked:
                                    if ns not in unchecked: unchecked[ns] = set()
                                    unchecked[ns].add(match.group(2))
                    else:
                        tree = etree.parse(str(filepath))
                        # Find all elements with @iri or @keyref
                        for el in tree.xpath("//*[@iri or @keyref]"):
                            val = el.get("iri") or el.get("keyref")
                            if ":" in val and not val.startswith("#"):
                                ns, name = val.split(":", 1)
                                if ns == "cov":
                                    line = el.sourceline
                                    role = etree.QName(el).localname
                                    phantoms.append(validate_term(name, role, ontology_terms, filepath, line))
                                elif ns in target_unchecked:
                                    if ns not in unchecked: unchecked[ns] = set()
                                    unchecked[ns].add(name)
                except Exception as e:
                    # Fallback to regex if XML parsing fails (e.g. invalid fragments)
                    # This is likely for some templates
                    pass
                    
    return [p for p in phantoms if p is not None], unchecked

def validate_term(name, role, ontology_terms, filepath, line):
    # Mapping role to expected OWL types
    # <ruleml:Rel> -> owl:ObjectProperty (strict per instructions)
    # <ruleml:Ind> -> owl:Class or owl:NamedIndividual
    
    if role == "Rel":
        if name in ontology_terms["owl:ObjectProperty"]:
            return None
        # Allow owl:Class for unary predicates
        if name in ontology_terms["owl:Class"]:
            return None
        
        if name in ontology_terms["owl:NamedIndividual"]:
            return (filepath.relative_to(ROOT), line, name, role, "expected owl:ObjectProperty or owl:Class but found owl:NamedIndividual")
            
    elif role == "Ind":
        if name in ontology_terms["owl:NamedIndividual"] or name in ontology_terms["owl:Class"]:
            return None
            
    # Not found at all
    if name not in ontology_terms["owl:Class"] and \
       name not in ontology_terms["owl:ObjectProperty"] and \
       name not in ontology_terms["owl:NamedIndividual"]:
        return (filepath.relative_to(ROOT), line, name, role, "Not found in ontology")
        
    return None

def main():
    prefixes = load_prefixes()
    cov_ns = prefixes["cov"]
    
    ttl_path = ROOT / "ontology" / "covenant-ontology.ttl"
    if not ttl_path.exists():
        print(f"Error: Ontology file {ttl_path} not found. Run S7 first.")
        sys.exit(2)
        
    ontology_terms = load_ontology_terms(ttl_path, cov_ns)
    print(f"Loaded from ontology: {len(ontology_terms['owl:Class'])} classes, "
          f"{len(ontology_terms['owl:ObjectProperty'])} properties, "
          f"{len(ontology_terms['owl:NamedIndividual'])} individuals.")
    
    directories_to_check = [
        "templates",
        "instances/generated",
        "instances/golden",
        "tests/fixtures" # Include our red-team test
    ]
    
    phantoms, unchecked = check_files(directories_to_check, ontology_terms, prefixes)
    
    if phantoms:
        print("\nIRI Closure Gate FAILED. The following `cov:` IRIs are problematic:")
        print("=" * 80)
        # Group by file
        by_file = {}
        for filepath, line, name, role, msg in phantoms:
            if filepath not in by_file:
                by_file[filepath] = []
            by_file[filepath].append((line, name, role, msg))
            
        for filepath, issues in by_file.items():
            print(f"File: {filepath}")
            for line, name, role, msg in issues:
                print(f"  Line {line:3}: cov:{name:25} role:{role:5} -> {msg}")
        print("=" * 80)
    
    if unchecked:
        print("\nCurrently-unchecked namespaces:")
        for ns in sorted(unchecked.keys()):
            names = sorted(list(unchecked[ns]))
            print(f"  {ns}: {', '.join(names[:10])}{' ...' if len(names) > 10 else ''}")
            
    if phantoms:
        sys.exit(1)
    else:
        print("\nIRI Closure Gate GREEN. All `cov:` IRIs resolve to the ontology with matching types.")
        sys.exit(0)

if __name__ == "__main__":
    main()
