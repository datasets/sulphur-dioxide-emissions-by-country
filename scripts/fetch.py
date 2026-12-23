"""Download the newest CEDS sulphur dioxide estimates into archive/.
    python3 scripts/fetch.py        (standard library only)

CEDS puts each release on Zenodo, often as a separate record, and links it from its GitHub README. This
looks at the record we know, searches Zenodo by title and reads the README's links, and takes the newest
release. It stops if the newest one has no zip in the form we expect. The release is a 60 MB zip of all gases, so only the SO2 files are read out of it, with
HTTP range requests. The country file and the world file by sector are kept whole; the file by country and
sector (15 MB) is cut to the years from 1970 and gzipped. sources.json records URLs, bytes, sha256 and date.
"""
import csv, datetime, gzip, hashlib, io, json, pathlib, re, time, urllib.request, zipfile

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
ZENODO = "https://zenodo.org/api/records"
KNOWN = f"{ZENODO}?q=conceptrecid:15059442&sort=mostrecent&size=1"
SEARCH = f"{ZENODO}?q=title:CEDS&sort=mostrecent&size=25"
README = "https://raw.githubusercontent.com/JGCRI/CEDS/master/README.md"
SECTORS_FROM = 1970


def get(url, first=None, last=None):
    headers = {"User-Agent": UA}
    if first is not None:
        headers["Range"] = f"bytes={first}-{last}"
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                body = r.read()
            if first is not None and len(body) != last - first + 1:
                raise ValueError(f"asked for bytes {first}-{last}, got {len(body)}")
            return body
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


class Remote(io.RawIOBase):
    """A file on the web, read piece by piece."""
    def __init__(self, url, size):
        self.url, self.size, self.pos = url, size, 0
    def readable(self):
        return True
    def seekable(self):
        return True
    def tell(self):
        return self.pos
    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos
    def readinto(self, buf):
        if self.pos >= self.size or not len(buf):
            return 0
        last = min(self.size, self.pos + len(buf)) - 1
        body = get(self.url, self.pos, last)
        buf[:len(body)] = body
        self.pos += len(body)
        return len(body)


# 1. Find the newest release: collect every candidate as (version, record), newest last.
def version_in(text):
    m = re.search(r"v[_ ]?(20\d\d)[_-](\d\d?)[_-](\d\d?)", text)
    return f"{m[1]}_{int(m[2]):02d}_{int(m[3]):02d}" if m else None

def zip_in(rec):
    return next(((m[1], f) for f in rec["files"] if (m := re.fullmatch(r"CEDS_v_(\d{4}_\d\d_\d\d)_aggregate\.zip", f["key"]))), None)

known = json.loads(get(KNOWN))["hits"]["hits"]
search = json.loads(get(SEARCH))["hits"]["hits"]
if not known or not search:
    raise SystemExit("fetch: Zenodo no longer lists the CEDS data release")
records = {str(r["id"]): r for r in known}
for r in search:  # country data only: not gridded files, checksums, aircraft fixes or other people's work
    title = r["metadata"]["title"]
    if zip_in(r) or (re.match(r"CEDS\W+v", title, re.I) and re.search(r"aggregate|emissions? data", title, re.I) and not re.search(r"gridded|checksum|aviation|aircraft", title, re.I)):
        records[str(r["id"])] = r
linked = [m[1] for line in get(README).decode().splitlines() if re.search(r"by country", line, re.I)
          for m in re.finditer(r"zenodo\.(?:org/records?/)?(\d+)", line)]
if not linked:
    raise SystemExit("fetch: the CEDS README no longer links any data by country; look for a new release by hand")
if linked[0] not in records:  # the README lists the newest release first
    records[linked[0]] = json.loads(get(f"{ZENODO}/{linked[0]}"))
dated = []
for rid, rec in records.items():
    v = (zip_in(rec) or [None])[0] or version_in(rec["metadata"]["title"])
    if not v:
        raise SystemExit(f"fetch: can't tell the version of Zenodo record {rid}, {rec['metadata']['title']!r}")
    dated.append((v, zip_in(rec) is not None, rid))
version, has_zip, rid = max(dated)
record = records[rid]
if not has_zip:
    raise SystemExit(f"fetch: the newest CEDS data, Zenodo record {rid} ({version}), has no CEDS_v_..._aggregate.zip; look at it by hand")
if not any("Hoesly" in c["name"] or "Smith, Steven" in c["name"] for c in record["metadata"]["creators"]):
    raise SystemExit(f"fetch: Zenodo record {rid} is not by the CEDS team")
if linked[0] != rid and zip_in(records[linked[0]]) is None:
    raise SystemExit(f"fetch: the README's newest link, Zenodo record {linked[0]}, has no aggregate zip; look at it by hand")
file = zip_in(record)[1]
print("candidates:", ", ".join(f"{v} ({r}{'' if z else ', no zip'})" for v, z, r in sorted(dated)))
licence = record["metadata"]["license"]["id"]
if licence != "cc-by-4.0":
    raise SystemExit(f"fetch: the licence is now {licence}")

# 2. Read the three SO2 files out of the zip.
url = file["links"]["self"]
z = zipfile.ZipFile(io.BufferedReader(Remote(url, file["size"]), 1 << 18))
def member(name):
    want = f"/{name}_v_{version}.csv"
    names = [n for n in z.namelist() if n.endswith(want) and not n.startswith("__MACOSX")]
    if len(names) != 1:
        raise SystemExit(f"fetch: {want} is in the zip {len(names)} times")
    return names[0], z.read(names[0])  # read() checks the CRC

country_name, country = member("SO2_CEDS_estimates_by_country")
world_name, world = member("SO2_CEDS_global_estimates_by_sector")
sector_name, sector = member("SO2_CEDS_estimates_by_country_sector")
rows = list(csv.reader(io.StringIO(sector.decode())))
start = rows[0].index(f"X{SECTORS_FROM}")
out = io.StringIO()
csv.writer(out, lineterminator="\n").writerows(r[:4] + r[start:] for r in rows)

# 3. Archive.
ARCHIVE.mkdir(exist_ok=True)
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "release": version.replace("_", "-"), "published": record["metadata"]["publication_date"],
        "record": f"https://zenodo.org/records/{rid}", "licence": licence, "zip": {"url": url, "bytes": file["size"], "checksum": file["checksum"]}, "files": []}
for name, inside, data in (("so2-by-country.csv", country_name, country), ("so2-world-by-sector.csv", world_name, world),
                           (f"so2-by-country-and-sector-from-{SECTORS_FROM}.csv.gz", sector_name, gzip.compress(out.getvalue().encode(), 9, mtime=0))):
    (ARCHIVE / name).write_bytes(data)
    print(f"{name}: {len(data)} bytes")
    meta["files"].append({"name": name, "fileInZip": inside, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
print(f"CEDS release {version}, Zenodo record {rid}")
