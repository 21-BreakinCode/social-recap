"""Turn the raw scrape files into posts.json: one schema, one handle, only dates inside the range.

Usage: python3 -I parse.py <out_dir> <ig_handle|-> <threads_handle|-> <start YYYY-MM-DD> <end YYYY-MM-DD> [sources]
sources is a comma list of posts, highlights, threads (default: all three).
Dates use the local time zone of this machine. The end date is inclusive.
"""
import datetime
import json
import pathlib
import sys

POST_KEYS = ("source", "id", "date", "text", "media")


def iter_media_dicts(node, owner=None):
    """Yield every dict that looks like one post or one story frame (it has an int taken_at and a user).
    A story frame's own user has no username; it takes the user of the reel that holds it."""
    if isinstance(node, dict):
        if isinstance(node.get("items"), list) and isinstance(node.get("user"), dict):
            owner = node["user"]
        own_user = node.get("user")
        user = own_user if isinstance(own_user, dict) and own_user.get("username") else owner
        if isinstance(node.get("taken_at"), int) and user and ("code" in node or "pk" in node):
            yield node | {"user": user}
        for value in node.values():
            yield from iter_media_dicts(value, owner)
    elif isinstance(node, list):
        for value in node:
            yield from iter_media_dicts(value, owner)


def best_image_url(item):
    candidates = (item.get("image_versions2") or {}).get("candidates") or []
    if not candidates and item.get("carousel_media"):
        candidates = (item["carousel_media"][0].get("image_versions2") or {}).get("candidates") or []
    return max(candidates, key=lambda c: c.get("width", 0))["url"] if candidates else None


def to_post(item, source):
    image_url = best_image_url(item)
    return {
        "source": source,
        "id": str(item.get("code") or item.get("pk")),
        "date": datetime.datetime.fromtimestamp(item["taken_at"]).isoformat(timespec="minutes"),
        "text": ((item.get("caption") or {}).get("text") or "").strip(),
        "media": [image_url] if image_url else [],
    }


def in_range(post, start_date, end_date):
    return start_date <= datetime.date.fromisoformat(post["date"][:10]) <= end_date


def load_json_texts(path):
    """A raw file is one JSON document, or a highlight wrapper with a list of JSON bodies."""
    data = json.loads(path.read_text())
    if isinstance(data, dict) and "bodies" in data:
        for body in data["bodies"]:
            # Some Meta responses hold several JSON documents on separate lines.
            for line in body.splitlines():
                if line.strip().startswith("{"):
                    yield json.loads(line)
    else:
        yield data


ALL_SOURCES = "posts,highlights,threads"


def collect(raw_dir, source, handle):
    posts = {}
    for path in sorted(raw_dir.glob("*.json")):
        if path.name == "tray.json":
            continue
        for document in load_json_texts(path):
            for item in iter_media_dicts(document):
                if item["user"].get("username", "").lower() != handle.lower():
                    continue
                post = to_post(item, source)
                posts.setdefault(post["id"], post)
    return list(posts.values())


def main(out_dir, ig_handle, threads_handle, start, end, sources=ALL_SOURCES):
    out_dir = pathlib.Path(out_dir)
    start_date, end_date = datetime.date.fromisoformat(start), datetime.date.fromisoformat(end)
    if start_date > end_date:
        sys.exit("start date is after end date")
    found = []
    chosen = sources.split(",")
    for choice, source, folder, handle in (("posts", "ig", "ig", ig_handle), ("highlights", "highlight", "highlights", ig_handle), ("threads", "threads", "threads", threads_handle)):
        if choice in chosen and handle != "-" and (out_dir / "raw" / folder).is_dir():
            found += collect(out_dir / "raw" / folder, source, handle.lstrip("@"))
    posts = sorted((p for p in found if in_range(p, start_date, end_date)), key=lambda p: p["date"])
    assert all(tuple(p) == POST_KEYS for p in posts), "post schema drifted"
    (out_dir / "posts.json").write_text(json.dumps({"start": start, "end": end, "ig": ig_handle, "threads": threads_handle, "posts": posts}, ensure_ascii=False, indent=1))
    counts = {s: sum(p["source"] == s for p in posts) for s in ("ig", "highlight", "threads")}
    print(json.dumps({"found": len(found), "in_range": len(posts), **counts}))


if __name__ == "__main__":
    if len(sys.argv) not in (6, 7):
        sys.exit(__doc__)
    main(*sys.argv[1:])
