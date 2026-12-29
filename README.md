# Checkout fixtures

Use Python 3.13, JDK 25 (English compiler diagnostics), Node 24.11 with native TypeScript stripping, Git and tar. Install from PyPI once. Local runs use temporary directories and no listening ports.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tests/check.py .
python tests/negative.py
python scripts/validate.py
python scripts/export.py S009 /tmp/payment-repos
```

Run from a normal clone with tags. Use the catalog branch harness for both revisions. The initial source tag contains an earlier smoke suite. The validator archives each revision into a temporary directory. Java compilation gates the suite. S013 therefore has no runtime observations. Exit 1 from the standalone suite means a failed check. Replay requires exact agreement including failure messages and billing total.

## Catalog

All changes start at `fixture/base`. Each ID names a tag under `fixture/`. See [integration](docs/integration.md) and [assessment coverage](docs/coverage.md).

Head tag | Designed change | Detecting checks
---|---|---
fixture/S001 | Required currency omitted by request and direct probes Direct provider probes fail before client execution. Direct provider probes fail before client execution. | checkout, payment, web, admin, response
fixture/S002 | Rename reserve to inventory.allocate leaves stale calls | checkout, boundary, shortage
fixture/S003 | 1.245 rounds to 1.24 instead of 1.25 | billing
fixture/S004 | Whitespace preserves subscription | None
fixture/S005 | Local guide only | None
fixture/S006 | Order payload lacks currency | checkout, request
fixture/S007 | Exact stock now rejected | boundary, checkout
fixture/S008 | PRIMARY fixes pay host for configured | None
fixture/S009 | Web requires receipt, admin defaults to pending, checkout passes body through | web
fixture/S010 | Web requires receipt, admin defaults to pending, checkout passes body through | None
fixture/S011 | Report selects removed total while id survives | report
fixture/S012 | Archive defaults to anonymous while delivery indexes user | strict
fixture/S013 | Gateway loses eligible at compile time | compile
fixture/S014 | Shortage should abort checkout | shortage
fixture/S015 | Provider pin unavailable | None
fixture/S016 | Finite recursion reaches first and second only | None
