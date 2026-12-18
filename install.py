import pathlib,json,subprocess,hashlib,concurrent.futures
root=pathlib.Path(__file__).parent
m=json.loads((root/'manifest.json').read_text())
def download(name):
 size,sha=m['files'][name];f=root/'models'/name;f.parent.mkdir(exist_ok=True,parents=True);tmp=f.with_suffix('.part');url='https://huggingface.co/Comfy-Org/TRELLIS.2/resolve/'+m['rev']+'/'+name
 if not f.exists() and (not tmp.exists() or tmp.stat().st_size!=size):
  subprocess.run(['curl.exe','-fsSL','--retry','4','--connect-timeout','20','--speed-limit','10000','--speed-time','45','-C','-','-o',str(tmp),url],check=True)
 target=f if f.exists() else tmp
 with target.open('rb') as r:
  if target.stat().st_size!=size or hashlib.file_digest(r,'sha256').hexdigest()!=sha:raise ValueError(name)
 if target==tmp:tmp.rename(f)
 print('Verified',name,size,flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(download,m['files']))
