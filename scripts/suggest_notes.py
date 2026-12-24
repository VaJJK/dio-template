#!/usr/bin/env python3
"""UserPromptSubmit hook: tell the agent which notes already exist for the prompt (file name and last change only, ADR 0008).

Default: BM25 word search. With DIO_HYBRID=1: BM25 over character 5-grams fused by rank with local embeddings
(Ollama, model below); if Ollama does not answer, the hook falls back to the word search.
At most 3 notes, each once per session, otherwise silent. `--warm` fills the embedding cache, `--test` runs a self-check,
any other argument is treated as a query.
"""
import hashlib, json, math, os, re, subprocess, sys, time, urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEEN = Path.home() / ".cache/vault-template-hints"
SKIP = ("docs/", "Templates/", "scripts/", "_", "CLAUDE.md", "README.md", "Home.md")

# ponytail: hand list of chat filler (German and English), extend when a hint fires on nothing
STOP = set("""aber alle allem also anderes andere auch bei bin bis bist dann das dass dein deine dem den der des die
dies diese doch du durch ein eine einem einen einer es etwas für ganz gar geht gibt habe haben hast hat hatte hatten
ich ihr im in ist jetzt kann kannst kein keine kurz mach machen mal man mehr mein meine mich mir mit muss nach nicht
noch nur oder ohne okay schon sehr sein sich sie sind soll sollte über um und uns unter viel vom von vor war warum
was weiter welche welcher welches wenn wer werden wie wieder wir wird wirst wo wurde zu zum zur
the and for with this that what how are was were you your can could should would will from have has had not but
about into out use using which when where who why does did""".split())


def tokens(s):
    # ponytail: 7-char prefix instead of a stemmer
    return [w[:7] for w in re.findall(r"[a-zäöüß0-9]+", s.lower()) if len(w) > 2 and w not in STOP]


def rank(query, docs, k=3):
    """Best notes that share at least two different words with the query."""
    tf = {p: Counter(tokens(p + "\n" + t)) for p, t in docs.items()}
    n, avg = len(tf), sum(sum(c.values()) for c in tf.values()) / max(len(tf), 1)
    df = Counter(w for c in tf.values() for w in c)
    words = set(tokens(query))
    score = {p: sum(math.log(1 + (n - df[w] + .5) / (df[w] + .5)) * c[w] * 2.2
                    / (c[w] + 1.2 * (.25 + .75 * sum(c.values()) / avg)) for w in words if c[w])
             for p, c in tf.items() if sum(w in c for w in words) >= 2}
    return sorted(score, key=lambda p: (-score[p], p))[:k]


# ---------- hybrid ranking, only with DIO_HYBRID=1 (ADR 0008) ----------
EMB = Path.home() / ".cache/vault-template/hook_emb.json"
MODEL = "qwen3-embedding:0.6b"
# ponytail: TAU is the top fusion score below which the hook stays silent. It was set on one private vault
# (40 notes) and does not transfer to other collections, so re-set it on yours. Two lists agreeing on rank 1 give 0.0328.
TAU = 0.031498


def grams(t):
    return [w[i:i + 5] for w in re.findall(r"[a-zäöüß0-9]+", t.lower()) if len(w) > 2 and w not in STOP for i in range(max(len(w) - 4, 1))]


def bm25_top(docs, query, k=10):
    tf = {p: Counter(grams(t)) for p, t in docs.items()}
    n, avg = len(tf), sum(sum(c.values()) for c in tf.values()) / max(len(tf), 1)
    df = Counter(w for c in tf.values() for w in c)
    score = {p: sum(math.log(1 + (n - df[w] + .5) / (df[w] + .5)) * c[w] * 2.2 / (c[w] + 1.2 * (.25 + .75 * sum(c.values()) / avg))
                    for w in set(grams(query)) if c[w]) for p, c in tf.items()}
    return sorted(((p, v) for p, v in score.items() if v > 0), key=lambda x: (-x[1], x[0]))[:k]


