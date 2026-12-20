"""Inspect installed library attributes referenced directly by generated Python."""
import ast
import difflib
import importlib
import sys
from pathlib import Path

path = Path(sys.argv[1])
try:
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
except (OSError, SyntaxError, ValueError) as error:
    print(str(error))
    sys.exit(1)
modules = {}
for node in tree.body:
    if isinstance(node, ast.Import):
        for alias in node.names:
            modules[alias.asname or alias.name.split(".")[0]] = (
                alias.name if alias.asname else alias.name.split(".")[0]
            )
errors = {}
for node in ast.walk(tree):
    if not isinstance(node, ast.Attribute) or not isinstance(node.value, ast.Name):
        continue
    name = modules.get(node.value.id)
    if not name or (name, node.attr) in errors:
        continue
    try:
        module = importlib.import_module(name)
    except Exception:
        continue
    if hasattr(module, node.attr):
        continue
    try:
        importlib.import_module(name + "." + node.attr)
        continue
    except ImportError:
        pass
    names = [key for key in dir(module) if not key.startswith("_")]
    near = difflib.get_close_matches(node.attr, names, n=5, cutoff=.2)
    errors[name, node.attr] = f"Line {node.lineno}: {name}.{node.attr} unavailable. Installed names: {near or names[:15]}"
for error in list(errors.values())[:8]:
    print(error)
sys.exit(bool(errors))
