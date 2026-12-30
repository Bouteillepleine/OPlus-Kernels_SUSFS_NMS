# Download Manifest Archives
import subprocess
import os, shutil, random
import time
import glob
import sys
from concurrent.futures import ThreadPoolExecutor
import requests

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../scripts")
sys.path.insert(0, SCRIPTS)
import source_trees

MAX_WORKERS = (os.cpu_count() or 2) * 4
NPROC = int(subprocess.check_output("nproc", shell=True).strip())
TARGET_REPO = os.environ["GITHUB_REPOSITORY"]
DEBUG = os.environ.get("DEBUG", "false").lower() == "true"

# Bounded direct-download fallback for toolchains. On a toolchain cache-miss,
# a SMALL build (few devices) may fetch the toolchain tarball straight from
# upstream instead of hard-failing; the full device matrix still requires the
# toolchain-cache mirror, so we never hit upstream with ~all jobs in parallel.
try:
    TOTAL_DEVICES = int(os.environ.get("OP_TOTAL_DEVICES", "0") or "0")
except ValueError:
    TOTAL_DEVICES = 0
DIRECT_TOOLCHAIN_MAX_DEVICES = 4
ALLOW_DIRECT_TOOLCHAIN = 0 < TOTAL_DEVICES <= DIRECT_TOOLCHAIN_MAX_DEVICES

aria_quiet_flags = "--quiet --summary-interval=0" if not DEBUG else ""

curl_headers = (
    "-H 'Accept: */*' "
    "-H 'Connection: keep-alive' "
    "--tcp-fastopen"
)

aria2_headers = (
    "--header='Accept: */*' "
    "--header='Connection: keep-alive' "
)

# --- toolchain-cache access ------------------------------------------
# The cache is a published prerelease so forks can read it; older repos may
# still hold it as a draft, which /releases/tags/<tag> does not resolve. List
# the releases, match on tag_name, then page that release's assets. Each asset is later fetched
# through the REST asset endpoint, which 302s to a short-lived signed URL
# needing no auth.
GH_TOKEN = os.environ.get("GITHUB_TOKEN", "")
_HDRS = {"Authorization": f"Bearer {GH_TOKEN}", "Accept": "application/vnd.github+json"}
_CACHE_TAG = "toolchain-cache"
_asset_ids = {}
_rel_ids = {}
_API_ATTEMPTS = 5

class _CacheApiFailure(Exception):
    pass

def _api_get(url, headers, params, what, allow_redirects=True):
    _delay = 2.0
    for _attempt in range(1, _API_ATTEMPTS + 1):
        try:
            _r = requests.get(
                url, headers=headers, params=params, timeout=30,
                allow_redirects=allow_redirects,
            )
        except requests.RequestException as _err:
            _why = f"{type(_err).__name__}: {_err}"
        else:
            if _r.status_code < 400:
                return _r
            _rate_limited = (
                _r.status_code == 429
                or (_r.status_code == 403 and (
                    _r.headers.get("x-ratelimit-remaining") == "0"
                    or "Retry-After" in _r.headers
                ))
            )
            if not _rate_limited and _r.status_code < 500:
                raise _CacheApiFailure(f"{what}: HTTP {_r.status_code}")
            _why = f"HTTP {_r.status_code}"
            try:
                _delay = max(_delay, float(_r.headers.get("Retry-After", 0)))
            except (TypeError, ValueError):
                pass
        if _attempt == _API_ATTEMPTS:
            raise _CacheApiFailure(f"{what}: {_why} (after {_API_ATTEMPTS} attempts)")
        _sleep = _delay + random.uniform(0, 1)
        print(f"::warning::{what}: {_why} - retrying in {_sleep:.1f}s ({_attempt}/{_API_ATTEMPTS - 1})")
        time.sleep(_sleep)
        _delay = min(_delay * 2, 30.0)

def _index_cache(repo, tag=_CACHE_TAG):
    _rel_id = None
    for _page in range(1, 11):
        _r = _api_get(
            f"https://api.github.com/repos/{repo}/releases",
            _HDRS, {"per_page": 100, "page": _page}, f"listing releases of {repo}",
        )
        _batch = _r.json()
        if not _batch:
            break
        _rel_id = next((_x["id"] for _x in _batch if _x.get("tag_name") == tag), None)
        if _rel_id or len(_batch) < 100:
            break
    if _rel_id is None:
        print(f"::warning::No '{tag}' release found in {repo}")
        return {}
    _rel_ids[(repo, tag)] = _rel_id
    _found = {}
    for _page in range(1, 21):
        _r = _api_get(
            f"https://api.github.com/repos/{repo}/releases/{_rel_id}/assets",
            _HDRS, {"per_page": 100, "page": _page}, f"paging {repo} {tag} assets",
        )
        _batch = _r.json()
        for _a in _batch:
            if _a.get("state", "uploaded") == "uploaded":
                _found[_a["name"]] = (repo, _a["id"])
        if len(_batch) < 100:
            break
    print(f"  [CACHE] {repo} {tag}: {len(_found)} asset(s) indexed")
    return _found

