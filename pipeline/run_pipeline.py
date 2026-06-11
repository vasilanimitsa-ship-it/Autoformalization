import os
import json
import argparse
import sys
import subprocess
from jsonschema import validate
from render import Renderer

def check_key_uniqueness(manifests):
    # Enforce key uniqueness based on manifest IDs
    # (Since keys derive from ID, e.g., ps-{id}, eod-{id}, rep-{id})
    seen_ids = set()
    for manifest in manifests:
        if "id" in manifest:
            mid = manifest["id"]
            if mid in seen_ids:
                print(f"Error: Duplicate covenant ID found in manifests: '{mid}'. Document-global keys must be unique.")
                sys.exit(1)
            seen_ids.add(mid)

def main():
    parser = argparse.ArgumentParser(description="covenant-lrml pipeline")
    parser.add_argument("manifest_dir", help="Directory containing manifest JSON files")
    parser.add_argument("--output", help="Output file path", default="instances/generated/agreement.lrml.xml")
    args = parser.parse_args()

    # 1. Load prefixes
    prefixes_path = "pipeline/prefixes.json"
    if not os.path.exists(prefixes_path):
        print(f"Error: {prefixes_path} not found.")
        sys.exit(1)
        
    with open(prefixes_path, "r") as f:
        prefixes_data = json.load(f)
        prefixes = prefixes_data["prefixes"]

    # 2. Load schemas
    schemas = {}
    schema_dir = "manifests/schema"
    if os.path.exists(schema_dir):
        for schema_file in os.listdir(schema_dir):
            if schema_file.endswith(".schema.json"):
                name = schema_file.split(".")[0]
                with open(os.path.join(schema_dir, schema_file), "r") as f:
                    schemas[name] = json.load(f)

    # 3. Load manifests and validate
    manifests = []
    singleton_config = None
    
    if not os.path.exists(args.manifest_dir):
        print(f"Error: Manifest directory {args.manifest_dir} not found.")
        sys.exit(1)
        
    for manifest_file in os.listdir(args.manifest_dir):
        if manifest_file.endswith(".json"):
            with open(os.path.join(args.manifest_dir, manifest_file), "r") as f:
                manifest = json.load(f)
                template_type = manifest.get("template")
                if template_type in schemas:
                    try:
                        validate(instance=manifest, schema=schemas[template_type])
                    except Exception as e:
                        print(f"Error: Validation failed for {manifest_file}: {e}")
                        sys.exit(1)
                    if template_type == "remedy-singleton":
                        if singleton_config is not None:
                            print("Error: Multiple remedy-singleton manifests found.")
                            sys.exit(1)
                        singleton_config = manifest
                    else:
                        manifests.append(manifest)
                else:
                    print(f"Warning: No schema for template {template_type} in {manifest_file}")

    if not manifests:
        print("Error: No valid covenant manifests found.")
        sys.exit(1)
        
    check_key_uniqueness(manifests)

    # 4. Render
    renderer = Renderer("templates")
    fragments_list = []
    
    # Render each covenant manifest
    for manifest in manifests:
        fragments_list.append(renderer.render_manifest(manifest))

    # Add the remedy singleton fragments
    if singleton_config:
        try:
            singleton_template = renderer.env.get_template("remedy-singleton.lrml.j2")
            # Create a mock module that has a 'config' context variable
            singleton_mod = singleton_template.make_module(vars={'config': singleton_config})
            singleton_fragments = {
                'legal_sources': getattr(singleton_mod, 'legal_sources', lambda x: '')(singleton_config),
                'times': getattr(singleton_mod, 'times', lambda x: '')(singleton_config),
                'temporal_characteristics': getattr(singleton_mod, 'temporal_characteristics', lambda x: '')(singleton_config),
                'contexts': getattr(singleton_mod, 'contexts', lambda x: '')(singleton_config),
                'statements': getattr(singleton_mod, 'statements', lambda x: '')(singleton_config),
            }
            fragments_list.append(singleton_fragments)
        except Exception as e:
            print(f"Error rendering remedy-singleton: {e}")
            sys.exit(1)
    else:
        print("Warning: No remedy-singleton manifest found. Generated document will lack the remedy spine.")

    # 5. Compose and 6. Save
    try:
        output_xml = renderer.render_shell(prefixes, fragments_list)
        os.makedirs(os.path.dirname(args.output), exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output_xml)
        print(f"Generated {args.output}")
    except Exception as e:
        print(f"Error during composition/save: {e}")
        sys.exit(1)

    # 7. Validate
    print("\nRunning validation gates...")
    
    # Gate 1: XSD
    print("--- Gate 1: XSD ---")
    xsd_result = subprocess.run([sys.executable, "tests/validate_xsd.py"], capture_output=True, text=True)
    print(xsd_result.stdout)
    if xsd_result.returncode != 0:
        print("XSD Validation FAILED")
        sys.exit(xsd_result.returncode)

    # Gate 2: RNC
    print("--- Gate 2: RNC ---")
    rnc_result = subprocess.run([sys.executable, "tests/validate_rnc.py"], capture_output=True, text=True)
    print(rnc_result.stdout)
    if rnc_result.returncode != 0:
        print("RNC Validation FAILED")
        sys.exit(rnc_result.returncode)

    # Gate 3: IRI Closure
    print("--- Gate 3: IRI Closure ---")
    iri_result = subprocess.run([sys.executable, "tests/iri_closure.py"], capture_output=True, text=True)
    print(iri_result.stdout)
    if iri_result.returncode != 0:
        print("IRI Closure Validation FAILED")
        sys.exit(iri_result.returncode)

    print("All gates green!")

if __name__ == "__main__":
    main()
