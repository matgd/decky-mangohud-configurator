import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def frontend_callables():
    names = []
    for path in (ROOT / "src").rglob("*.ts*"):
        if path.name.endswith(".test.ts"):
            continue
        names.extend(re.findall(r'callable<[^>]*>\("([^"]+)"\)', path.read_text()))
    return names


def backend_methods():
    return set(re.findall(r"async def (\w+)\(", (ROOT / "main.py").read_text()))


def test_every_frontend_callable_exists_in_backend():
    names = frontend_callables()
    assert names, "no callables found in src/"
    missing = set(names) - backend_methods()
    assert not missing, f"frontend calls missing in backend: {sorted(missing)}"
