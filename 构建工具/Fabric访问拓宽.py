from pathlib import Path as P
import os,sys,subprocess,hashlib,zipfile,io,json,re
work=P('移植工作区');src=P('02_来源与构建');report=P('核验记录');report.mkdir(exist_ok=True);jbin=P(os.environ['PORT_JAVA'])
old=zipfile.ZipFile('公开编译依赖.zip')
def run(exe,args,cwd=None):
    return subprocess.run([str(exe),*map(str,args)],cwd=cwd,check=True,stdout=subprocess.PIPE,encoding='utf8',errors='replace').stdout
dev=work/'目标映射'
libcache=work/'gradle-cache/caches/modules-2/files-2.1'
cp=os.pathsep.join(str(p.resolve()) for p in [dev,src/'Loader.jar',*[next(libcache.rglob(k+'-*.jar')) for k in ('mapping-io','tiny-remapper')],*src.glob('asm*.jar')])
run(jbin/'javac',['-encoding','UTF-8','-cp',cp,'-d',dev,src/'FabricAccess.java'])
fabric=next(n for n in old.namelist() if n.startswith('mods/') and 'fabric-api-' in n.lower())
rules=[]
with zipfile.ZipFile(io.BytesIO(old.read(fabric))) as api:
 for child in sorted(api.namelist()):
  if not child.endswith('.jar'):continue
  with zipfile.ZipFile(io.BytesIO(api.read(child))) as module:
   metadata=json.loads(module.read('fabric.mod.json'))
   name=metadata.get('accessWidener') or metadata.get('classTweaker')
   if name:
    p=dev/(metadata['id']+'.aw')
    p.write_bytes(module.read(name));rules.append(p)
for needle in ['create-fly-','patchouli-','farmersdelight']:
 for path in old.namelist():
  if path.startswith('mods/') and path.endswith('.jar') and needle in path.lower():
   with zipfile.ZipFile(io.BytesIO(old.read(path))) as mod:
    if 'fabric.mod.json' not in mod.namelist():continue
    metadata=json.loads(mod.read('fabric.mod.json'))
    name=metadata.get('accessWidener') or metadata.get('classTweaker')
    if name:
     p=dev/(metadata['id']+'.aw');p.write_bytes(mod.read(name));rules.append(p)
rules.append(work/'FIDA/src/main/resources/flavor_immersed_daily_argo.accesswidener')
assert len(rules)>0
raw=dev/'fabric-access-intermediary.jar'
result=run(jbin/'java',['-cp',cp,'FabricAccess',dev/'mc-intermediary.jar',raw,*rules])
for ns in ['mojang','yarn']:
 run(jbin/'java',['-Xmx2G','-cp',cp,'RemapDev','remap',dev/'all.tiny','intermediary',ns,raw,dev/('fabric-access-'+ns+'.jar'),dev/'mc-intermediary.jar'])
(report/'Fabric实际访问拓宽.txt').write_text(result,'utf8')
print(result)
