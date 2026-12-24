"""Get the source of a release into the folder `code`. Says nothing about it but whether it worked."""
import io
import json
import os
import sys
import urllib.request
import zipfile
from pathlib import Path

API = "https://api.github.com"


def get(path):
    r = urllib.request.Request(API + path, headers={"Authorization": "Bearer " + os.environ["SOURCE_TOKEN"]})
    with urllib.request.urlopen(r, timeout=120) as f:
        return f.read()


def main():
    ref = json.loads(Path(sys.argv[1]).read_text("utf-8"))["ref"]
    for repo in json.loads(get("/user/repos?per_page=100")):
        if not repo["private"]:
            continue
        print("::add-mask::" + repo["full_name"], "::add-mask::" + repo["name"], sep="\n")
        try:
            data = get(f"/repos/{repo['full_name']}/zipball/{ref}")
        except OSError:
            continue
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for i in z.infolist():
                rel = i.filename.split("/", 1)[1]
                if rel and not i.is_dir():
                    to = Path("code", *rel.split("/"))
                    to.parent.mkdir(parents=True, exist_ok=True)
                    to.write_bytes(z.read(i))
        return 0
    return 1


try:
    code = main()
except Exception as e:                      # its text may name what must not be named
    print(type(e).__name__, getattr(e, "code", ""))
    code = 1
print("source:", "failed" if code else "ok")
sys.exit(code)
