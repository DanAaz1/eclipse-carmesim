"""Executar após npm ci para recriar o estúdio e o visualizador portátil."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import subprocess as sp,os,sys,urllib.request,hashlib,shutil,base64,gzip
os.chdir(Path(__file__).parent)
b=Path('build');b.mkdir(exist_ok=True)
if not Path('Eclipse.vrm').exists():sp.check_call([sys.executable,'escultura.py'])
for name in ['Eclipse.vrm','index.html','grave.js','MEDIAPIPE-LICENSE.txt','THREE-LICENSE.txt']:
    shutil.copy(name,b/name)
for name in ['vision_wasm_internal.js','vision_wasm_internal.wasm']:
    shutil.copy(Path('node_modules/@mediapipe/tasks-vision/wasm')/name,b/name)
for k,check in [('face','64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff'),('hand','fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1')]:
    f=b/(k+'.task')
    if not f.exists():
        url=f'https://storage.googleapis.com/mediapipe-models/{k}_landmarker/{k}_landmarker/float16/1/{k}_landmarker.task'
        urllib.request.urlretrieve(url,f)
    if hashlib.sha256(f.read_bytes()).hexdigest()!=check:raise ValueError('Modelo inválido '+k)
sp.check_call([shutil.which("npm.cmd" if os.name=="nt" else "npm"),"run","painel"])
sp.check_call(['node','testes.mjs'])
with ZipFile('plataforma.zip','w',ZIP_DEFLATED,compresslevel=9) as z:
    for n in ['index.html','grave.js','estudio.min.js','Eclipse.vrm','face.task','hand.task','vision_wasm_internal.wasm','vision_wasm_internal.js','THREE-LICENSE.txt','MEDIAPIPE-LICENSE.txt']:z.write(b/n,n)
sp.check_call(['go','build','-trimpath','-ldflags=-s -w','-o','Eclipse.exe','estudio.go'],env={**os.environ,'GOOS':'windows','GOARCH':'amd64'})
import base64,gzip
s=open('index.html',encoding='utf8').read()
s=s.replace('<script type="module" src="estudio.min.js"></script>', '''<script type="module">
const data=Uint8Array.from(atob("'''+base64.b64encode(gzip.compress(open("Eclipse.vrm","rb").read(),compresslevel=8)).decode()+'''"),v=>v.charCodeAt(0));
window.embutido=URL.createObjectURL(await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream("gzip"))).blob());
'''+open("build/estudio.min.js",encoding='utf8').read().replace("</script","<\\/script")+'''</script>''')
open('Eclipse-3D.html','w',encoding='utf8').write(s)
