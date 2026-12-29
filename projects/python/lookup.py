import json
from pathlib import Path


def provider():
    path = Path(__file__).with_name("binding.json")
    return json.loads(path.read_text())["provider"] if path.exists() else None
