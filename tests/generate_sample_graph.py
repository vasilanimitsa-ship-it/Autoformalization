import json
import rdflib
from rdflib import Graph, URIRef, Literal, Namespace, RDF

def main():
    with open("manifests/examples/demo-agreement/levratio.json", "r") as f:
        data = json.load(f)
        
    g = Graph()
    COV = Namespace("https://example.org/covenant-lrml/covenant#")
    OP = Namespace("https://example.org/covenant-lrml/op#")
    TIME = Namespace("https://example.org/covenant-lrml/time#")
    XSD = Namespace("http://www.w3.org/2001/XMLSchema#")
    
    g.bind("cov", COV)
    g.bind("op", OP)
    g.bind("time", TIME)
    
    # Create the instance
    cov_instance = COV[data["id"]]
    
    # In the real extraction, we might infer the exact subclass. 
    # For now, we type it as a general FinancialCovenant so the SHACL shape triggers.
    g.add((cov_instance, RDF.type, COV.FinancialCovenant))
    
    # Map metric
    metric_iri = data["metric"]["value"].replace("cov:", "")
    g.add((cov_instance, COV.hasMetric, COV[metric_iri]))
    
    # Map operator
    op_iri = data["operator"]["value"].replace("op:", "")
    g.add((cov_instance, COV.hasOperator, OP[op_iri]))
    
    # Map threshold
    thresh_val = data["threshold"]["value"]
    g.add((cov_instance, COV.hasThreshold, Literal(thresh_val, datatype=XSD.decimal)))
    
    # Map testing basis
    tb_iri = data["context"]["testing_basis"].replace("time:", "")
    g.add((cov_instance, COV.hasTestingBasis, TIME[tb_iri]))
    
    g.serialize("instances/generated/sample_graph.ttl", format="turtle")
    print("Generated sample A-Box graph: instances/generated/sample_graph.ttl")

if __name__ == "__main__":
    main()
