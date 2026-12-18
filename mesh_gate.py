import json,struct,sys
from pathlib import Path
f=Path(sys.argv[1]);
with f.open('rb') as stream:
 magic,ver,size,n,kind=struct.unpack('<4sIIII',stream.read(20));assert magic==b'glTF' and ver==2 and size==f.stat().st_size and kind==0x4E4F534A
 data=json.loads(stream.read(n))
assert len(data['meshes'])==1
for primitive in data['meshes'][0]['primitives']:
 a=data['accessors'][primitive['attributes']['POSITION']];span=[h-l for h,l in zip(a['max'],a['min'])];print(f.name,span)
 if min(span)<=max(span)*.01:sys.exit('HOLD: effectively planar for volumetric subject')
print('Extent check only; visual and connectivity review required')
