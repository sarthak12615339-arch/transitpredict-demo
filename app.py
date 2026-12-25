from flask import Flask, request, jsonify, send_from_directory
from datetime import datetime, timezone
from threading import Lock
import os, math, json

app=Flask(__name__,static_folder="static")
lock=Lock(); sessions={}
DATA_FILE=os.environ.get("DATA_FILE","transitpredict_data.json")
ADMIN_PIN=os.environ.get("ADMIN_PIN","SARTHAK9")
DEFAULT={
 "stops":{"Swargate":[18.5018,73.8636],"Market Yard":[18.4857,73.8726],"Bibwewadi":[18.4680,73.8660],"VIT Pune":[18.4622,73.8670],"Deccan":[18.5164,73.8410],"Shivajinagar":[18.5308,73.8475],"Nal Stop":[18.5074,73.8310],"Kothrud":[18.5074,73.8077]},
 "routes":{"291":["Swargate","Market Yard","Bibwewadi","VIT Pune"],"19":["Kothrud","Nal Stop","Deccan","Shivajinagar"],"42":["Swargate","Market Yard","Bibwewadi"]},
 "vehicles":{"MH12CE1233":"291","MH22CE4627":"291"}}
def load_data():
 try:
  with open(DATA_FILE,encoding='utf-8') as f:return json.load(f)
 except Exception:return json.loads(json.dumps(DEFAULT))
data=load_data()
data.setdefault("stops", {})
data.setdefault("routes", {})
data.setdefault("vehicles", {})
def save_data():
 with open(DATA_FILE,'w',encoding='utf-8') as f:json.dump(data,f,indent=2)
def haversine_km(a,b):
 lat1,lon1=a;lat2,lon2=b;r=6371;p1,p2=math.radians(lat1),math.radians(lat2);dp=math.radians(lat2-lat1);dl=math.radians(lon2-lon1);x=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2;return 2*r*math.asin(math.sqrt(x))
@app.get('/')
def home():return send_from_directory('static','index.html')
@app.get('/api/config')
def config():
 return jsonify(stops={k:{'lat':v[0],'lng':v[1]} for k,v in data['stops'].items()},routes=data['routes'],vehicles=data.get('vehicles',{}))
@app.post('/api/admin/verify')
def admin_verify():
 d=request.get_json(silent=True) or {}
 if str(d.get('pin',''))!=ADMIN_PIN:return jsonify(error='Incorrect admin access code.'),403
 return jsonify(ok=True,message='Admin access verified.')

@app.post('/api/admin/save')
def admin_save():
 d=request.get_json(silent=True) or {}
 if str(d.get('pin',''))!=ADMIN_PIN:return jsonify(error='Incorrect admin access code.'),403
 try:
  bus=str(d['bus']).strip(); stops=[x.strip() for x in d['route'].split('>') if x.strip()]
  if not bus or len(stops)<2:raise ValueError('Enter a bus number and at least two ordered stops separated by >.')
  for name,lat,lng in d.get('new_stops',[]):
   name=name.strip();lat=float(lat);lng=float(lng)
   if name and -90<=lat<=90 and -180<=lng<=180:data['stops'][name]=[lat,lng]
  missing=[s for s in stops if s not in data['stops']]
  if missing:raise ValueError('Add coordinates for these stops first: '+', '.join(missing))
  data['routes'][bus]=stops
  plates=[p.strip().upper().replace(' ','') for p in d.get('plates','').split(',') if p.strip()]
  for plate in plates:data['vehicles'][plate]=bus
  for plate,b in list(data['vehicles'].items()):
   if b==bus and plate not in plates: pass
  save_data();return jsonify(ok=True,message=f'Saved Bus {bus}, route and {len(plates)} vehicle registration(s).')
 except (KeyError,ValueError,TypeError) as e:return jsonify(error=str(e)),400
@app.post('/api/admin/stop')
def add_stop():
 d=request.get_json(silent=True) or {}
 if str(d.get('pin',''))!=ADMIN_PIN:return jsonify(error='Incorrect admin access code.'),403
 try:
  name=str(d['name']).strip();lat=float(d['lat']);lng=float(d['lng'])
  if not name or not(-90<=lat<=90 and -180<=lng<=180):raise ValueError('Enter a stop name and valid latitude/longitude.')
  data['stops'][name]=[lat,lng];save_data();return jsonify(ok=True,message='Stop saved.')
 except Exception as e:return jsonify(error=str(e)),400
@app.post('/api/location')
def update_location():
 d=request.get_json(silent=True) or {}
 for k in ('session','plate','lat','lng'):
  if k not in d:return jsonify(error=f'Missing {k}'),400
 plate=str(d['plate']).strip().upper().replace(' ','')[:20];bus=data['vehicles'].get(plate)
 if not bus:return jsonify(error='Vehicle registration not found. Ask the administrator to add this number plate and bus route.'),404
 try:
  lat,lng=float(d['lat']),float(d['lng'])
  if not(-90<=lat<=90 and -180<=lng<=180):raise ValueError()
 except (TypeError,ValueError):return jsonify(error='Invalid GPS coordinates'),400
 session=str(d['session']).strip().upper()[:32]
 with lock:sessions.setdefault(session,{})[plate]={'bus':bus,'plate':plate,'route':data['routes'][bus],'lat':lat,'lng':lng,'updated':datetime.now(timezone.utc).isoformat()}
 return jsonify(ok=True,bus=bus,plate=plate,route=data['routes'][bus])
@app.get('/api/buses')
def buses():
 session=request.args.get('session','').strip().upper()[:32]
 with lock:items=list(sessions.get(session,{}).values())
 return jsonify(buses=items)
@app.get('/health')
def health():return jsonify(status='ok')
if __name__=='__main__':app.run(host='0.0.0.0',port=int(os.environ.get('PORT','5000')))
