"""Read members of a remote zip archive through HTTP range requests, without downloading the whole archive."""
import io
import json
import sys
import urllib.request
import zipfile

URL = "https://people.cs.pitt.edu/~nineil/gaze_proj/data/shoes_faces_data.zip"


class RangeFile(io.RawIOBase):
    def __init__(self, url):
        self.url = url
        self.pos = 0
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=60) as r:
            self.size = int(r.headers["Content-Length"])

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        if whence == 0:
            self.pos = offset
        elif whence == 1:
            self.pos += offset
        else:
            self.pos = self.size + offset
        return self.pos

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b""
        end = min(self.pos + n, self.size) - 1
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{end}"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        self.pos += len(data)
        return data

    def readinto(self, b):
        data = self.read(len(b))
        b[: len(data)] = data
        return len(data)


def open_remote(url=URL):
    return zipfile.ZipFile(io.BufferedReader(RangeFile(url), buffer_size=1 << 20))


if __name__ == "__main__":
    z = open_remote()
    rows = [{"name": i.filename, "size": i.file_size, "compressed": i.compress_size, "crc": i.CRC} for i in z.infolist()]
    json.dump({"url": URL, "archive_bytes": z.fp.raw.size if hasattr(z.fp, "raw") else None, "members": rows}, sys.stdout, indent=0)
