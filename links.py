"""Real apply links: turn middle-man links (vanshb03's go.vansh.nyc redirects, Jobright pages) into the employer's own
job page, and strip tracking parameters. Results are cached in state (meta["links"]) so each link is resolved once."""
import html
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

MIDDLEMEN = ("go.vansh.nyc", "jobright.ai", "www.jobright.ai", "simplify.jobs", "www.simplify.jobs")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
TIMEOUT = 12
# tracking parameters only; never ATS parameters such as gh_jid, token, for, jobId
DROP_PARAMS = re.compile(r"^(utm_\w+|jr_id|ref|source|src|gh_src|lever-source|trk)$", re.I)
ALWAYS_DROP = re.compile(r"^(utm_\w+|jr_id|feedid|in_iframe|codes|mode)$", re.I)   # tracking / embed-only, never needed
try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "links_manual.json")) as _f:
        MANUAL = {k: v for k, v in json.load(_f).items() if not k.startswith("_")}
except (OSError, ValueError):
    MANUAL = {}
TRACK_VALUES = re.compile(r"simplify|jobright|vansh|github|linkedin|indeed", re.I)


def host(url):
    return urlparse(url or "").netloc.lower()


def is_middleman(url):
    return host(url) in MIDDLEMEN


def clean(url):
    """Remove tracking parameters (utm_*, jr_id, source=jobright, ref=Simplify ...), keep everything else."""
    if not url:
        return url
    url = html.unescape(url.strip())                 # "&apos;" / "&amp;" from list files break the link
    p = urlparse(url)
    if not p.query:
        return url
    keep = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
            if not (ALWAYS_DROP.match(k) or (DROP_PARAMS.match(k) and TRACK_VALUES.search(v or "")))]
    return urlunparse(p._replace(query=urlencode(keep, doseq=True)))


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def _follow(url):
    """Follow redirects one hop at a time while they stay on a middle-man host; stop at the employer's site
    without loading it (some career sites block scripts)."""
    opener = urllib.request.build_opener(_NoRedirect)
    for _ in range(6):
        req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
        try:
            with opener.open(req, timeout=TIMEOUT) as r:
                body = r.read(400000).decode("utf-8", "replace")
                m = re.search(r'http-equiv=["\']refresh["\'][^>]*url=([^"\'>]+)', body, re.I) or \
                    re.search(r'window\.location(?:\.href)?\s*=\s*["\']([^"\']+)', body)
                if m and not is_middleman(m.group(1)):
                    return html.unescape(m.group(1))
                return url if not is_middleman(url) else None
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                url = urllib.parse.urljoin(url, e.headers["Location"])
                if not is_middleman(url):
                    return url
                continue
            raise
    return None


def _jobright(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        page = r.read(3000000).decode("utf-8", "replace")
    for key in ("applyLink", "originalUrl", "applyUrl", "jobUrl"):
        m = re.search(r'\\?"%s\\?"\s*:\s*\\?"(https?:[^"\\]+(?:\\u0026[^"\\]+)*)' % key, page)
        if m:
            link = json.loads('"%s"' % m.group(1).replace('"', ""))
            if not is_middleman(link):
                return link
    return None


def resolve(url):
    """-> the employer's own link (cleaned), or None if it could not be found right now."""
    if not url:
        return None
    base = url.split("?")[0].split("#")[0]
    if base in MANUAL:
        return clean(MANUAL[base])
    if not is_middleman(url):
        return clean(url)
    h = host(url)
    try:
        real = _jobright(url) if "jobright" in h else _follow(url)
    except Exception:  # noqa: BLE001 - a link we cannot resolve keeps its old value; retried next run
        return None
    return clean(real) if real else None
