"""Save and load objects as JSON."""
import json
from pathlib import Path

from models import Project, Task, User

TYPES = {"users": User, "projects": Project, "tasks": Task}


def load(path):
    """Rebuild all objects. A missing file means no data."""
    for cls in TYPES.values():
        cls.clear()
    path = Path(path)
    if not path.exists():
        return
    try:
        data = json.loads(path.read_text())
        for key, cls in TYPES.items():
            for item in data.get(key, []):
                cls(**item)
    except (OSError, ValueError, TypeError, AttributeError) as error:
        raise ValueError(f"Could not read {path}: {error}")


def save(path):
    """Write a temporary file first so a crash cannot corrupt data."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    data = {key: [i.to_dict() for i in cls.all] for key, cls in TYPES.items()}
    temp.write_text(json.dumps(data, indent=2))
    temp.replace(path)