def chunks(path, text):
    """Heading sections with the file name as context, the unit that gets an embedding."""
    parts = re.split(r"(?m)^(?=#{1,3} )", re.sub(r"^---.*?---\s*", "", text, flags=re.S))
    return [f"{Path(path).stem}\n{x.strip()}" for x in parts if x.strip()]


def embed(texts, timeout):
    req = urllib.request.Request("http://127.0.0.1:11434/api/embed", json.dumps({"model": MODEL, "input": [t[:3000] for t in texts]}).encode(),
                                 {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))["embeddings"]


key = lambda c: hashlib.sha256(c.encode()).hexdigest()   # the cache holds hashes, never note text


def warm(docs):
    """Embed every chunk once, keep only chunks of current notes. Started in the background by the hook."""
    try:
        try:
            cache = json.loads(EMB.read_text()) if EMB.exists() else {}
        except ValueError:
            cache = {}   # corrupt file, rebuild
        texts = [c for p, t in docs.items() for c in chunks(p, t)]
        need = [c for c in dict.fromkeys(texts) if key(c) not in cache]
        for i in range(0, len(need), 16):
            cache.update(zip(map(key, need[i:i + 16]), embed(need[i:i + 16], 120)))
        if need or set(cache) != {key(c) for c in texts}:   # an unchanged cache is not rewritten
            EMB.parent.mkdir(parents=True, exist_ok=True)
            EMB.with_suffix(".tmp").write_text(json.dumps({key(c): cache[key(c)] for c in texts}))
            EMB.with_suffix(".tmp").replace(EMB)   # atomic, the hook may read while this runs
    finally:
        EMB.with_suffix(".lock").unlink(missing_ok=True)


def rrf(lists, k=60):
    out = Counter()
    for lst in lists:
        for r, (p, _) in enumerate(lst):
            out[p] += 1 / (k + r + 1)
    return sorted(out.items(), key=lambda x: (-x[1], x[0]))


