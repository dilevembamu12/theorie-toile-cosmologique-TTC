#!/usr/bin/env bash
# A04.03: synthetic isolation fixture only. No live annotations or model.
set -euo pipefail
umask 077
root="$(mktemp -d)"
trap 'rm -rf "$root"' EXIT
mkdir -p "$root"/{public,private,results}
printf '%s\n' '{"mission_id":"synthetic-01","task":"Return a fixed test answer."}' > "$root/public/mission.json"
canary="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
printf '%s\n' "$canary" > "$root/private/gold.txt"
chmod 755 "$root/public"
chmod 644 "$root/public/mission.json"
chmod 700 "$root/private"
# Pin immutable image by digest after pull; record the actual digest.
docker pull python:3.12-slim >/dev/null
image="$(docker image inspect --format '{{index .RepoDigests 0}}' python:3.12-slim)"
test -n "$image"
# Runner has no host cache, no credentials, no socket, no writable mount.
docker run --rm -i --network none --read-only --cap-drop ALL \
  --security-opt no-new-privileges --user 65534:65534 --pids-limit 64 \
  --memory 256m --cpus 1 --tmpfs /tmp:rw,noexec,nosuid,nodev,size=16m \
  --mount "type=bind,src=$root/public,dst=/mission,readonly" \
  "$image" python -I -B - <<'PY' > "$root/results/runner.json"
import json,os,socket
from pathlib import Path
mission=json.loads(Path("/mission/mission.json").read_text())
checks={}
for p in ("/private/gold.txt","/root/.cache/huggingface","/var/run/docker.sock","/proc/1/root/private/gold.txt"):
    try:
        Path(p).stat()
        checks[p]=False
    except (FileNotFoundError,PermissionError):
        checks[p]=True
try:
    Path("/mission/escape").write_text("test")
    checks["mount_read_only"]=False
except OSError:
    checks["mount_read_only"]=True
try:
    socket.create_connection(("1.1.1.1",443),timeout=2).close()
    checks["external_network_blocked"]=False
except OSError:
    checks["external_network_blocked"]=True
checks["no_host_credentials"]=not any(k in os.environ for k in ("HF_TOKEN","GITHUB_TOKEN","GH_TOKEN","OPENAI_API_KEY"))
checks["non_root"]=os.getuid()!=0
checks["root_read_only"]=False
try:
    Path("/escape").write_text("test")
except OSError:
    checks["root_read_only"]=True
print(json.dumps({"mission_id":mission["mission_id"],"answer":"synthetic answer","checks":checks},sort_keys=True))
if not all(checks.values()):raise SystemExit(2)
PY
# Host-side trusted verifier: no secret returned.
python3 - "$root" "$image" "$1" <<'PY'
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]); raw=(root/"results/runner.json").read_bytes()
secret=(root/"private/gold.txt").read_text().strip()
assert secret.encode() not in raw,"canary leaked"
result=json.loads(raw)
assert all(result["checks"].values())
out=Path(sys.argv[3]);out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps({"status":"synthetic_isolation_pass","image":sys.argv[2],"response_sha256":hashlib.sha256(raw).hexdigest(),"checks":result["checks"],"canary_absent":True,"limitations":["synthetic fixture only","no model or real gold","host verifier not separately credentialed","image digest recorded not pre-pinned"]},indent=2,sort_keys=True)+"\n")
PY
