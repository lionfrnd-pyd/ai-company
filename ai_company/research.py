"""Collect actual API citation metadata, independently of generated URLs."""
from urllib.parse import urlsplit


def value(obj, key, default=None):
    return obj.get(key, default) if isinstance(obj, dict) else getattr(obj, key, default)


class Evidence:
    def __init__(self):
        self.calls = 0
        self.sources = {}

    def collect(self, responses):
        for response in responses:
            for item in value(response, "output", []) or []:
                kind = value(item, "type")
                if kind == "web_search_call" and value(item,"status") == "completed":
                    self.calls += 1
                if kind != "message":
                    continue
                for content in value(item,"content",[]) or []:
                    for a in value(content,"annotations",[]) or []:
                        if value(a,"type") != "url_citation":
                            continue
                        url = value(a,"url","")
                        if not isinstance(url,str):
                            continue
                        try:
                            parts=urlsplit(url)
                            if parts.scheme not in ("https","http") or not parts.hostname or parts.username or parts.password:
                                continue
                        except ValueError:
                            continue
                        self.sources.setdefault(url, str(value(a,"title","") or "")[:300])

    def render(self):
        if not self.sources:
            return "API 인용 URL 없음: 검증 가능한 출처가 부족합니다."
        return "\n".join(f"{i}. {title or '(제목 없음)'} — {url}"
                         for i,(url,title) in enumerate(self.sources.items(),1))
