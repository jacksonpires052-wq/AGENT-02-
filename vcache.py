import json, os
p = os.path.expanduser('~/site-jackson/firebase.json'); c = json.load(open(p))
h = c['hosting'][0] if isinstance(c['hosting'], list) else c['hosting']
hs = [x for x in h.get('headers', []) if x.get('source') not in ('/v', '/v/**')]
nc = [{'key': 'Cache-Control', 'value': 'no-cache'}]
h['headers'] = hs + [{'source': '/v', 'headers': nc}, {'source': '/v/**', 'headers': nc}]
json.dump(c, open(p, 'w'), indent=2); print('vcache ok')
