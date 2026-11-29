import json, os
p = os.path.expanduser('~/site-jackson/firebase.json'); c = json.load(open(p))
c['firestore'] = {'rules': 'firestore.rules'}
json.dump(c, open(p, 'w'), indent=2); print('firestore cfg ok')
