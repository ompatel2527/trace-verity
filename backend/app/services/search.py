from typing import Protocol
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.models.research_plan import ResearchPlan
from app.models.research_run import ResearchRun
from app.models.search_query import SearchQuery
from app.models.source import Source
from app.schemas.search import SearchResult


class SearchProvider(Protocol):
    def search(self, query: str, limit: int) -> list[SearchResult]:
        pass


class LocalSearchProvider:
    def search(self, query: str, limit: int) -> list[SearchResult]:
        normalized = query.strip()
        slug = normalized.lower().replace(" ", "-")
        templates = [
            (
                "web",
                f"https://example.com/research/{slug}",
                f"Research overview for {normalized}",
                f"A starting point for collecting background evidence about {normalized}.",
                "Example Research",
            ),
            (
                "academic",
                f"https://scholar.google.com/scholar?q={urlencode({'q': normalized})[2:]}",
                f"Academic search results for {normalized}",
                f"Academic papers and citations related to {normalized}.",
                "Google Scholar",
            ),
            (
                "web",
                f"https://www.google.com/search?q={urlencode({'q': normalized + ' evidence'})[2:]}",
                f"Web search for {normalized}",
                f"General web results to identify authoritative sources about {normalized}.",
                "Google Search",
            ),
        ]
        return [
            SearchResult(
                source_type=source_type,
                url=url,
                title=title,
                snippet=snippet,
                publisher=publisher,
            )
            for source_type, url, title, snippet, publisher in templates[:limit]
        ]


class SearchService:
    def __init__(self, db: Session, provider: SearchProvider | None = None) -> None:
        self.db = db
        self.provider = provider or LocalSearchProvider()

    def search_for_run(self, research_run: ResearchRun) -> tuple[list[SearchQuery], list[Source]]:
        plan = self._require_plan(research_run)
        queries = self._queries_from_plan(research_run.id, plan)
        stored_sources: list[Source] = []

        for query in queries:
            results = self.provider.search(query.query, settings.max_search_results_per_query)
            query.results_count = len(results)
            query.status = "complete"
            for result in results:
                source = self._store_source(research_run.id, query.id, result)
                if source is not None:
                    stored_sources.append(source)

        research_run.status = "searched"
        self.db.commit()
        return queries, self._list_sources(research_run.id)

    def _require_plan(self, research_run: ResearchRun) -> ResearchPlan:
        if research_run.plan is None:
            raise ValueError("Research run must have a plan before search")
        return research_run.plan

    def _queries_from_plan(self, research_run_id: str, plan: ResearchPlan) -> list[SearchQuery]:
        queries: list[SearchQuery] = []
        for raw_query in plan.search_strategy:
            query_text = raw_query.strip()
            if not query_text:
                continue
            existing = self.db.scalars(
                select(SearchQuery).where(
                    SearchQuery.research_run_id == research_run_id,
                    SearchQuery.query == query_text,
                    SearchQuery.source_type == "web",
                )
            ).one_or_none()
            if existing is not None:
                queries.append(existing)
                continue
            query = SearchQuery(research_run_id=research_run_id, query=query_text, source_type="web")
            self.db.add(query)
            self.db.flush()
            queries.append(query)
        return queries

    def _store_source(
        self,
        research_run_id: str,
        search_query_id: str,
        result: SearchResult,
    ) -> Source | None:
        canonical_url = canonicalize_url(result.url)
        existing = self.db.scalars(
            select(Source).where(
                Source.research_run_id == research_run_id,
                Source.canonical_url == canonical_url,
            )
        ).one_or_none()
        if existing is not None:
            return existing

        source = Source(
            research_run_id=research_run_id,
            search_query_id=search_query_id,
            url=result.url,
            canonical_url=canonical_url,
            title=result.title,
            source_type=result.source_type,
            snippet=result.snippet,
            publisher=result.publisher,
            parse_status="metadata_only",
        )
        self.db.add(source)
        try:
            self.db.flush()
        except IntegrityError:
            self.db.rollback()
            return None
        return source

    def _list_sources(self, research_run_id: str) -> list[Source]:
        statement = select(Source).where(Source.research_run_id == research_run_id)
        return list(self.db.scalars(statement).all())


def canonicalize_url(url: str) -> str:
    parsed = urlsplit(url.strip())
    scheme = parsed.scheme.lower() or "https"
    hostname = (parsed.hostname or "").lower()
    netloc = hostname
    if parsed.port is not None:
        netloc = f"{hostname}:{parsed.port}"

    ignored_params = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"}
    query_params = [
        (key, value)
        for key, value in parse_qsl(parsed.query, keep_blank_values=True)
        if key not in ignored_params
    ]
    query = urlencode(query_params)
    path = parsed.path.rstrip("/") or "/"
    return urlunsplit((scheme, netloc, path, query, ""))

