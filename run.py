import argparse,json,os,time,urllib.request,urllib.error,pathlib,psutil,subprocess,sys,uuid,threading,hashlib,struct
root=pathlib.Path(__file__).resolve().parent
api=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def req(route,data=None,port=8190):
 r=urllib.request.Request(f'http://127.0.0.1:{port}/'+route,headers={'Content-Type':'application/json'},data=None if data is None else json.dumps(data).encode())
 with api.open(r,timeout=12) as s:return json.loads(s.read() or b'{}')
def idle():
 for port in (8188,8189,8190):
  try:q=req('queue',port=port)
  except urllib.error.URLError as e:
   if port!=8190 and isinstance(e.reason,ConnectionRefusedError):continue
   raise
  if any(q.values()):sys.exit(f'Defer: {port} busy')
 if any((x.info['name']or '').lower().startswith(('unreal','showdown','dotnet.exe','blender.exe','basalt.exe')) for x in psutil.process_iter(['name'])):sys.exit('Defer: occupied')
 if psutil.virtual_memory().available<16*2**30:sys.exit('Defer: RAM')
 if int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).decode().strip())<9600:sys.exit('Defer: VRAM')
a=argparse.ArgumentParser();a.add_argument('image');a.add_argument('--submit',action='store_true');a.add_argument('--smoke',action='store_true');args=a.parse_args()
if pathlib.Path(args.image).name!=args.image or not (root/'input'/args.image).is_file():sys.exit('Supply an existing input filename only')
g=json.loads((root/'shape-api.json').read_text());g['122']['inputs']['image']=args.image;name='vb_'+uuid.uuid4().hex[:12];g['333']['inputs']['filename_prefix']='VideoBesalt/'+name
if args.smoke:
 for k in ['3','18']:g[k]['inputs']['steps']=4
nodes=req('object_info');print(req('system_stats')['devices'][0]['name'],flush=True)
for k,n in g.items():
 spec=nodes[n['class_type']]['input']['required'];missing=set(spec)-n['inputs'].keys()
 if missing:sys.exit(str(missing))
 if n['class_type'].endswith('Loader'):
  key=next(iter(spec));f=n['inputs'][key];print(f,flush=True)
  if f not in spec[key][0]:sys.exit('Not indexed')
if not args.submit:sys.exit(0)
idle();base=root/'receipts'/name;base.mkdir(parents=True);(base/'graph.json').write_text(json.dumps(g,indent=2));
try:r=req('prompt',{'prompt':g,'client_id':name})
except urllib.error.HTTPError as e:sys.exit(e.read().decode()[:1000])
pid=r['prompt_id'];print(name,pid,flush=True);(base/'prompt.json').write_text(json.dumps(r));low=psutil.virtual_memory().available;done=threading.Event()
def guard():
 global low
 while not done.wait(.25):
  low=min(low,psutil.virtual_memory().available)
  if low<9.5*2**30:
   print('Reserve guard',low,flush=True);req('interrupt',{'prompt_id':pid});return
threading.Thread(target=guard,daemon=True).start();start=time.monotonic()
while time.monotonic()-start<360:
 time.sleep(2)
 try:h=req('history/'+pid).get(pid)
 except OSError:continue
 if not h:continue
 done.set();(base/'history.json').write_text(json.dumps(h));print(h['status']['status_str'],round(low/2**30,2),'GiB min',round(time.monotonic()-start,1),'s',flush=True)
 if h['status']['status_str']!='success':
  e=h['status']['messages'][-1][1];sys.exit(str([e.get(k) for k in ['node_id','node_type','exception_message']])[:700])
 f=next((root/'output/VideoBesalt').glob(name+'*.glb'));d=f.read_bytes();assert d[:4]==b'glTF' and struct.unpack_from('<I',d,8)[0]==len(d);j=json.loads(d[20:20+struct.unpack_from('<I',d,12)[0]]);print(f,len(d),len(j['meshes']),hashlib.sha256(d).hexdigest());subprocess.run([sys.executable, str(root / "mesh_gate.py"), str(f)],check=True);break
else:req('interrupt',{'prompt_id':pid});sys.exit('Timeout; inspect queue')
