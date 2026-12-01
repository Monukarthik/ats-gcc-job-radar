"""Shared HTTP utilities and canonical JobPosting model for ATS connectors."""

from __future__ import annotations

import json
import ssl
import urllib.request
from dataclasses import asdict, dataclass
from typing import Any


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json",
}


@dataclass(frozen=True)
class JobPosting:
    """Normalized ATS requisition across all job boards and career platforms."""

    layer: int
    source: str
    company: str
    req_id: str
    title: str
    location: str
    posted_date: str
    apply_url: str
    portal_url: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_ssl_context(verify_ssl: bool = True) -> ssl.SSLContext:
    """Create an SSL context, optionally disabling certificate verification when needed."""
    ctx = ssl.create_default_context()
    if not verify_ssl:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    return ctx


def fetch_text(
    url: str,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 10,
    verify_ssl: bool = True,
) -> str:
    """Perform an HTTP request and return decoded UTF-8 response body."""
    merged_headers = dict(DEFAULT_HEADERS)
    if headers:
        merged_headers.update(headers)

    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=body, headers=merged_headers, method=method)
    ctx = build_ssl_context(verify_ssl=verify_ssl)
    with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def fetch_json(
    url: str,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 10,
    verify_ssl: bool = True,
) -> Any:
    """Perform an HTTP request and parse JSON response."""
    raw = fetch_text(
        url=url,
        method=method,
        payload=payload,
        headers=headers,
        timeout=timeout,
        verify_ssl=verify_ssl,
    )
    return json.loads(raw)
