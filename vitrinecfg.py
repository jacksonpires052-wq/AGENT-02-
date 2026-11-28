import json, os
p = os.path.expanduser('~/site-jackson/firebase.json'); c = json.load(open(p))
h = c['hosting'][0] if isinstance(c['hosting'], list) else c['hosting']
rw = [r for r in h.get('rewrites', []) if r.get('source') not in ('/v', '/v/**')]
h['rewrites'] = [{'source': '/v', 'destination': '/vitrine.html'}, {'source': '/v/**', 'destination': '/vitrine.html'}] + rw
json.dump(c, open(p, 'w'), indent=2); print('rewrites', h['rewrites'])
