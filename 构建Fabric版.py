"""从原作者固定版本与本仓库的移植差异重建 Fabric 1.21.11 版本。"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

repo = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--jdk', type=Path, required=True, help='JDK 21 根目录')
parser.add_argument('--work', type=Path, default=repo/'build', help='单独的构建目录')
parser.add_argument('--offline', action='store_true', help='仅使用已下载并通过哈希验证的文件')
args = parser.parse_args()
folder = args.work.resolve()
folder.mkdir(exist_ok=True, parents=True)
bin_dir = args.jdk.resolve()/'bin'
env = dict(os.environ, PORT_JAVA=str(bin_dir), PYTHONUTF8='1')
subprocess.run([bin_dir/'javac','-version'], check=True)
def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def child(root, relative):
    path = (root/relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError(relative)
    return path

for row in json.loads((repo/'构建工具/依赖锁.json').read_text('utf8')):
    target = child(folder, row['路径'])
    if target.is_file() and digest(target) == row['SHA256']:
        continue
    if args.offline:
        raise SystemExit('本地依赖缺失或校验失败：'+row['路径'])
    target.parent.mkdir(exist_ok=True, parents=True)
    tmp = target.with_name(target.name+'.part')
    subprocess.run(['curl','-fLsS','--retry','3','-o',tmp,row['来源']],check=True)
    if digest(tmp) != row['SHA256']:
        raise ValueError('下载校验失败：'+row['路径'])
    tmp.replace(target)

project = folder/'移植工作区/FIDA'
project.mkdir(exist_ok=True, parents=True)
with zipfile.ZipFile(repo/'Fabric移植差异.zip') as patch, zipfile.ZipFile(folder/'上游原件.zip') as upstream:
    changes = json.loads(patch.read('changes.json'))
    assert digest(folder/'上游原件.zip') == changes['upstream_sha256']
    members = {p.partition('/')[2]:p for p in upstream.namelist() if '/' in p and not p.endswith('/')}
    for relative, row in changes['files'].items():
        expected, base = row[:2]
        data = upstream.read(members[base]) if base else b''
        if len(row) == 3:
            tokens = re.findall(r'[\w$]+|\s+|[^\w\s]', data.decode('utf8'))
            data = ''.join(op if isinstance(op,str) else ''.join(tokens[op[0]:op[1]]) for op in row[2]).encode()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError('源码校验失败：'+relative)
        target = child(project, relative)
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_bytes(data)
    unexpected = {p.relative_to(project).as_posix() for p in (project/'src').rglob('*') if p.is_file()} - changes['files'].keys()
    if unexpected:
        raise ValueError('请采用独立的构建目录。发现额外源码：'+str(sorted(unexpected)[:3]))
sdk = folder/'02_来源与构建'
for path in (repo/'构建工具').iterdir():
    if path.suffix in {'.java','.py'}:
        shutil.copyfile(path,sdk/path.name)
with zipfile.ZipFile(folder/'公开编译依赖.zip','w') as out:
    for path in sorted((folder/'外部模组').glob('*.jar')):
        out.write(path,'mods/'+path.name)
with zipfile.ZipFile(sdk/'Loader.jar') as loader:
    target = folder/'移植工作区/界面原生/成员/mixinextras.jar'
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_bytes(loader.read(next(n for n in loader.namelist() if n.startswith('META-INF/jars/mixinextras') and n.endswith('.jar'))))
for script in ['映射目标编译类.py','Fabric访问拓宽.py','TaCZ四类接口核验.py','构建东篱南山居实验件.py']:
    subprocess.run([sys.executable,'-X','utf8',sdk/script],env=env,cwd=folder,check=True)
jar = next((folder/'产物').glob('flavor_immersed_daily_argo-*-fabric.jar'))
expected = '050205dabf48de918673a3d4952db92dbc472f41a6a1f7d1cf737af471810724'
if digest(jar) != expected:
    raise ValueError('构建产物与已验证版本的 SHA-256 不同')
print('成品', jar, expected)
