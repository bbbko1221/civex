import urllib.request
import json

try:
    req = urllib.request.Request('http://localhost:8000/api/projects/1/map-data')
    resp = urllib.request.urlopen(req, timeout=10)
    data = json.loads(resp.read())
    print('SUCCESS:', data['success'])
    print('Project:', data['project']['name'])
    print('Features count:', len(data['geojson']['features']))
except Exception as e:
    print('ERROR:', e)
