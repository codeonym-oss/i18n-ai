from dataclasses import dataclass

from mediary.cqrs import Query, query

from .....ports.locale import RunRecord


@query
@dataclass(frozen=True)
class ListRunsQuery(Query[tuple[RunRecord, ...]]):
    """The runs made in this project, newest first."""
