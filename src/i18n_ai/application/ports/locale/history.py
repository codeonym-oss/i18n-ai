from abc import ABC, abstractmethod
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum

from ..progress import FileResult, ResultStatus


class RunKind(StrEnum):
    GENERATE = "generate"  # a generation of targets
    RETRY = "retry"  # fallbacks translated again, from the review


@dataclass(frozen=True)
class RunFile:
    """What became of one file in one target, as the receipt said; `target` is None for a file
    that was not a locale document."""

    file: str
    target: str | None
    status: ResultStatus
    translated: int = 0
    reused: int = 0

    @classmethod
    def of(cls, result: FileResult) -> "RunFile":
        return cls(result.file, result.target, result.status, result.translated, result.reused)


@dataclass(frozen=True)
class RunRecord:
    """A run that happened: when, what it was asked, and what became of each file. `tree` is the
    tree's root, as the scan found it from the path given (relative to the project, if that
    path was), whichever folder or file of the tree was named; `fallbacks` the messages it left
    in their source text."""

    kind: RunKind
    started: datetime
    finished: datetime
    tree: str
    source: str | None
    targets: tuple[str, ...]
    model: str
    files: tuple[RunFile, ...]
    fallbacks: int = 0

    @property
    def duration(self) -> timedelta:
        return self.finished - self.started

    def counts(self) -> Counter[ResultStatus]:
        return Counter(file.status for file in self.files)

    @property
    def translated(self) -> int:
        """The messages the model translated, in every file."""
        return sum(file.translated for file in self.files)

    @property
    def ok(self) -> bool:
        """Every file written: none failed or refused."""
        counts = self.counts()
        return not counts[ResultStatus.FAILED] and not counts[ResultStatus.REFUSED]


class IRunHistory(ABC):
    """The runs of the project i18n-ai works in, kept for the person, not the tree. Losing them
    costs nothing but the trends: reading or writing them never fails a run."""

    @abstractmethod
    async def append(self, record: RunRecord) -> None:
        raise NotImplementedError

    @abstractmethod
    async def read(self) -> tuple[RunRecord, ...]:
        """The runs kept, oldest first; none when they cannot be read."""
        raise NotImplementedError
