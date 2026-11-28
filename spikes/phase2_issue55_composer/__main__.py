"""Print deterministic offline evidence; write no artifacts and call no services."""

import json

from .adapter import run

print(json.dumps(run(), indent=2))
