"""Refresh immutable Python Docs indexes and publish them through active.json."""
import json
import logging
import math
import os
from pathlib import Path
import re
import shutil
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time
from uuid import uuid4
from zipfile import ZipFile

from . import snapshot


SYNC_INTERVAL = 7 * 24 * 60 * 60
RETRY_DELAY = 60
INDEX_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
WINDOWS_DEVICE = re.compile(r"CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]", re.IGNORECASE)
BUILD_FILES = ("metadata.json", "index.faiss", "items.jsonl", "chunks.jsonl")
LOG = logging.getLogger(__name__)


def _active_state(state_dir):
    try:
        pointer = json.loads((state_dir / "active.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, None
    if not isinstance(pointer, dict):
        raise ValueError("Expected an object in active.json")
    index_id = pointer.get("index_id")
    if (not isinstance(index_id, str) or not INDEX_ID.fullmatch(index_id) or index_id.endswith(".")
            or WINDOWS_DEVICE.fullmatch(index_id.partition(".")[0])):
        raise ValueError("Invalid index_id in active.json")
    directory = state_dir / "indexes" / index_id
    if directory.resolve() != state_dir.resolve() / "indexes" / index_id:
        raise ValueError("Active index path must resolve inside the state index directory")
    return (index_id, directory), pointer.get("last_success")


def active_index(state_dir):
    """Resolve the active immutable index ID and path, or None before publication."""
    return _active_state(Path(state_dir))[0]


def _flush_directory(directory):
    if os.name != "nt":
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def _flush_tree(directory):
    for root, _, files in os.walk(directory, topdown=False):
        for name in files:
            with (Path(root) / name).open("r+b") as stream:
                os.fsync(stream.fileno())
        _flush_directory(root)


def _publish_pointer(state_dir, index_id, last_success):
    stream = NamedTemporaryFile(mode="w", encoding="utf-8", dir=state_dir, prefix=".active-", delete=False)
    pending = Path(stream.name)
    try:
        with stream:
            json.dump({"index_id": index_id, "last_success": last_success}, stream, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        for attempt in range(4):
            try:
                pending.replace(state_dir / "active.json")
                break
            except PermissionError as exc:
                # Windows readers can briefly deny a replace while the file is open.
                if getattr(exc, "winerror", None) not in {5, 32, 33} or attempt == 3:
                    raise
                time.sleep(0.02)
    except BaseException:
        pending.unlink(missing_ok=True)
        raise
    try:
        _flush_directory(state_dir)
    except OSError:
        LOG.exception("Active pointer was replaced but its directory could not be flushed")


def _snapshot_file(directory, relative):
    path = directory / relative
    if Path(relative).is_absolute() or not path.resolve().is_relative_to(directory.resolve()):
        raise ValueError(f"Snapshot path escapes its directory: {relative!r}")
    return path


def _copy_seed_manifest(seed_manifest, destination):
    from ..retrieval import digest

    root = destination / seed_manifest.parent.name
    root.mkdir(parents=True)
    manifest = root / seed_manifest.name
    shutil.copyfile(seed_manifest, manifest)
    source = json.loads(manifest.read_text(encoding="utf-8"))
    modules = source["modules"]
    if set(modules) != set(snapshot.MODULES):
        raise ValueError("Expected all eight module pages in the seed manifest")
    for relative in (source["archive"], *modules.values()):
        target = _snapshot_file(root, relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(_snapshot_file(seed_manifest.parent, relative), target)

    archive = root / source["archive"]
    if digest(archive) != source["sha256"]:
        raise ValueError("Seed ZIP differs from the saved manifest")
    _, members = snapshot.validate(archive, source["python_version"])
    with ZipFile(archive) as bundle:
        for module, relative in modules.items():
            page = (root / relative).read_bytes()
            if page != bundle.read(members[module]):
                raise ValueError(f"Seed {module} page differs from the saved ZIP")
    return manifest


def _verify_candidate(candidate, manifest, expected_items=None):
    from .chunk import MODEL, REVISION, validate_passages
    from ..retrieval import index_vectors, load_index, read_rows

    source = json.loads(manifest.read_text(encoding="utf-8"))
    meta, rows, index = load_index(candidate)
    if ((meta["model"], meta["revision"]) != (MODEL, REVISION)
            or meta["python_version"] != source["python_version"]
            or meta["archive_sha256"] != source["sha256"] or meta["snapshot"] != manifest.parent.name):
        raise ValueError("Index metadata differs from the saved snapshot or pinned encoder")
    items = read_rows(candidate / "items.jsonl")
    if {item["module"] for item in items} != set(snapshot.MODULES):
        raise ValueError("Expected indexed items for all eight modules")
    if expected_items is not None and items != read_rows(expected_items):
        raise ValueError("Seed items differ from the verified snapshot extraction")
    validate_passages(items, rows)
    index_vectors(index)
    return meta


def _refresh(state_dir, active, seed_index, seed_manifest):
    from .extract import extract
    from ..retrieval import build_index, digest, load_index

    previous = None
    if active is not None:
        try:
            previous = load_index(active[1])
        except (OSError, ValueError, RuntimeError, KeyError, TypeError):
            LOG.warning("Could not load the active index for reuse", exc_info=True)

    with TemporaryDirectory(prefix=".sync-", dir=state_dir) as scratch:
        staging = Path(scratch)
        candidate = staging / "index"
        expected_items, new_embeddings = None, 0
        if seed_index is None:
            manifest = snapshot.collect(staging / "snapshots")
            meta = build_index(manifest, candidate, reuse_from=previous)
            new_embeddings = meta.get("new_embeddings", meta["count"])
        else:
            manifest = _copy_seed_manifest(seed_manifest, staging / "snapshots")
            expected_items = staging / "seed-items.jsonl"
            extract(manifest, expected_items)
            candidate.mkdir()
            for name in BUILD_FILES:
                shutil.copyfile(seed_index / name, candidate / name)

        meta = _verify_candidate(candidate, manifest, expected_items)
        if previous is not None:
            old_meta, _, _ = previous
            same = ["model", "revision", "python_version", "chunks_sha256"]
            if seed_index is not None:
                same.extend(("index_sha256", "archive_sha256"))
            old_items = active[1] / "items.jsonl"
            if (all(meta[key] == old_meta.get(key) for key in same) and old_items.is_file()
                    and digest(candidate / "items.jsonl") == digest(old_items)):
                return dict(status="unchanged", index_id=active[0], new_embeddings=0)

        (staging / "snapshots").rename(candidate / "snapshots")
        _flush_tree(candidate)
        indexes = state_dir / "indexes"
        indexes.mkdir(exist_ok=True)
        if indexes.resolve() != state_dir.resolve() / "indexes":
            raise ValueError("The state index directory must not redirect elsewhere")
        index_id = uuid4().hex
        published = indexes / index_id
        if published.exists() or published.is_symlink():
            raise FileExistsError(f"Index ID already exists: {index_id}")
        candidate.rename(published)
        _flush_directory(indexes)
        _flush_directory(state_dir)
    return dict(status="updated", index_id=index_id, new_embeddings=new_embeddings)


def _sync(state_dir, clock, *, due_only=False, seed_index=None, seed_manifest=None):
    from filelock import FileLock, Timeout

    state_dir.mkdir(parents=True, exist_ok=True)
    lock = FileLock(state_dir / "sync.lock")
    try:
        acquired = lock.acquire(timeout=0)
    except Timeout:
        active = active_index(state_dir)
        return dict(status="busy", index_id=active[0] if active else None, new_embeddings=0), RETRY_DELAY
    with acquired:
        active, last_success = _active_state(state_dir)
        if due_only and type(last_success) in (int, float) and math.isfinite(last_success):
            remaining = last_success + SYNC_INTERVAL - clock()
            if remaining > 0:
                return None, min(remaining, SYNC_INTERVAL)
        result = _refresh(state_dir, active, seed_index, seed_manifest)
        _publish_pointer(state_dir, result["index_id"], clock())
        return result, SYNC_INTERVAL


def sync_once(state_dir, *, seed_index=None, seed_manifest=None):
    """Refresh now, optionally by importing a matching saved build and snapshot."""
    if (seed_index is None) != (seed_manifest is None):
        raise ValueError("Provide both a seed index and a seed manifest")
    if seed_index is not None:
        seed_index, seed_manifest = Path(seed_index).resolve(), Path(seed_manifest).resolve()
    return _sync(Path(state_dir), time.time, seed_index=seed_index, seed_manifest=seed_manifest)[0]


def run_scheduler(state_dir, *, clock=time.time, sleep=time.sleep):
    """Check immediately when due, then seven days after each successful check."""
    state_dir = Path(state_dir)
    while True:
        try:
            result, delay = _sync(state_dir, clock, due_only=True)
            if result is not None:
                LOG.info("Python Docs sync: %s", result)
        except Exception:
            LOG.exception("Python Docs sync failed; retrying in %s seconds", RETRY_DELAY)
            delay = RETRY_DELAY
        sleep(delay)
