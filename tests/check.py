import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

from jsonschema import validate

root = Path(sys.argv[1]).resolve() / "projects"
sys.path.insert(0, str(root / "python"))
import orders, payments, notifications, inventory, routing, lookup, graph

def read(name):
    return (root / name).read_text()

def client(name):
    module = (root / "typescript" / (name + ".ts")).as_uri()
    code = f'import {{{name}}} from "{module}"; console.log({name}({json.dumps(payments.charge(125))}))'
    result = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True)
    if result.returncode:
        assert "Cannot read properties of undefined" in result.stderr, result.stderr
        raise RuntimeError("missing receipt")
    return result.stdout.strip()

def query(name):
    db = sqlite3.connect(":memory:")
    for file in ["schema", "migration", "view"]:
        db.executescript(read("sql/" + file + ".sql"))
    db.execute("INSERT INTO orders VALUES(1,125,1)")
    return db.execute(read("sql/" + name + ".sql")).fetchone()[0]

with tempfile.TemporaryDirectory() as build:
    compile_result = subprocess.run(["javac", "-d", build, *sorted((root/"java").glob("*.java"))], capture_output=True, text=True)
    if compile_result.returncode:
        assert "symbol:   method eligible(String)" in compile_result.stderr and "1 error" in compile_result.stderr
        print(json.dumps(dict(tests=["compile"], failures={"compile":"Gateway.java missing Customers.eligible(String)"})))
        sys.exit(1)
    eligible, total = subprocess.check_output(["java","-cp",build,"Gateway","Ada"], text=True).splitlines()
    paths = json.loads(read("contracts/api.json"))["paths"]
    os.environ["TARGET"] = "https://pay.example"
    def shortage():
        try:
            orders.checkout(True, 0)
        except ValueError as error:
            return str(error) == "insufficient stock"
        return False

    checks = {
        "compile": lambda: True,
        "shortage": shortage,
        "checkout": lambda: orders.checkout(eligible == "true")[:2] == (0, payments.charge(125)),
        "boundary": lambda: inventory.reserve(1,1) == 0,
        "payment": lambda: payments.charge(125)["amount"] == 125,
        "billing": lambda: total == "1.25",
        "web": lambda: client("web") == "PAID",
        "admin": lambda: client("admin") in ("paid","pending"),
        "report": lambda: query("report") == 125,
        "ids": lambda: query("ids") == 1,
        "strict": lambda: notifications.deliver(orders.publish()),
        "archive": lambda: notifications.archive(orders.publish()) in ("Ada","anonymous"),
        "event": lambda: validate(orders.publish(), json.loads(read("contracts/event.json"))) is None,
        "response": lambda: validate(payments.charge(125), paths["/status"]["get"]["responses"]["200"]["content"]["application/json"]["schema"]) is None,
        "request": lambda: validate({"amount":125}, paths["/pay"]["post"]["requestBody"]["content"]["application/json"]["schema"]) is None,
        "hosts": lambda: routing.configured() == routing.dynamic() == "https://pay.example/status",
        "binding": lambda: lookup.provider() in ("payments", None),
        "cycle": lambda: graph.first(4) == 0,
        "control": lambda: graph.isolated() == 9,
    }
    failures = {}
    for name, check in checks.items():
        try:
            assert check()
        except Exception as error:
            failures[name] = type(error).__name__ + ": " + str(error).split("\n")[0]
    print(json.dumps(dict(tests=list(checks), failures=failures, total=total)))
    sys.exit(bool(failures))
