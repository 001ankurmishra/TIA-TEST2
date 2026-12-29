import json
import subprocess
import sys
from pathlib import Path

data = json.loads(Path('scenarios',sys.argv[1]+'.json').read_text())
out = Path(sys.argv[2]).resolve()
out.mkdir(parents=True)
ledger = {}
for project, ref in data['pins'].items():
    path = out/project
    root = 'projects/'+project
    tree = subprocess.check_output(['git','rev-parse',ref+':'+root], text=True).strip()
    subprocess.run(['git','init','-q',path],check=True)
    archive = subprocess.check_output(['git','archive',tree])
    subprocess.run(['tar','-xf','-','-C',path],input=archive,check=True)
    def local(*args):
        return subprocess.check_output(['git','-C',path,*args],text=True).strip()
    local('add','.')
    local('commit','-qm','Export '+ref)
    if local('rev-parse','HEAD^{tree}') != tree:
        raise ValueError(project)
    ledger[project] = dict(source=ref,root=root,tree=tree,revision=local('rev-parse','HEAD'))
(out/'pins.json').write_text(json.dumps(ledger,indent=2))
