from pathlib import Path as P
import os,sys,subprocess,hashlib,zipfile,io,json,re
work=P('移植工作区');src=P('02_来源与构建');report=P('核验记录');report.mkdir(exist_ok=True);jbin=P(os.environ['PORT_JAVA'])
old=zipfile.ZipFile('公开编译依赖.zip')
def run(exe,args,cwd=None):
    return subprocess.run([str(exe),*map(str,args)],cwd=cwd,check=True,stdout=subprocess.PIPE,encoding='utf8',errors='replace').stdout
dev=work/'目标映射'
cache=work/'TaCZ接口检查';cache.mkdir(exist_ok=True)
jar=src/'TaCZ社区目标版本.jar'
url='https://github.com/fxderico/tacz-port/releases/download/v1.1.8-port.1/tacz-fabric-1.21.11.jar'
expected='71df83c4ddc91554130ab82fe1b970895567a93c63657638b793cb1f0ee81476'
if not jar.exists():
 subprocess.run(['curl.exe','-fLsS','--retry','2','--max-time','180','-o',jar,url],check=True)
with jar.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expected
dep=work/'gradle-cache/caches/modules-2/files-2.1'
cp=os.pathsep.join(str(p.resolve()) for p in [dev,*[next(dep.rglob(k+'-*.jar')) for k in ('mapping-io','tiny-remapper')],*src.glob('asm*.jar')])
mapped=dev/'tacz-mojang.jar'
run(jbin/'java',['-Xmx2G','-cp',cp,'RemapDev','remap',dev/'all.tiny','intermediary','mojang',jar,mapped,dev/'mc-intermediary.jar',dev/'deps-intermediary.jar'])
