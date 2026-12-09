"""A06.E: synthetic context namespace and holdout reuse guard.
Trusted in-process prototype; no production isolation or external cache."""
import hashlib,hmac,sqlite3
from contextbench_secure_evaluator import canonical,mac,require,ident,strict
from contextbench_mission_provenance import hexhash
FIELDS={"tenant","project","campaign","mission","partition","commit","contract","snapshot"}
PARTITIONS={"development","calibration","evaluation"}
MAX_BLOB=1048576
def sha(raw):return hashlib.sha256(raw).hexdigest()
def scope(s):
    require(type(s) is dict and set(s)==FIELDS,"scope schema")
    for k in ("tenant","project","campaign","mission"):ident(s[k])
    require(s["mission"].startswith("synthetic-"),"synthetic only")
    require(s["partition"] in PARTITIONS,"partition")
    require(hexhash(s["commit"],40) and hexhash(s["contract"]) and hexhash(s["snapshot"]),"version binding")
    return dict(s)
def namespace(s):return sha(canonical(scope(s)))
def path_ok(path):
    strict(canonical({"mission_id":"synthetic-path","paths":[path]}))
def manifest(s,blobs):
    scope(s);require(type(blobs) is dict and 0<len(blobs)<=1000,"blob roster")
    entries={}
    for p,raw in blobs.items():
        path_ok(p);require(type(raw) is bytes and len(raw)<=MAX_BLOB,"blob bytes")
        entries[p]=sha(raw)
    return {"scope":scope(s),"entries":entries}
class ContextStore:
    def __init__(self,key):
        mac(key,{"init":True});self.key=key;self.data={}
    def mount(self,s,m,signature,blobs):
        require(type(m) is dict and set(m)=={"scope","entries"},"manifest")
        require(type(signature) is str and hmac.compare_digest(mac(self.key,{"action":"mount","manifest":m}),signature),"mount signature")
        require(scope(s)==m["scope"] and manifest(s,blobs)==m,"mount binding")
        n=namespace(s);require(n not in self.data,"already mounted")
        self.data[n]=(dict(m["entries"]),dict(blobs))
    def get(self,authorized_scope,requested_scope,path):
        require(scope(authorized_scope)==scope(requested_scope),"scope mismatch")
        path_ok(path);n=namespace(requested_scope)
        require(n in self.data,"unmounted scope")
        entries,blobs=self.data[n];require(path in entries and path in blobs,"not admitted")
        raw=blobs[path];require(sha(raw)==entries[path],"blob changed")
        return raw
def connect(path):
    db=sqlite3.connect(path,timeout=10)
    db.executescript("""CREATE TABLE IF NOT EXISTS allocation(
      fingerprint TEXT PRIMARY KEY, partition TEXT NOT NULL, campaign TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS holdout(campaign TEXT PRIMARY KEY, released INTEGER NOT NULL DEFAULT 0);
      CREATE TRIGGER IF NOT EXISTS allocation_no_update BEFORE UPDATE ON allocation BEGIN SELECT RAISE(ABORT,'immutable allocation'); END;
      CREATE TRIGGER IF NOT EXISTS allocation_no_delete BEFORE DELETE ON allocation BEGIN SELECT RAISE(ABORT,'immutable allocation'); END;""")
    return db
def allocate(db,campaign,partition,fingerprints):
    ident(campaign);require(partition in PARTITIONS,"partition")
    require(type(fingerprints) is list and bool(fingerprints) and all(hexhash(x) for x in fingerprints) and len(set(fingerprints))==len(fingerprints),"fingerprints")
    with db:
        db.execute("BEGIN IMMEDIATE")
        if partition=="evaluation":
            require(db.execute("SELECT 1 FROM holdout WHERE campaign=?",(campaign,)).fetchone() is None,"holdout already allocated")
            db.execute("INSERT INTO holdout(campaign) VALUES (?)",(campaign,))
        for x in fingerprints:
            prior=db.execute("SELECT partition,campaign FROM allocation WHERE fingerprint=?",(x,)).fetchone()
            if prior:
                require(partition!="evaluation" and prior==(partition,campaign),"cross partition or campaign reuse")
            else:db.execute("INSERT INTO allocation VALUES (?,?,?)",(x,partition,campaign))
def release_once(db,campaign):
    ident(campaign)
    with db:
        db.execute("BEGIN IMMEDIATE")
        require(db.execute("UPDATE holdout SET released=1 WHERE campaign=? AND released=0",(campaign,)).rowcount==1,"holdout unavailable")
def fingerprint(task_sha,snapshot_sha):
    require(hexhash(task_sha) and hexhash(snapshot_sha),"fingerprint inputs")
    return sha(canonical([task_sha,snapshot_sha]))