# A fork has no cache of its own: fall back to its source repo's published one.
try:
    _src = (_api_get(f"https://api.github.com/repos/{TARGET_REPO}", _HDRS, None, "reading repo").json().get("source") or {}).get("full_name")
    if _src and _src != TARGET_REPO:
        _asset_ids.update(_index_cache(_src))
except Exception as _e:
    print(f"::warning::Source repo toolchain-cache unavailable: {_e}")

try:
    _asset_ids.update(_index_cache(TARGET_REPO))
except Exception as _e:
    if ALLOW_DIRECT_TOOLCHAIN:
        print(f"::warning::Could not index toolchain-cache assets: {_e}")
        print(f"::warning::Small build ({TOTAL_DEVICES} device(s)) - falling back to direct upstream downloads")
    else:
        print(f"::error::[FATAL ERROR] Could not index toolchain-cache assets: {_e}")
        print("::error::[FATAL ERROR] API failure, NOT a missing toolchain. The cache is intact - re-run this job.")
        raise SystemExit(1)

def cache_url(filename):
    hit = _asset_ids.get(filename)
    if not hit:
        return None
    repo, aid = hit
    _r = _api_get(
        f"https://api.github.com/repos/{repo}/releases/assets/{aid}",
        {"Authorization": f"Bearer {GH_TOKEN}", "Accept": "application/octet-stream"},
        None, f"resolving {filename}", allow_redirects=False,
    )
    _loc = _r.headers.get("Location") if _r.status_code in (301, 302, 303, 307, 308) else None
    if _loc:
        return _loc
    raise _CacheApiFailure(f"resolving {filename}: HTTP {_r.status_code} without a signed URL")

# --- source-cache -----------------------------------------------------
# Projects pinned to a commit are mirrored as assets of an existing
# 'source-cache' release: aria2c pulls those in parallel streams, where
# upstream serves one. A miss fetches upstream; the save job mirrors it for the
# next build, this one can only read.
_SRC_TAG = "source-cache"
_SRC_REL = None
try:
    _asset_ids.update(_index_cache(TARGET_REPO, _SRC_TAG))
    _SRC_REL = _rel_ids.get((TARGET_REPO, _SRC_TAG))
except Exception as _e:
    print(f"::warning::{_SRC_TAG} unavailable, using upstream: {_e}")

class WrongSource(Exception):
    pass

# Unpack, and compare with the tree git has for the pinned commit at the same time.
def unpack(key, strip, archives, path, members=""):
    check = subprocess.Popen([sys.executable, "-I", os.path.join(SCRIPTS, "source_trees.py"), key, str(strip), *archives],
                             stdout=subprocess.PIPE, text=True)
    try:
        subprocess.run(f"cat {' '.join(archives)} | tar -I 'pigz -p {NPROC} -b 256' -x --record-size=1M --no-same-owner -C {path} --strip-components={strip} {members}", shell=True, check=True)
    except subprocess.CalledProcessError:
        check.kill()
        check.wait()
        raise
    said = check.communicate()[0].strip()
    if check.returncode:
        raise WrongSource(said or f"::error::{key} could not be compared with git")
    print(f"  {said}")

def _src_fetch(asset, work, path, key, strip):
    try:
        url = cache_url(asset)
        if not url:
            return False
        subprocess.run(f"aria2c -x16 -s16 -k1M -j16 --retry-wait=5 --max-tries=10 -d {work} --file-allocation=none {aria_quiet_flags} {aria2_headers} -o {asset} '{url}'", shell=True, check=True, capture_output=not DEBUG)
        unpack(key, strip, [os.path.join(work, asset)], path)
        return True
    except WrongSource:
        raise
    except Exception as e:
        print(f"::warning::{asset}: {_SRC_TAG} copy failed, using upstream: {e}")
        return False

