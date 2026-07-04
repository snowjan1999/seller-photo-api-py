"""Thin client for a hosted face-search HTTP API.

I do not hard-code endpoint paths or response fields, because they belong to the provider and change.
Set them from the provider's own docs:

    HOSTED_SEARCH_URL   full URL of the search endpoint
    HOSTED_API_KEY      your key
    HOSTED_FIELD        multipart field name for the image (default: image)
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path

import requests


class RateLimiter:
    def __init__(self, per_minute):
        self.gap = 60.0 / per_minute
        self.last = 0.0

    def wait(self):
        delay = self.last + self.gap - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        self.last = time.monotonic()


class HostedClient:
    def __init__(self, url=None, key=None, cache_dir=".cache", per_minute=20, field=None):
        self.url = url or os.environ.get("HOSTED_SEARCH_URL", "")
        self.key = key or os.environ.get("HOSTED_API_KEY", "")
        self.field = field or os.environ.get("HOSTED_FIELD", "image")
        self.cache = Path(cache_dir)
        self.cache.mkdir(exist_ok=True)
        self.limiter = RateLimiter(per_minute)
        self.session = requests.Session()

    def _cache_path(self, data):
        return self.cache / (hashlib.sha256(data).hexdigest() + ".json")

    def search(self, image_path, retries=3):
        if not self.url:
            raise RuntimeError("HOSTED_SEARCH_URL is not set; copy it from the provider's API docs")
        data = Path(image_path).read_bytes()
        cached = self._cache_path(data)
        if cached.exists():
            return json.loads(cached.read_text(encoding="utf8"))
        headers = {"Authorization": "Bearer " + self.key} if self.key else {}
        for attempt in range(retries):
            self.limiter.wait()
            r = self.session.post(self.url, files={self.field: (Path(image_path).name, data)}, headers=headers, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            r.raise_for_status()
            body = r.json()
            cached.write_text(json.dumps(body), encoding="utf8")
            return body
        raise RuntimeError("provider kept failing; try again later")


def normalise(body, score_key="score", url_key="url"):
    """Pull (score, url) pairs out of whatever list the provider returned. Keys are yours to set."""
    items = body.get("results", body) if isinstance(body, dict) else body
    out = []
    for it in items or []:
        if isinstance(it, dict) and url_key in it:
            out.append({"score": float(it.get(score_key, 0)), "url": it[url_key]})
    return sorted(out, key=lambda r: -r["score"])
