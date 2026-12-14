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


def frontend_state_keys():
    text = (ROOT / "src" / "state.ts").read_text()
    block = re.search(r"type PluginState = \{(.*?)\};", text, re.S)
    assert block, "PluginState type not found in src/state.ts"
    return set(re.findall(r"(\w+)\??:", block.group(1)))


def backend_state_keys():
    text = (ROOT / "main.py").read_text()
    body = re.search(r"async def get_state.*?return \{(.*?)\}", text, re.S)
    assert body, "get_state return dictionary not found in main.py"
    return set(re.findall(r'"(\w+)":', body.group(1)))


def test_state_keys_match_frontend_type():
    backend = backend_state_keys()
    frontend = frontend_state_keys()
    assert backend == frontend, (
        f"get_state keys and PluginState fields differ: "
        f"backend-only={sorted(backend - frontend)}, "
        f"frontend-only={sorted(frontend - backend)}"
    )
