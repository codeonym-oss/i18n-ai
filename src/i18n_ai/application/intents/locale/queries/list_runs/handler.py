from mediary.cqrs import QueryHandler, query_handler

from .....ports.locale import IRunHistory, RunRecord
from .query import ListRunsQuery


@query_handler
class ListRunsQueryHandler(QueryHandler[ListRunsQuery, tuple[RunRecord, ...]]):
    def __init__(self, history: IRunHistory) -> None:
        self._history = history

    async def handle(self, query: ListRunsQuery) -> tuple[RunRecord, ...]:
        return tuple(reversed(await self._history.read()))
