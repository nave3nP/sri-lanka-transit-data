import json
import os
import re
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from zoneinfo import ZoneInfo

from pydantic import AnyHttpUrl

from .history import build_fare_history
from .places import PLACES
from .review import FareSnapshot, review_revision

_VERSION_RE = re.compile(r"[0-9a-f]{64}")


def _json_bytes(data: dict) -> bytes:
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(content)
            handle.close()
            temporary.chmod(0o644)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def _load_review(path: Path) -> tuple[FareSnapshot, datetime]:
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("status") not in {"ready_for_review", "needs_review", "unchanged"}:
        raise ValueError(f"{path}: expected a successful review report")
    checked_at = datetime.fromisoformat(report["checked_at"])
    if checked_at.utcoffset() is None:
        raise ValueError(f"{path}: source check time must include a timezone")
    snapshot = FareSnapshot.model_validate(report["snapshot"])
    review_revision(snapshot, None)
    normalized_source = str(AnyHttpUrl(snapshot.source_url))
    if any(
        row.effective_from != snapshot.effective_from or str(row.source_url) != normalized_source
        for row in snapshot.routes
    ):
        raise ValueError(f"{path}: source or effective date does not match the snapshot")
    return snapshot, checked_at


def _activate(store: Path, version: str, checked_at: str) -> None:
    _atomic_write(
        store / "current.json",
        _json_bytes({
            "version": version,
            "dataset": f"versions/{version}/dataset.json",
            "last_successful_source_check_at": checked_at,
        }),
    )


def publish_dataset(reviews: list[Path], store: Path, *, now: datetime) -> str:
    """Activate a dataset built from review reports explicitly accepted by the operator."""
    if not reviews:
        raise ValueError("Provide at least one accepted review report")
    sources = {}
    for path in reviews:
        snapshot, checked_at = _load_review(path)
        existing = sources.get(snapshot.sha256)
        if existing and existing[0].routes != snapshot.routes:
            raise ValueError(f"{path}: identical PDF has different extracted rows")
        if existing is None or checked_at > existing[1]:
            sources[snapshot.sha256] = (snapshot, checked_at)

    publications = sorted(sources.values(), key=lambda item: item[0].effective_from)
    history = build_fare_history(
        [snapshot.routes for snapshot, _ in publications],
        as_of=now.astimezone(ZoneInfo("Asia/Colombo")).date(),
    )
    if not history["routes"]:
        raise ValueError("No resolved routes are available to publish")
    payload = _json_bytes({
        "schema_version": 1,
        "places": [
            {"id": place.id, "name_si": place.name_si, "name_en": place.name_en}
            for place in PLACES
        ],
        **history,
    })
    version = sha256(payload).hexdigest()
    version_dir = store / "versions" / version
    last_checked = publications[-1][1].isoformat()
    _atomic_write(version_dir / "dataset.json", payload)
    _atomic_write(version_dir / "source-check.json", _json_bytes({"checked_at": last_checked}))
    _activate(store, version, last_checked)
    return version


def rollback_dataset(store: Path, version: str) -> None:
    if not _VERSION_RE.fullmatch(version):
        raise ValueError("Expected a 64-character dataset version")
    version_dir = store / "versions" / version
    payload = (version_dir / "dataset.json").read_bytes()
    if sha256(payload).hexdigest() != version:
        raise ValueError("Stored dataset does not match its version")
    review = json.loads((version_dir / "source-check.json").read_text(encoding="utf-8"))
    _activate(store, version, review["checked_at"])
