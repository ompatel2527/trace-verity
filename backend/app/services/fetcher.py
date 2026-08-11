from dataclasses import dataclass

import httpx

from app.config import settings


@dataclass(frozen=True)
class FetchResult:
    url: str
    content: bytes
    content_type: str


class SourceFetchError(RuntimeError):
    pass


class SourceFetcher:
    def fetch(self, url: str) -> FetchResult:
        headers = {"User-Agent": "TraceVerityBot/0.1 (+https://github.com/ompatel2527/trace-verity)"}
        try:
            with httpx.Client(
                follow_redirects=True,
                timeout=settings.fetch_timeout_seconds,
                headers=headers,
            ) as client:
                response = client.get(url)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise SourceFetchError(str(exc)) from exc

        return FetchResult(
            url=str(response.url),
            content=response.content,
            content_type=response.headers.get("content-type", "application/octet-stream").split(";")[0],
        )

