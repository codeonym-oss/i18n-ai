import hashlib
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from ....application.ports.locale import IRunHistory, RunFile, RunKind, RunRecord
from ....application.ports.progress import ResultStatus
from .files import write_atomically

logger = logging.getLogger(__name__)

_VERSION = 1
# The file is cut back to KEEP runs once it passes LIMIT, so most appends write one line.
KEEP = 200
LIMIT = 250


class JsonLinesRunHistory(IRunHistory):
    """The runs of `project` as `<directory>/<name>-<hash>.jsonl`, a JSON object per line, so a
    run appends one line and a line cut short by a crash loses that run alone."""

    def __init__(self, directory: Path, project: Path) -> None:
        resolved = project.resolve()
        digest = hashlib.sha256(str(resolved).encode()).hexdigest()[:8]
        self.path = directory / f"{resolved.name or 'root'}-{digest}.jsonl"

    async def append(self, record: RunRecord) -> None:
        line = json.dumps(_item(record), ensure_ascii=False)
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8", newline="\n") as file:
                file.write(line + "\n")
            lines = self.path.read_text(encoding="utf-8").splitlines()
            if len(lines) > LIMIT:
                write_atomically(self.path, "\n".join(lines[-KEEP:]) + "\n")
        except OSError as error:
            logger.warning("the run could not be added to the history in %s: %s", self.path, error)

    async def read(self) -> tuple[RunRecord, ...]:
        try:
            lines = self.path.read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            return ()
        except (OSError, UnicodeDecodeError) as error:
            logger.warning("the history in %s cannot be read: %s", self.path, error)
            return ()
        records: list[RunRecord] = []
        for number, line in enumerate(lines, 1):
            try:
                item = json.loads(line)
                if item.get("version") != _VERSION:
                    raise ValueError(f"version {item.get('version')!r}, not {_VERSION}")
                records.append(_record(item))
            except (ValueError, KeyError, TypeError, AttributeError) as error:
                logger.info("line %d of %s is left out: %s", number, self.path, error)
        return tuple(records)


def _item(record: RunRecord) -> dict[str, Any]:
    return {
        "version": _VERSION,
        "kind": record.kind.value,
        "started": record.started.isoformat(),
        "finished": record.finished.isoformat(),
        "tree": record.tree,
        "source": record.source,
        "targets": list(record.targets),
        "model": record.model,
        "files": [
            [file.file, file.target, file.status.value, file.translated, file.reused]
            for file in record.files
        ],
        "fallbacks": record.fallbacks,
    }


def _record(item: dict[str, Any]) -> RunRecord:
    return RunRecord(
        kind=RunKind(item["kind"]),
        started=datetime.fromisoformat(item["started"]),
        finished=datetime.fromisoformat(item["finished"]),
        tree=str(item["tree"]),
        source=item["source"],
        targets=tuple(str(target) for target in item["targets"]),
        model=str(item["model"]),
        files=tuple(
            RunFile(str(file), target, ResultStatus(status), int(translated), int(reused))
            for file, target, status, translated, reused in item["files"]
        ),
        fallbacks=int(item["fallbacks"]),
    )
