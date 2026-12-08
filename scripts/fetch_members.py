"""Fetch selected members of the remote gaze archive into private/data/raw/ by range request; zipfile checks each CRC."""
import concurrent.futures as cf
import json
import os
import sys

from remote_zip import open_remote

OUT = os.path.join(os.path.dirname(__file__), "..", "private", "data", "raw")


def fetch(names):
    z = open_remote()
    done = []
    for n in names:
        dest = os.path.join(OUT, n.replace("shoes_faces_data/", "").replace("/", "_"))
        if not os.path.exists(dest):
            data = z.read(n)
            with open(dest + ".part", "wb") as f:
                f.write(data)
            os.replace(dest + ".part", dest)
        done.append(dest)
    return done


if __name__ == "__main__":
    prefix = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    idx = json.load(open(os.path.join(OUT, "..", "zip_index.json")))
    names = [m["name"] for m in idx["members"] if m["name"].startswith(prefix) and m["name"].endswith(".mat")]
    chunks = [names[i::8] for i in range(8)]
    with cf.ThreadPoolExecutor(8) as ex:
        n = sum(len(r) for r in ex.map(fetch, chunks))
    print(f"fetched {n} of {len(names)} members under {prefix}")