# /dev/shm is half the RAM: fine on 16 GB runners, too small on 7 GB ones
# once clang and rust (~2.3 GB each) download side by side.
# Small private-repo runners have a ~3.5 GiB /dev/shm, and the root disk also takes
# the extracted tree. /mnt is a separate disk there, so archives go to whichever of
# /dev/shm, /mnt and RUNNER_TEMP has the most room; /dev/shm wins once it has 10 GiB.
def _pick_sync_root():
    spots = []
    if os.path.ismount("/mnt"):
        subprocess.run(f"sudo mkdir -p /mnt/kss && sudo chown $(id -u):$(id -g) /mnt/kss", shell=True)
    for d in ("/dev/shm", "/mnt/kss", os.environ.get("RUNNER_TEMP", "/tmp")):
        if os.path.isdir(d) and os.access(d, os.W_OK):
            spots.append((shutil.disk_usage(d).free, d))
            print(f"  scratch candidate {d}: {shutil.disk_usage(d).free >> 30} GiB free")
    shm = [f for f, d in spots if d == "/dev/shm"]
    if shm and shm[0] >= 10 << 30:
        return "/dev/shm"
    return max(spots)[1]
SYNC_ROOT = _pick_sync_root()
print(f"Sync scratch: {SYNC_ROOT} ({shutil.disk_usage(SYNC_ROOT).free >> 30} GiB free)")

print("::group::Download Manifest Archives")

def sync_project(task):
    name, path, url, strip, rev = (task[k] for k in ("name", "path", "url", "strip", "rev"))
    label, src_asset, key = task["label"], task["asset"] if _SRC_REL else None, f"{name}@{rev}"
    if path not in ["./", "."]:
        os.makedirs(path, exist_ok=True)
    
    start_time = time.time()
    MAX_ATTEMPTS = 3
    for attempt in range(1, MAX_ATTEMPTS + 1):
        shm_workspace = f"{SYNC_ROOT}/sync_{hash(name) % 1000000}"
        if os.path.exists(shm_workspace):
            shutil.rmtree(shm_workspace, ignore_errors=True)
        os.makedirs(shm_workspace, exist_ok=True)
        
        print(f"Syncing: {name} -> {path}")
        print(f"  [PENDING] {name}")
        try:
            if src_asset and _src_fetch(src_asset, shm_workspace, path, key, strip):
                print(f"Synced {name} from {_SRC_TAG} ({time.time() - start_time:.2f}s)")
                return True
            
            # clang and rust hold several versions: unpack only the one the config names,
            # from its slim mirror asset when there is one
            keep = source_trees.folder(task, {"c_compiler": os.environ.get("OP_C_COMPILER"), "rust_compiler": os.environ.get("OP_RUST_COMPILER")})
            members = f"--wildcards '*/{keep}/*'" if keep else ""
            if keep:
                key = f"{name}@{rev}/{keep}"
            note = f" {keep} only" if members else ""
            found_in_cache = False
            if label:
                base_filename = f"{label}-{rev}.tar.gz"
                slim = f"{label}-{rev}-{keep.replace('/', '_')}.tar.gz"
                if members and (cache_url(slim) or cache_url(f"{slim}.partaa")):
                    base_filename, note = slim, f" {keep} from slim"
                
                single_url = cache_url(base_filename)
                if single_url:
                    if DEBUG: print(f"  [CACHE] Downloading single file: {base_filename}")
                    aria_cmd = f"aria2c -x16 -s16 -k1M -j16 --retry-wait=5 --max-tries=10 -d {shm_workspace} --file-allocation=none {aria_quiet_flags} {aria2_headers} -o {base_filename} '{single_url}'"
                    subprocess.run(aria_cmd, shell=True, check=True, capture_output=not DEBUG)
                    found_in_cache = True
                else:
                    if DEBUG: print(f"  [CACHE] Single file not found, checking parts for {base_filename}...")
                    parts_to_download = []
                    for suffix in [f"a{c}" for c in "abcdefghijklmnopqrstuvwxyz"]:
                        part_name = f"{base_filename}.part{suffix}"
                        part_url = cache_url(part_name)
                        if part_url:
                            parts_to_download.append((part_name, part_url))
                        else:
                            break
                    
                    if parts_to_download:
                        if DEBUG: print(f"  [CACHE] Found {len(parts_to_download)} parts. Downloading...")
                        
                        input_file_path = f"{base_filename}.urls"
                        with open(input_file_path, "w") as f:
                            for p_name, part_url in parts_to_download:
                                f.write(f"{part_url}\n  out={p_name}\n")
                        
                        aria_bulk_cmd = (
                            f"aria2c -x16 -s16 -k1M -j16 --retry-wait=5 --max-tries=10 -d {shm_workspace} --file-allocation=none "
                            f"{aria_quiet_flags} {aria2_headers} "
                            f"--input-file={input_file_path}"
                        )
                        
                        subprocess.run(aria_bulk_cmd, shell=True, check=True, capture_output=not DEBUG)
                        os.remove(input_file_path)
                        found_in_cache = True
                    
                if not found_in_cache:
                    if ALLOW_DIRECT_TOOLCHAIN:
                        print(f"::warning::Toolchain {base_filename} not in mirror cache; small build ({TOTAL_DEVICES} device(s)) -> falling back to direct upstream download")
                        # leave found_in_cache=False so the direct-download branch below fetches from url
                    else:
                        print(f"::error::[FATAL ERROR] Toolchain {base_filename} NOT FOUND in GitHub Release cache!")
                        print(f"::error::[FATAL ERROR] Please Run Mirror Toolchain Workflow or select sync toolchain during build!!!")
                        return False
            
            if found_in_cache:
                parts = sorted(glob.glob(os.path.join(shm_workspace, f"*.part*")))
                unpack(key, strip, parts or [os.path.join(shm_workspace, base_filename)], path, members)
            else:
                direct_file = f"dynamic_file.tar.gz"
                archive_path = os.path.join(shm_workspace, direct_file)
                aria_cmd = f"aria2c -x16 -s16 -k1M -j16 --allow-overwrite=true --retry-wait=5 --max-tries=10 -d {shm_workspace} -o {direct_file} {aria_quiet_flags} {aria2_headers} '{url}'"
                if DEBUG: print(f"  [DIRECT] Fetching: {url}")
                try:
                    subprocess.run(aria_cmd, shell=True, check=True, capture_output=not DEBUG)
                except subprocess.CalledProcessError:
                    try:
                        with requests.get(url, stream=True, timeout=30) as _p:
                            print(f"::warning::{name}: upstream answered HTTP {_p.status_code} for {url}")
                    except requests.RequestException as _err:
                        print(f"::warning::{name}: upstream unreachable ({type(_err).__name__}) for {url}")
                    raise
                unpack(key, strip, [archive_path], path, members)
            
            duration = time.time() - start_time
            print(f"Synced {name} successfully! ({duration:.2f}s){note}")
            return True
        except WrongSource as e:
            print(e)
            return False
        except subprocess.CalledProcessError as e:
            print(f"  [RETRY {attempt}/{MAX_ATTEMPTS}] {name} failed with exit code {e.returncode}. Command: {e.cmd}")
            print(f"  [ERROR] Command failed for {name}: {e.cmd}")
            print(f"   Stderr: {e.stderr.decode() if e.stderr else 'No stderr'}")
            if attempt < MAX_ATTEMPTS:
                time.sleep(5)
        except Exception as e:
            print(f"  [RETRY {attempt}/{MAX_ATTEMPTS}] {name} failed: {e}")
            print(f"  [ERROR] Failed to sync {name}")
            if attempt < MAX_ATTEMPTS:
                time.sleep(5)
        finally:
            if os.path.exists(shm_workspace):
                shutil.rmtree(shm_workspace, ignore_errors=True)
    return False

