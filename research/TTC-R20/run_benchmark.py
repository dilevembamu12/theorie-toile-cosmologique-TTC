import json
from ttc_calibration import run
print(json.dumps(run(),indent=2,allow_nan=False))
