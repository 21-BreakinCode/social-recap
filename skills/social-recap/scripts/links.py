"""Turn pasted profile links into handles: {"ig": "nasa", "threads": "nasa"}. A site with no link is null.

Usage: python3 -I links.py <link> [<link>]
Takes https://www.instagram.com/<handle>/ and https://www.threads.com/@<handle> (threads.net too).
A bare "@handle" or "handle" counts as an Instagram handle.
"""
import json
import re
import sys
from urllib.parse import urlparse

HANDLE = re.compile(r"^[A-Za-z0-9._]{1,30}$")
INSTAGRAM_HOSTS = {"instagram.com", "www.instagram.com", "m.instagram.com"}
THREADS_HOSTS = {"threads.com", "www.threads.com", "threads.net", "www.threads.net"}
INSTAGRAM_NON_PROFILE = {"p", "reel", "reels", "tv", "explore", "accounts", "direct", "stories"}


def site_and_handle(link):
    text = link.strip()
    if not re.match(r"^https?://", text) and "/" not in text:
        handle = text.lstrip("@")
        if not HANDLE.match(handle):
            raise ValueError(f"not a handle: {link}")
        return "ig", handle
    url = urlparse(text if re.match(r"^https?://", text) else "https://" + text)
    host = url.netloc.lower()
    parts = [part for part in url.path.split("/") if part]
    if host in INSTAGRAM_HOSTS:
        if parts[:1] == ["stories"] and len(parts) > 1 and parts[1] != "highlights":
            parts = parts[1:]
        if not parts or parts[0].lower() in INSTAGRAM_NON_PROFILE:
            raise ValueError(f"paste the profile link, not a post or story link: {link}")
        site, handle = "ig", parts[0]
    elif host in THREADS_HOSTS:
        if not parts or not parts[0].startswith("@"):
            raise ValueError(f"paste the profile link, such as https://www.threads.com/@name: {link}")
        site, handle = "threads", parts[0][1:]
    else:
        raise ValueError(f"not an Instagram or Threads link: {link}")
    if not HANDLE.match(handle):
        raise ValueError(f"not a handle: {handle} in {link}")
    return site, handle


def resolve(links):
    handles = {"ig": None, "threads": None}
    for link in links:
        site, handle = site_and_handle(link)
        if handles[site] not in (None, handle):
            raise ValueError(f"two different {site} profiles: {handles[site]} and {handle}")
        handles[site] = handle
    return handles


if __name__ == "__main__":
    if not 1 <= len(sys.argv) - 1 <= 2:
        sys.exit("usage: links.py <link> [<link>]")
    try:
        print(json.dumps(resolve(sys.argv[1:])))
    except ValueError as error:
        sys.exit(str(error))