def rank_hybrid(query, docs, k=3):
    """Top notes by fusion of BM25 (5-grams, file name x5) and chunk embeddings. Raises when Ollama or the cache fail, suggest() falls back."""
    cache = json.loads(EMB.read_text()) if EMB.exists() else {}
    qv = embed([f"Instruct: Given a question, retrieve the note that answers it\nQuery: {query}"], 3)[0]
    cos = lambda a, b: sum(x * y for x, y in zip(a, b)) / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))
    best, missing = {}, False
    for p, t in docs.items():
        for c in chunks(p, t):
            if key(c) in cache:
                best[p] = max(best.get(p, -1), cos(qv, cache[key(c)]))
            else:
                missing = True
    if missing:
        EMB.parent.mkdir(parents=True, exist_ok=True)
        lock = EMB.with_suffix(".lock")
        if lock.exists() and time.time() - lock.stat().st_mtime > 600:
            lock.unlink(missing_ok=True)   # a warm run that died
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))   # atomic: one warm run at a time
            subprocess.Popen([sys.executable, __file__, "--warm"], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileExistsError:
            pass
        if not best:
            raise RuntimeError("no embeddings yet")   # first run: word search until warm is done
    emb = sorted(best.items(), key=lambda x: (-x[1], x[0]))[:10]
    bm = {p: (p + "\n") * 5 + t for p, t in docs.items()}
    fused = rrf([bm25_top(bm, query), emb])
    return [p for p, _ in fused[:k]] if fused and fused[0][1] >= TAU else []


def protected():
    """Resolved paths from the guard's deny list, the hook must not leak them either."""
    f = Path.home() / ".config/vault-template/protected_paths.txt"
    lines = f.read_text().splitlines() if f.exists() else []
    return [Path(l.strip()).expanduser().resolve() for l in lines if l.strip() and not l.startswith("#")]


def notes():
    # ponytail: reads every note per prompt, add a cache when this takes noticeably long
    out, deny = {}, protected()
    for f in ROOT.rglob("*.md"):
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith(SKIP) or any(x.startswith(".") or x == "node_modules" for x in f.relative_to(ROOT).parts) or f.name.endswith("MOC.md"):
            continue
        if any(f.resolve().is_relative_to(d) for d in deny):
            continue
        out[rel] = f.read_text(errors="ignore")
    return out


def changed(rel):
    """Last commit date, or the file time if the file has uncommitted changes."""
    def git(*a):
        return subprocess.run(["git", "-C", str(ROOT), *a, "--", rel], capture_output=True, text=True).stdout.strip()
    commit = "" if git("status", "--porcelain") else git("log", "-1", "--format=%cs")
    return commit or date.fromtimestamp((ROOT / rel).stat().st_mtime).isoformat()


def suggest(query, session=""):
    log = SEEN / re.sub(r"\W", "", session) if session else None
    seen = set(log.read_text().splitlines()) if log and log.exists() else set()
    docs = notes()
    hybrid = None
    if os.environ.get("DIO_HYBRID") == "1":
        try:
            hybrid = rank_hybrid(query, docs)
        except Exception:   # Ollama down, cache missing or half written: the hint must still come, by word search
            hybrid = None
    new = [p for p in (rank(query, docs) if hybrid is None else hybrid) if p not in seen]
    if not new:
        return ""
    if log:
        SEEN.mkdir(parents=True, exist_ok=True)
        log.write_text("\n".join(sorted(seen | set(new))) + "\n")
    how = "word search" if hybrid is None else "word and meaning search"
    return (f"Look, this already exists ({how}, check how current it is when you open it):\n"
            + "\n".join(f"- {p} (last changed {changed(p)})" for p in new))


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        import tempfile
        d = {"a.md": "Bonferroni threshold Wilcoxon", "b.md": "Soup recipe", "c.md": "Wilcoxon", "d.md": "x"}
        assert rank("which bonferroni threshold", d) == ["a.md"]
        assert rank("only bonferroni", d) == []
        assert bm25_top(d, "bonferroni threshold")[0][0] == "a.md"
        assert rrf([[("a", 1), ("b", 1)], [("b", 1), ("a", 1)]])[0][0] == "a"          # tie goes to the sorted name
        assert rrf([[("a", 1)], [("a", 1)]])[0][1] >= TAU > rrf([[("a", 1)], [("b", 1)]])[0][1]  # both lists agreeing passes, one list alone is silent
        # the toggle: no hybrid unless DIO_HYBRID=1, and a failing Ollama must not lose the hint
        notes, changed, calls = (lambda: d), (lambda p: "2026-01-01"), []
        def fake_embed(texts, timeout):
            calls.append(1)
            return [[1.0, 0.0] for _ in texts]
        embed, EMB = fake_embed, Path(tempfile.mkdtemp()) / "emb.json"
        os.environ.pop("DIO_HYBRID", None)
        assert "word search" in suggest("which bonferroni threshold") and not calls          # off: Ollama is never asked
        os.environ["DIO_HYBRID"] = "1"
        embed = lambda texts, timeout: (_ for _ in ()).throw(OSError("ollama down"))
        assert "(word search," in suggest("which bonferroni threshold")                       # on, Ollama down: falls back
        embed = fake_embed
        EMB.write_text(json.dumps({key(c): [1.0, 0.0] if p == "a.md" else [0.0, 1.0] for p, t in d.items() for c in chunks(p, t)}))
        out = suggest("which bonferroni threshold")
        assert "word and meaning search" in out and out.splitlines()[1].startswith("- a.md")   # on, cache full: hybrid answers, best note first
        assert suggest("nothing matches here") == ""                                          # one list alone stays silent
        print("ok")
    elif sys.argv[1:] == ["--warm"]:
        warm(notes())
    elif sys.argv[1:]:
        print(suggest(" ".join(sys.argv[1:])))
    else:
        try:
            event = json.load(sys.stdin)
            prompt = str(event.get("prompt") or "").strip()
            session = str(event.get("session_id") or "")
        except (ValueError, AttributeError):
            sys.exit(0)  # broken hook input must never disturb the prompt
        if len(prompt) >= 15 and not prompt.startswith(("<", "/")):
            try:
                out = suggest(prompt, session)
                if out:
                    print(out)
            except Exception:
                sys.exit(0)  # a hint is optional, the prompt is not
