"""A06.C synthetic-only sealed evaluator. Explicit checks survive python -O.
HMAC demonstrates role-bound authentication, not production identity or key custody.
All secret operations must run inside a trusted evaluator service, never the agent."""
import hashlib,hmac,json,re,sqlite3,unicodedata
from contextbench_synthetic_evaluator import validate
MAX_BYTES=524288

def require(ok,message):
    if not ok:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def ident(v):
    require(type(v) is str and re.fullmatch(r"[a-z0-9-]{1,64}",v) is not None,"identity")
    return v

def strict(raw):
    require(type(raw) is bytes and 0<len(raw)<=MAX_BYTES,"response size/type")
    try:
        raw.decode("utf-8",errors="strict")
        d=validate(raw)
    except (UnicodeError,RecursionError,ValueError,TypeError) as e:
        raise ValueError("invalid submission") from None
    for p in d["paths"]:
        require(unicodedata.normalize("NFC",p)==p and all(unicodedata.category(c)[0]!="C" for c in p),"noncanonical path")
        require(not re.match(r"^[A-Za-z]:",p),"drive path")
    return d

def mac(key,payload):
    require(type(key) is bytes and len(key)>=32,"key length")
    return hmac.new(key,canonical(payload),hashlib.sha256).hexdigest()

def connect(path):
    db=sqlite3.connect(path,timeout=10)
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS campaign(id TEXT PRIMARY KEY, state TEXT NOT NULL CHECK(state IN ('open','sealed','released')), manifest TEXT NOT NULL, seal TEXT);
    CREATE TABLE IF NOT EXISTS roster(campaign TEXT, arm TEXT, mission TEXT, PRIMARY KEY(campaign,arm,mission), FOREIGN KEY(campaign) REFERENCES campaign(id));
    CREATE TABLE IF NOT EXISTS receipt(campaign TEXT, arm TEXT, mission TEXT, raw BLOB NOT NULL, digest TEXT NOT NULL, signature TEXT NOT NULL, PRIMARY KEY(campaign,arm,mission), FOREIGN KEY(campaign,arm,mission) REFERENCES roster(campaign,arm,mission));
    CREATE TRIGGER IF NOT EXISTS receipt_no_update BEFORE UPDATE ON receipt BEGIN SELECT RAISE(ABORT,'immutable receipt'); END;
    CREATE TRIGGER IF NOT EXISTS receipt_no_delete BEFORE DELETE ON receipt BEGIN SELECT RAISE(ABORT,'immutable receipt'); END;
    """)
    return db

def manifest_for(campaign,arms,missions,allowed,refs):
    ident(campaign)
    require(type(arms) is list and type(missions) is list and len(arms)>0 and len(missions)>=5,"roster")
    for a in arms:ident(a)
    for m in missions:ident(m);require(m.startswith("synthetic-"),"synthetic only")
    require(len(set(arms))==len(arms) and len(set(missions))==len(missions),"duplicate roster")
    require(set(allowed)==set(missions)==set(refs),"mission roster")
    out={}
    for m in missions:
        paths=allowed[m]
        require(type(paths) is list and bool(paths),"allowlist")
        strict(canonical({"mission_id":m,"paths":paths}))
        g=strict(refs[m]);require(g["mission_id"]==m and bool(g["paths"]) and set(g["paths"])<=set(paths),"reference")
        out[m]={"allowed":sorted(paths),"ref_sha256":sha(refs[m])}
    return {"campaign":campaign,"arms":sorted(arms),"missions":out}

class Evaluator:
    def __init__(self,db,operator_key,arm_keys):
        self.db=db;self.op=operator_key;self.keys=dict(arm_keys)
        mac(self.op,{"init":True})
        for a,k in self.keys.items():ident(a);mac(k,{"init":True})
        require(len(set([self.op,*self.keys.values()]))==len(self.keys)+1,"role keys must differ")
    def auth(self,key,payload,signature):
        require(type(signature) is str and hmac.compare_digest(mac(key,payload),signature),"authentication")
    def create(self,manifest,signature):
        self.auth(self.op,{"action":"create","manifest":manifest},signature)
        c=manifest["campaign"];ident(c)
        require(set(manifest["arms"])<=set(self.keys),"unregistered arm")
        require(len(manifest["missions"])>=5,"small cohort")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self.db.execute("INSERT INTO campaign VALUES (?,'open',?,NULL)",(c,canonical(manifest).decode()))
            self.db.executemany("INSERT INTO roster VALUES (?,?,?)",[(c,a,m) for a in manifest["arms"] for m in manifest["missions"]])
    def state(self,c):
        row=self.db.execute("SELECT state,manifest,seal FROM campaign WHERE id=?",(c,)).fetchone()
        require(row is not None,"unknown campaign")
        return row[0],json.loads(row[1]),row[2]
    def submit(self,c,a,raw,signature):
        ident(c);ident(a);d=strict(raw);m=d["mission_id"];digest=sha(raw)
        require(a in self.keys,"unknown arm")
        payload={"action":"submit","campaign":c,"arm":a,"mission":m,"sha256":digest}
        self.auth(self.keys[a],payload,signature)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            state,manifest,_=self.state(c)
            require(state=="open" and a in manifest["arms"] and m in manifest["missions"],"not admitted")
            require(set(d["paths"])<=set(manifest["missions"][m]["allowed"]),"unknown path")
            receipt=mac(self.op,{"action":"receipt","campaign":c,"arm":a,"mission":m,"sha256":digest})
            try:self.db.execute("INSERT INTO receipt VALUES (?,?,?,?,?,?)",(c,a,m,raw,digest,receipt))
            except sqlite3.IntegrityError:raise ValueError("duplicate submission") from None
        return {"status":"accepted","sha256":digest}
    def receipts(self,c,manifest):
        rows=self.db.execute("SELECT arm,mission,raw,digest,signature FROM receipt WHERE campaign=? ORDER BY arm,mission",(c,)).fetchall()
        require({(a,m) for a,m,*_ in rows}=={(a,m) for a in manifest["arms"] for m in manifest["missions"]},"incomplete roster")
        for a,m,raw,d,s in rows:
            require(sha(raw)==d,"receipt bytes changed")
            self.auth(self.op,{"action":"receipt","campaign":c,"arm":a,"mission":m,"sha256":d},s)
            p=strict(raw);require(p["mission_id"]==m and set(p["paths"])<=set(manifest["missions"][m]["allowed"]),"receipt invalid")
        return rows
    def seal(self,c,signature):
        self.auth(self.op,{"action":"seal","campaign":c},signature)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            state,manifest,_=self.state(c);require(state=="open","not open")
            rows=self.receipts(c,manifest)
            digest=sha(canonical([[a,m,d,s] for a,m,_,d,s in rows]))
            proof=mac(self.op,{"action":"sealed","campaign":c,"manifest_sha256":sha(canonical(manifest)),"receipts_sha256":digest})
            self.db.execute("UPDATE campaign SET state='sealed',seal=? WHERE id=?",(proof,c))
    def release(self,c,refs,signature):
        self.auth(self.op,{"action":"release","campaign":c},signature)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            state,manifest,proof=self.state(c);require(state=="sealed","not sealed")
            rows=self.receipts(c,manifest)
            digest=sha(canonical([[a,m,d,s] for a,m,_,d,s in rows]))
            self.auth(self.op,{"action":"sealed","campaign":c,"manifest_sha256":sha(canonical(manifest)),"receipts_sha256":digest},proof)
            require(set(refs)==set(manifest["missions"]),"reference roster")
            gold={}
            for m,raw in refs.items():
                require(sha(raw)==manifest["missions"][m]["ref_sha256"],"reference changed")
                p=strict(raw);require(p["mission_id"]==m and bool(p["paths"]),"reference invalid")
                gold[m]=set(p["paths"])
            scores={a:[] for a in manifest["arms"]}
            for a,m,raw,_,_ in rows:
                x=set(strict(raw)["paths"]);y=gold[m];tp=len(x&y)
                scores[a].append((tp/len(x) if x else 0.,tp/len(y),2*tp/(len(x)+len(y))))
            out={"status":"synthetic_aggregate_only","campaign":c,"arms":{a:{"count":len(s),**{k:sum(v[i] for v in s)/len(s) for i,k in enumerate(("precision","recall","f1"))}} for a,s in scores.items()}}
            self.db.execute("UPDATE campaign SET state='released' WHERE id=?",(c,))
        return out
