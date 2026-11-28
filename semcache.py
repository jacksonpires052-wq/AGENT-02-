# Faz o celular sempre buscar a versao nova da pagina e das listas
import json, os
p = os.path.expanduser('~/site-jackson/firebase.json'); c = json.load(open(p))
h = c['hosting'][0] if isinstance(c['hosting'], list) else c['hosting']
h['headers'] = [{'source': '**/*.@(html|json)', 'headers': [{'key': 'Cache-Control', 'value': 'no-cache'}]},
                {'source': '/', 'headers': [{'key': 'Cache-Control', 'value': 'no-cache'}]}]
json.dump(c, open(p, 'w'), indent=2); print('firebase.json ok')
