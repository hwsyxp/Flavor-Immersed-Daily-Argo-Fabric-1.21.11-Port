from pathlib import Path as P
import os,sys,subprocess,hashlib,zipfile,io,json,re
work=P('移植工作区');src=P('02_来源与构建');report=P('核验记录');report.mkdir(exist_ok=True);jbin=P(os.environ['PORT_JAVA'])
old=zipfile.ZipFile('公开编译依赖.zip')
def run(exe,args,cwd=None):
    return subprocess.run([str(exe),*map(str,args)],cwd=cwd,check=True,stdout=subprocess.PIPE,encoding='utf8',errors='replace').stdout
dev=work/'目标映射'
import tempfile
def sha(data):return hashlib.sha256(data).hexdigest()
def dump(name,data):(report/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
project=work/'FIDA'
root=project/'src'
dest=P('产物')
dest.mkdir(exist_ok=True)
libraries=[dev/'fabric-access-mojang.jar',dev/'mc-mojang.jar',dev/'deps-mojang.jar',dev/'pf-emi-api.jar',
           dev/'forgeconfigapiport-mojang.jar',dev/'tacz-mojang.jar',src/'Loader.jar',src/'sponge-mixin.jar',
           work/'界面原生/成员/mixinextras.jar',*(work/'目标类库').glob('*.jar')]
mapping=work/'gradle-cache/caches/modules-2/files-2.1'
remapper=os.pathsep.join(str(f.resolve()) for f in [dev,*[next(mapping.rglob(k+'-*.jar')) for k in ('mapping-io','tiny-remapper')],*src.glob('asm*.jar')])
def writejar(path, files):
    with zipfile.ZipFile(path,'w') as archive:
        for name,data in sorted(files.items()):
            entry=zipfile.ZipInfo(name,(2026,1,1,0,0,0))
            entry.compress_type=zipfile.ZIP_DEFLATED
            archive.writestr(entry,data)
with tempfile.TemporaryDirectory(prefix='fida-',dir=project) as temp:
    folder=P(temp)
    classes=folder/'classes'
    subprocess.run([sys.executable,'-X','utf8',src/'目标源码编译.py','FIDA'],env=dict(os.environ,R82_FIDA_CLASSES=str(classes.resolve())),check=True)
    tests=[]
    for test in sorted((root/'test/java').rglob('*.java')):
        name=test.relative_to(root/'test/java').with_suffix('').as_posix()
        result=run(jbin/'java',['-ea','-cp',os.pathsep.join(map(str,[classes,*libraries])),name.replace('/','.')])
        tests.append(name)
        print(name,result.strip())
    named={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob('*.class')}
    named={k:v for k,v in named.items() if k.split('$')[0].removesuffix('.class') not in tests}
    assert all(v[:4]==bytes.fromhex('cafebabe') and v[6:8]==bytes([0,65]) for v in named.values())
    writejar(folder/'named.jar',named)
    run(jbin/'java',['-Xmx2G','-cp',remapper,'RemapDev','mixin',dev/'all.tiny','mojang','intermediary',folder/'named.jar',folder/'remapped.jar',*libraries])
    with zipfile.ZipFile(folder/'remapped.jar') as archive:
        rows={k:archive.read(k) for k in archive.namelist()}
    assert set(named)==set(rows)
    overrides=[]
    for directory in [root/'generated/resources',root/'main/resources']:
        for f in directory.rglob('*'):
            if not f.is_file():continue
            k=f.relative_to(directory).as_posix()
            if k in rows:
                assert k.startswith('assets/flavor_immersed_daily_argo/items/') and k.split('/')[-1] in {'braised_prawns.json','donkey_feast.json','pot_stew_goose.json'},k
                overrides.append(k)
            rows[k]=f.read_bytes()
    metadata=json.loads(rows['fabric.mod.json'])
    for group,entries in metadata['entrypoints'].items():
        for entry in entries:assert entry.replace('.','/')+'.class' in rows
    configs=[]
    for item in metadata['mixins']:
        name=item if isinstance(item,str) else item['config'];config=json.loads(rows[name])
        for side in ('mixins','client','server'):
            for name in config.get(side,[]):
                target=config['package']+'.'+name
                assert target.replace('.','/')+'.class' in rows,target
                configs.append(target)
    target=dest/(metadata['id']+'-'+metadata['version']+'-fabric.jar')
    tmp=target.with_suffix('.part')
    writejar(tmp,rows)
    with zipfile.ZipFile(tmp) as q:
        assert q.testzip() is None and set(q.namelist())==set(rows)
        for name,data in rows.items():assert q.read(name)==data
    tmp.replace(target)
    info={'SHA256':sha(target.read_bytes()),'字节':target.stat().st_size,'生产Java源文件':len(list((root/'main/java').rglob('*.java'))),'生产class':len(named),'归档成员':len(rows),'通过的上游测试':tests,'已核对入口':metadata['entrypoints'],'已核对Mixin类':configs,'采用主资源的三个特殊物品模型':sorted(overrides),'实机测试':False}
    dump('东篱南山居实验构建.json',info)
    print(target,info['生产class'],info['归档成员'],info['SHA256'])
