"""A04.05 synthetic trusted registrar: one submission per campaign/arm/mission.
SQLite is a transactional prototype, not immutable storage or an ACL boundary.
Only a trusted operator may open this database or invoke evaluation/release.
"""
import hashlib,json,re,sqlite3
from contextbench_synthetic_evaluator import validate,evaluate

def key(value):
    if type(value) is not str or not re.fullmatch(r"[a-z0-9-]{1,64}",value):
        raise ValueError("invalid key")
    return value

def connect(path):
    db=sqlite3.connect(path,timeout=10)
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS campaign(id TEXT PRIMARY KEY, state TEXT NOT NULL CHECK(state IN ('open','sealed','released')));
    CREATE TABLE IF NOT EXISTS roster(campaign TEXT, arm TEXT, mission TEXT, PRIMARY KEY(campaign,arm,mission), FOREIGN KEY(campaign) REFERENCES campaign(id));
    CREATE TABLE IF NOT EXISTS receipt(campaign TEXT, arm TEXT, mission TEXT, response BLOB NOT NULL, sha TEXT NOT NULL,
        PRIMARY KEY(campaign,arm,mission), FOREIGN KEY(campaign,arm,mission) REFERENCES roster(campaign,arm,mission));
    """)
    return db

def create(db,campaign,arms,missions):
    key(campaign)
    arms=list(arms);missions=list(missions)
    if not arms or len(set(arms))!=len(arms) or len(set(missions))!=len(missions) or len(missions)<5:
        raise ValueError("invalid roster")
    for a in arms:key(a)
    for m in missions:
        key(m)
        if not m.startswith("synthetic-"):raise ValueError("synthetic only")
    with db:
        db.execute("INSERT INTO campaign VALUES (?,'open')",(campaign,))
        db.executemany("INSERT INTO roster VALUES (?,?,?)",[(campaign,a,m) for a in arms for m in missions])

def submit(db,campaign,arm,raw):
    key(campaign);key(arm)
    if type(raw) is not bytes or len(raw)>524288:raise ValueError("invalid response bytes")
    mission=validate(raw)["mission_id"]
    sha=hashlib.sha256(raw).hexdigest()
    with db:
        db.execute("BEGIN IMMEDIATE")
        state=db.execute("SELECT state FROM campaign WHERE id=?",(campaign,)).fetchone()
        if state!=("open",):raise PermissionError("campaign closed or unknown")
        if not db.execute("SELECT 1 FROM roster WHERE campaign=? AND arm=? AND mission=?",(campaign,arm,mission)).fetchone():
            raise PermissionError("not admitted")
        try:
            db.execute("INSERT INTO receipt VALUES (?,?,?,?,?)",(campaign,arm,mission,raw,sha))
        except sqlite3.IntegrityError:
            raise PermissionError("submission already recorded") from None
    return {"status":"accepted","sha256":sha}

def seal(db,campaign):
    key(campaign)
    with db:
        db.execute("BEGIN IMMEDIATE")
        n=db.execute("SELECT count(*) FROM roster WHERE campaign=?",(campaign,)).fetchone()[0]
        submitted=db.execute("SELECT count(*) FROM receipt WHERE campaign=?",(campaign,)).fetchone()[0]
        if not n or n!=submitted:raise PermissionError("incomplete campaign")
        if db.execute("UPDATE campaign SET state='sealed' WHERE id=? AND state='open'",(campaign,)).rowcount!=1:
            raise PermissionError("cannot seal")

def release(db,campaign,references):
    key(campaign)
    with db:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT state FROM campaign WHERE id=?",(campaign,)).fetchone()!=("sealed",):
            raise PermissionError("campaign not sealed or already released")
        rows=db.execute("SELECT arm,mission,response,sha FROM receipt WHERE campaign=? ORDER BY arm,mission",(campaign,)).fetchall()
        expected={r[1] for r in rows}
        if set(references)!=expected:raise ValueError("reference roster mismatch")
        by={}
        for arm,mission,raw,sha in rows:
            ref=references[mission]
            if validate(raw)["mission_id"]!=mission or validate(ref)["mission_id"]!=mission:
                raise ValueError("mission mismatch")
            score=evaluate(raw,sha,ref)
            by.setdefault(arm,[]).append(score)
        if not by or any(len(scores)<5 for scores in by.values()):raise ValueError("small cohort")
        result={"status":"synthetic_aggregate_only","campaign":campaign,"arms":{a:{"count":len(scores),**{k:sum(s[k] for s in scores)/len(scores) for k in ("precision","recall","f1")}} for a,scores in by.items()}}
        db.execute("UPDATE campaign SET state='released' WHERE id=?",(campaign,))
    return result
