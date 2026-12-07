"""Reproduce evidence bundle AX-RF-000002."""
import json
from pathlib import Path
d = Path(__file__).parent
print(json.dumps(json.loads((d / "evidence.json").read_text()), indent=2))
