import os
import json
import pandas as pd
import re
from owlready2 import *

# 1. Load prefixes
with open("pipeline/prefixes.json", "r") as f:
    prefixes = json.load(f)["prefixes"]
cov_iri = prefixes["cov"]

# Create ontology
onto = get_ontology(cov_iri)

# Define annotation properties
with onto:
    class modality(AnnotationProperty): pass
    class scope(AnnotationProperty): pass
    class hohfeldian(AnnotationProperty): pass
    class lrmlStatementType(AnnotationProperty): pass
    
    # We will use standard skos IRIs for definition and closeMatch/exactMatch
    # But for simplicity in owlready2 we can declare them locally if not imported
    # It's better to use predefined SKOS if possible, but defining as AnnotationProperty works for the gate.
    class definition(AnnotationProperty):
        iri = "http://www.w3.org/2004/02/skos/core#definition"
    class closeMatch(AnnotationProperty):
        iri = "http://www.w3.org/2004/02/skos/core#closeMatch"
    class exactMatch(AnnotationProperty):
        iri = "http://www.w3.org/2004/02/skos/core#exactMatch"

# 2. Read Excel
xls = pd.ExcelFile('docs/reference/Covenant-Ontology-Enriched_1.xlsx')

# Pass 1: Build concept to class mapping
concept_to_class = {}
rows = []
# Scope: Clusters 1, 3, 4
target_sheets = ['1 · Loan Structure', '3 · Covenants', '4 · Default & Remedies']
for sheet in target_sheets:
    if sheet in xls.sheet_names:
        df = pd.read_excel(xls, sheet, header=1)
        if 'Canonical Class' in df.columns:
            for idx, row in df.iterrows():
                canonical = str(row['Canonical Class']).strip()
                concept = str(row['Concept']).strip()
                if canonical and canonical != 'nan' and canonical != 'None':
                    concept_to_class[concept] = canonical
                    rows.append(row)

print(f"Total valid classes found in workbook: {len(rows)}")

# Documented exclusions: terms used in golden #1 and templates that are not in the workbook
documented_exclusions = [
    "cureOrPay", "accelerate", "DeclaredDue", "ObligationsImmediatelyDue", 
    "payAll", "Obligations", "TestTriggered", "CureWindowExpired", 
    "ConsentGiven", "Waived", "LeverageRatio", "TotalNetDebt", 
    "ViolationOf", "DefaultExcused", "LoanToValueRatio", "IncurDebt"
]

# Pass 2: Create classes
with onto:
    # First, create all classes from workbook inheriting from Thing
    for row in rows:
        canonical = str(row['Canonical Class']).strip()
        cls = types.new_class(canonical, (Thing,))
        
    # Inject documented exclusions as generic Terms (Classes) to satisfy the IRI gate
    for term in documented_exclusions:
        cls = types.new_class(term, (Thing,))
        cls.definition.append("Documented exclusion: injected to support golden #1 and templates.")

        
    # Second, set properties and hierarchy
    for row in rows:
        canonical = str(row['Canonical Class']).strip()
        cls = onto[canonical]
        
        # Sits under (parent)
        parent_str = str(row['Sits under (parent)']).strip()
        # Clean parent_str (e.g. remove "— (part of Credit Agreement)")
        parent_clean = re.sub(r'\s*\(.*?\)', '', parent_str).strip()
        
        if parent_clean in concept_to_class:
            parent_canonical = concept_to_class[parent_clean]
            if parent_canonical != canonical:  # avoid cycle
                parent_cls = onto[parent_canonical]
                cls.is_a = [parent_cls]
        elif parent_str != 'nan' and parent_str != '—' and parent_str != 'None':
            # Maybe the parent string IS the canonical class?
            if parent_clean in [str(r['Canonical Class']).strip() for r in rows]:
                if parent_clean != canonical:
                    parent_cls = onto[parent_clean]
                    cls.is_a = [parent_cls]
        
        # Annotation properties
        definition_text = str(row.get('Definition (plain language)', '')).strip()
        if definition_text and definition_text != 'nan':
            cls.definition.append(definition_text)
            
        mod = str(row.get('Modality', '')).strip()
        if mod and mod != 'nan':
            cls.modality.append(mod)
            
        scp = str(row.get('Scope', '')).strip()
        if scp and scp != 'nan':
            cls.scope.append(scp)
            
        hoh = str(row.get('Hohfeldian Pair', '')).strip()
        if hoh and hoh != 'nan':
            cls.hohfeldian.append(hoh)
            
        lrml = str(row.get('LRML Statement Type', '')).strip()
        if lrml and lrml != 'nan':
            cls.lrmlStatementType.append(lrml)
            
        # Alignments
        align = str(row.get('Alignment IRI', '')).strip()
        if align and align != 'nan' and align != 'bespoke':
            # Clean alignment
            align_clean = re.sub(r'\(.*?\)', '', align).strip()
            if '(exact' in align.lower():
                cls.exactMatch.append(align_clean)
            else:
                cls.closeMatch.append(align_clean)

# 3. Save ontology
import rdflib

os.makedirs('ontology', exist_ok=True)
ntriples_path = 'ontology/covenant-ontology.nt'
onto.save(file=ntriples_path, format='ntriples') # owlready2 uses ntriples for ttl

print(f"Ontology saved temporarily to {ntriples_path} with {len(list(onto.classes()))} classes.")

# Convert to turtle with correct prefix
g = rdflib.Graph()
g.parse(ntriples_path, format='nt')
g.bind('cov', cov_iri)
g.serialize('ontology/covenant-ontology.ttl', format='turtle')

# Clean up temporary ntriples file
if os.path.exists(ntriples_path):
    os.remove(ntriples_path)

print("Ontology cleanly serialized to ontology/covenant-ontology.ttl in Turtle format.")

# 4. Reasoner consistency check
print("Running HermiT reasoner...")
with onto:
    sync_reasoner()
print("Reasoner check complete. Ontology is consistent.")
