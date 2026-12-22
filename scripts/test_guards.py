"""One check for both security hooks: protected-path guard and pre-push remote gate. Run: python3 scripts/test_guards.py"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --- protected-path guard, with a throwaway HOME so the real config is untouched
home = Path(tempfile.mkdtemp())
secret = home / "secret.txt"
secret.write_text("x")
(home / ".config" / "vault-template").mkdir(parents=True)
(home / ".config" / "vault-template" / "protected_paths.txt").write_text(f"{secret}\n")


def guard(tool, cwd=ROOT, **inp):
    r = subprocess.run([sys.executable, ROOT / "scripts" / "protected-path-guard.py"], cwd=ROOT, env={**os.environ, "HOME": str(home)},
                       input=json.dumps({"tool_name": tool, "cwd": str(cwd), "tool_input": inp}), capture_output=True, text=True)
    return "deny" in r.stdout or r.returncode == 2


for tool, kw in (("Read", dict(file_path=str(secret))),
                 ("Read", dict(file_path="secret.txt", cwd=home)),        # relative path
                 ("Read", dict(file_path="~/secret.txt")),                # tilde
                 ("Grep", dict(pattern="x", cwd=home)),                   # no path means the cwd, which holds the file
                 ("Glob", dict(pattern="*", path=str(home))),
                 ("Glob", dict(pattern=f"{home}/*")),
                 ("Bash", dict(command=f"cat {secret}")),
                 ("Bash", dict(command=f"grep . {secret}")),             # not a "dump" command, still refused
                 ("Bash", dict(command=f"sed p {secret}")),
                 ("Bash", dict(command="cat ~/secret.txt")),
                 ("Bash", dict(command="cat $HOME/secret.txt"))):
    assert guard(tool, **kw), (tool, kw)
for tool, kw in (("Read", dict(file_path=str(ROOT / "README.md"))), ("Grep", dict(pattern="x")), ("Glob", dict(pattern="*.md")),
                 ("Bash", dict(command="ls"))):
    assert not guard(tool, **kw), (tool, kw)

# --- pre-push: public hosts blocked, local paths and private addresses pass
def push(url):
    return subprocess.run([ROOT / ".githooks" / "pre-push", "origin", url], cwd=ROOT, capture_output=True).returncode


assert push("https://github.com/x/y.git") != 0
assert push("git@gitlab.com:x/y.git") != 0
assert push("https://GitHub.com/x/y.git") != 0
assert push("/srv/git/vault.git") == 0
assert push("ssh://git@192.168.1.5/vault.git") == 0
assert push("nas01:repos/vault.git") != 0     # unknown host, only passes when listed in .claude-git-remote-allowlist
print("ok")
