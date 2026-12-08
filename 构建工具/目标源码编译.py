from pathlib import Path as P
import os,sys,subprocess,hashlib,zipfile,io,json,re
work=P('移植工作区');src=P('02_来源与构建');report=P('核验记录');report.mkdir(exist_ok=True);jbin=P(os.environ['PORT_JAVA'])
old=zipfile.ZipFile('公开编译依赖.zip')
def run(exe,args,cwd=None):
    return subprocess.run([str(exe),*map(str,args)],cwd=cwd,check=True,stdout=subprocess.PIPE,encoding='utf8',errors='replace').stdout
dev=work/'目标映射';dep=work/'目标类库'
failed=[]
for proj in (sys.argv[1:] or ['Bakeries','FIDA','ImmersiveBakery','NatureFabric']):
 ns='yarn' if proj=='NatureFabric' else 'mojang'
 root=work/proj; classes=P(os.environ['R82_BAKER_CLASSES']) if proj=='Bakeries' and 'R82_BAKER_CLASSES' in os.environ else root/'target-classes';classes=P(os.environ['R82_NATURE_CLASSES']) if proj=='NatureFabric' and 'R82_NATURE_CLASSES' in os.environ else classes;classes=P(os.environ['R82_FIDA_CLASSES']) if proj=='FIDA' and 'R82_FIDA_CLASSES' in os.environ else classes;classes=P(os.environ["R82_IB_CLASSES"]) if proj=="ImmersiveBakery" and "R82_IB_CLASSES" in os.environ else classes;classes.mkdir(exist_ok=True)
 cp=os.pathsep.join(map(str,[dev/('fabric-access-'+ns+'.jar'),dev/('mc-'+ns+'.jar'),dev/('deps-'+ns+'.jar'),*[f for f in dev.glob('*-mojang.jar') if f.name not in ['mc-mojang.jar','deps-mojang.jar'] and not f.name.startswith('fabric-access-') and ns=='mojang'],*([dev/'pf-emi-api.jar'] if proj=='FIDA' else []),src/'annotations.jar',src/'jsr305.jar',src/'night-core.jar',src/'night-toml.jar',work/'界面原生/成员/mixinextras.jar',src/'Loader.jar',src/'sponge-mixin.jar',*src.glob('asm*.jar'),*dep.glob('*.jar'),*([work/'Bakeries/target-classes'] if proj=='ImmersiveBakery' else [])]))
 files=list((root/'src').rglob('*.java'))
 args=['-J-Dfile.encoding=UTF-8','-proc:none','-encoding','UTF-8','--release','21','-Xmaxerrs','8000','-Xmaxwarns','10','-classpath',cp,'-d',str(classes),*map(str,files)]
 argfile=root/'javac-args.txt';argfile.write_text('\n'.join('"'+s.replace('\\','/')+'"' for s in args if not s.startswith('-J')), 'utf8')
 res=subprocess.run([jbin/'javac','-J-Dfile.encoding=UTF-8','-J-Duser.language=en','-J-Dstdout.encoding=UTF-8','-J-Dstderr.encoding=UTF-8','@'+str(argfile)],capture_output=True)
 (report/(proj+'-Java21诊断.txt')).write_bytes(res.stderr+res.stdout)
 if res.returncode and len(sys.argv)==2: print('整套源码编译失败',proj)
 print(proj,len(files),res.returncode,(res.stderr+res.stdout).decode('utf8','replace')[-120:])

 if res.returncode:failed.append(proj)
if failed:sys.exit(1)
