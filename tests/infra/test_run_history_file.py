"""The run history on disk: one JSON line per run, per project, cut back when it grows, and
never a reason for a run to fail."""

import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from i18n_ai.application.ports.locale import RunFile, RunKind, RunRecord
from i18n_ai.application.ports.progress import ResultStatus
from i18n_ai.infra.adapters.filesystem import JsonLinesRunHistory
from i18n_ai.infra.adapters.filesystem import run_history as module

START = datetime(2026, 12, 17, 9, 0, tzinfo=UTC)


def record(minute: int = 0, *files: RunFile, fallbacks: int = 0) -> RunRecord:
    started = START + timedelta(minutes=minute)
    return RunRecord(
        kind=RunKind.GENERATE,
        started=started,
        finished=started + timedelta(seconds=67),
        tree="locales/en",
        source="en",
        targets=("fr", "de"),
        model="openai:fake-model",
        files=files,
        fallbacks=fallbacks,
    )


WRITTEN = RunFile("common.json", "fr", ResultStatus.WRITTEN, translated=12, reused=3)
PARTIAL = RunFile("common.json", "de", ResultStatus.PARTIAL, translated=10)
IGNORED = RunFile("meta.json", None, ResultStatus.IGNORED)


def test_a_record_counts_its_files_and_messages() -> None:
    run = record(0, WRITTEN, PARTIAL, IGNORED, fallbacks=2)
    assert run.duration == timedelta(seconds=67)
    assert run.translated == 22
    assert run.counts()[ResultStatus.WRITTEN] == 1
    assert run.ok
    assert not record(0, RunFile("a.json", "fr", ResultStatus.FAILED)).ok


async def test_runs_read_back_as_they_were_appended(tmp_path: Path) -> None:
    history = JsonLinesRunHistory(tmp_path / "runs", tmp_path / "web")
    first, second = record(0, WRITTEN, IGNORED, fallbacks=1), record(5, PARTIAL)

    await history.append(first)
    await history.append(second)

    assert await history.read() == (first, second)
    assert history.path.parent == tmp_path / "runs"
    assert history.path.name.startswith("web-")
    assert history.path.suffix == ".jsonl"
    assert len(history.path.read_text(encoding="utf-8").splitlines()) == 2


async def test_each_project_has_its_own_runs(tmp_path: Path) -> None:
    web = JsonLinesRunHistory(tmp_path / "runs", tmp_path / "a" / "web")
    other = JsonLinesRunHistory(tmp_path / "runs", tmp_path / "b" / "web")
    await web.append(record())
    assert await other.read() == ()
    assert web.path != other.path


async def test_no_file_is_no_runs(tmp_path: Path) -> None:
    assert await JsonLinesRunHistory(tmp_path / "runs", tmp_path).read() == ()


async def test_the_file_is_cut_back_to_the_last_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(module, "LIMIT", 5)
    monkeypatch.setattr(module, "KEEP", 3)
    history = JsonLinesRunHistory(tmp_path / "runs", tmp_path)

    for minute in range(6):
        await history.append(record(minute))

    assert [run.started.minute for run in await history.read()] == [3, 4, 5]


async def test_a_line_that_cannot_be_read_is_left_out(tmp_path: Path) -> None:
    history = JsonLinesRunHistory(tmp_path / "runs", tmp_path)
    await history.append(record(0))
    with history.path.open("a", encoding="utf-8") as file:
        file.write('{"version": 1, "kind": "generate", "started": \n')  # cut short by a crash
        file.write('{"version": 99}\n')
    await history.append(record(1))

    assert [run.started.minute for run in await history.read()] == [0, 1]


async def test_a_history_that_cannot_be_written_fails_nothing(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    blocked = tmp_path / "runs"
    blocked.write_text("a file where the directory should be", encoding="utf-8")
    history = JsonLinesRunHistory(blocked, tmp_path)

    with caplog.at_level(logging.WARNING):
        await history.append(record())

    assert "could not be added to the history" in caplog.text
    assert await history.read() == ()
