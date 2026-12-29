import json
import subprocess
import sys
import tempfile
from pathlib import Path

from jsonschema import validate
from services import services


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def load(path):
    def unique(items):
        require(len(dict(items)) == len(items), f'duplicate key in {path}')
        return dict(items)
    return json.loads(Path(path).read_text(), object_pairs_hook=unique)


def exercise(ref):
    with tempfile.TemporaryDirectory() as tmp:
        archive = subprocess.check_output(['git', 'archive', ref])
        subprocess.run(['tar', '-xf', '-', '-C', tmp], input=archive, check=True)
        run = subprocess.run([sys.executable, 'tests/check.py', tmp], capture_output=True, text=True)
        if not run.stdout:
            raise ValueError(run.stderr)
        result = json.loads(run.stdout)
        require(run.returncode == int(bool(result['failures'])), 'harness exit mismatch')
        return result


def check(data, truth):
    for directory, record in [('scenarios', data), ('ground-truth', truth)]:
        validate(record, load(f'schemas/v1/{directory}.json'))
    sid = data['id']
    base, head = data['base'], data['head']
    require(sid == truth['id'], 'ID mismatch')
    for name, sha in [('base', base), (sid, head)]:
        require(git('rev-parse', 'refs/tags/fixture/' + name) == sha, 'tag mismatch')
    require(git('merge-base', base, head) == data['mergeBase'] == base == git('rev-parse', head+'^'), 'ancestry')
    require(git('diff','--name-only',base,head).splitlines() == data['files'], 'diff mismatch')
    for project, pin in data['pins'].items():
        expected = head if any(f.startswith('projects/'+project+'/') for f in data['files']) else base
        require(pin == expected, 'wrong project pin')
        git('rev-parse', pin+':projects/'+project)
    require(set(truth['reachable']) == {s for path in truth['paths'] for s in path[1:]}, 'reachability')
    require(set(truth['broken']) <= set(truth['reachable']) and not set(truth['broken']).intersection(truth['unaffected']), 'consumer conflict')
    require(set(truth['detecting']) <= set(truth['relevant']) and not set(truth['excluded']).intersection(truth['relevant']), 'selection conflict')
    require(truth['primary'] not in truth['secondary'], 'duplicate dimension')
    require(set(truth['symbols']+truth['reachable']+truth['unaffected']) <= truth['locations'].keys(), 'missing source')
    for symbol, refs in truth['locations'].items():
        for side, (file, line) in refs.items():
            content = git('show',data[side]+':'+file).splitlines()[line-1]
            require(symbol.split('.')[-1] in content or file.endswith(('.json','.md')), 'bad anchor '+symbol)
    require(set(truth['reachableFiles']) == {next(iter(truth['locations'][s].values()))[0] for s in truth['reachable']}, 'reachable files')
    for path in truth['paths']:
        for source, caller in zip(path, path[1:]):
            require([source,caller] in load('manifests/v1/edges.json'), 'unknown edge')
    require(truth['evidence'] == f'evidence/{sid}.json', 'evidence path')


def main():
    require(services(Path('.')) == load('manifests/v1/services.json'), 'service drift')
    baseline = exercise('fixture/base')
    require(not baseline['failures'] and exercise('HEAD') == baseline, 'baseline regression')
    ids = {f'S{i:03}' for i in range(1,17)}
    for folder in ['scenarios','ground-truth','evidence']:
        require({p.stem for p in Path(folder).glob('*.json')} == ids, folder+' inventory')
    for sid in sorted(ids):
        data = load(f'scenarios/{sid}.json')
        truth = load(f'ground-truth/{sid}.json')
        require(data['id'] == sid, 'filename mismatch')
        check(data,truth)
        require(set(truth['relevant']+truth['excluded']) <= set(baseline['tests']), 'unknown test')
        observed = exercise(data['head'])
        require(set(observed['failures']) == set(truth['detecting']), sid+' unexpected failure set')
        require(load(truth['evidence']) == dict(base=baseline,head=observed), sid+' evidence mismatch')
        print(sid, 'validated', flush=True)


if __name__ == '__main__':
    main()
