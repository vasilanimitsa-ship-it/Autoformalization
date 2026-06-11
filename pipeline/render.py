import os
import json
from jinja2 import Environment, FileSystemLoader, select_autoescape

class Renderer:
    def __init__(self, template_dir):
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['xml']),
            trim_blocks=True,
            lstrip_blocks=True
        )

    def render_manifest(self, manifest):
        template_name = f"{manifest['template']}.lrml.j2"
        template = self.env.get_template(template_name)
        
        # We need to call specific macros from the template
        # Jinja2's module attribute of a template contains its macros
        mod = template.make_module(vars={'manifest': manifest})
        
        fragments = {
            'legal_sources': getattr(mod, 'legal_sources', lambda x: '')(manifest),
            'times': getattr(mod, 'times', lambda x: '')(manifest),
            'temporal_characteristics': getattr(mod, 'temporal_characteristics', lambda x: '')(manifest),
            'contexts': getattr(mod, 'contexts', lambda x: '')(manifest),
            'statements': getattr(mod, 'statements', lambda x: '')(manifest),
        }
        return fragments

    def render_shell(self, prefixes, fragments_list):
        # fragments_list is a list of fragments dicts from render_manifest
        shell_template = self.env.get_template('shell.lrml.j2')
        
        # Aggregate fragments
        aggregated = {
            'legal_sources_content': '\n'.join(f['legal_sources'] for f in fragments_list),
            'times_content': '\n'.join(f['times'] for f in fragments_list),
            'temporal_characteristics_content': '\n'.join(f['temporal_characteristics'] for f in fragments_list),
            'contexts_content': '\n'.join(f['contexts'] for f in fragments_list),
            'statements_content': '\n'.join(f['statements'] for f in fragments_list),
        }
        
        return shell_template.render(
            prefixes=prefixes,
            **aggregated
        )
