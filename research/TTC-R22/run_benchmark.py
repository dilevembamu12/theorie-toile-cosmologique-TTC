import json
from ttc_dynamics import run
print(json.dumps(run(),indent=2,allow_nan=False))
