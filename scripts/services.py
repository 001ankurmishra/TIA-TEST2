import json
from pathlib import Path

def services(root):
    return {(p.parent.name + '/' + p.stem): str(p.relative_to(root)) for p in sorted((root/'projects').glob('*/*')) if p.is_file()}

if __name__ == '__main__':
    print(json.dumps(services(Path('.')), indent=2))
