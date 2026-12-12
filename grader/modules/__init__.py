"""Discover module specifications without making partial workspaces unusable."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


def load_modules():
    modules = []
    root = Path(__file__).resolve().parent
    for path in sorted(root.glob("*.py")):
        if path.name == "__init__.py":
            continue
        try:
            spec = spec_from_file_location(f"grader.modules.{path.stem}", path)
            if not spec or not spec.loader:
                continue
            module = module_from_spec(spec)
            spec.loader.exec_module(module)
            getter = getattr(module, "get_module_spec", None)
            if callable(getter):
                item = getter()
                if item is not None:
                    modules.append(item)
        except Exception as exc:  # an unfinished module must not block other modules
            print(f"Warning: skipped {path.name}: {exc}")
    return sorted(modules, key=lambda item: (item.ring, item.module_id))


get_modules = load_modules