global_start = time.time()

top_dir = os.getcwd()

sync_tasks = []
post_process_data = []
# ZyC compiles and kcompiler gives /proc/version its stock text: no step reads the stock clang
no_clang = bool(os.environ.get("OP_ZYC_COMPILER") and os.environ.get("OP_KCOMPILER"))

for project in source_trees.projects('manifest.xml'):
    name, path = project["name"], project["path"]
    if no_clang and project["label"] == "clang":
        print(f"Skipped {name}: ZyC builds, kcompiler set")
        continue
    sync_tasks.append(project)
    
    for child in project["node"]:
        if child.tag in ['linkfile', 'copyfile']:
            post_process_data.append((path, child))

if DEBUG:
    print(f"Starting parallel sync of {len(sync_tasks)} projects...")
with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
    success_list = list(executor.map(sync_project, sync_tasks))
    
    if not all(success_list):
        print("::error::One or more projects failed to sync!")
        print("::endgroup::")
        exit(1)

print("Processing linkfiles and copyfiles...")
for path, child in post_process_data:
    src_rel = child.get('src')
    dest_rel = child.get('dest')
    if not src_rel or not dest_rel: continue
    
    src_path = os.path.join(top_dir, path, src_rel)
    dest_path = os.path.join(top_dir, dest_rel)
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    
    if child.tag == 'linkfile':
        if os.path.lexists(dest_path): os.remove(dest_path)
        rel_target = os.path.relpath(src_path, os.path.dirname(dest_path))
        os.symlink(rel_target, dest_path)
        print(f"  [Link] {dest_rel} -> {src_rel}")
    elif child.tag == 'copyfile':
        shutil.copy2(src_path, dest_path)
        print(f"  [Copy] {dest_rel} from {src_rel}")


total_duration = time.time() - global_start
minutes = int(total_duration // 60)
seconds = total_duration % 60
print(f"Kernel Sync completed in {minutes}m {seconds:.2f}s")
print("::endgroup::")
