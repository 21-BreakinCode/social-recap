"""Count what posts.json holds and write stats.json for the notebook pages.

Usage: python3 -I analyze.py <out_dir>
Everything runs on this Mac: words come from Apple NaturalLanguage (tokenize.swift), never from a web service.
"""
import collections
import datetime
import json
import pathlib
import re
import subprocess
import sys
import tempfile

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent
STOP_WORDS_FILE = SCRIPTS_DIR.parent / "assets" / "stopwords.txt"
SOURCES = ("ig", "highlight", "threads")
TOP_WORD_COUNT = 60
TOP_TAG_COUNT = 10
NIGHT_HOURS = {22, 23, 0, 1, 2, 3}
URL_OR_MENTION = re.compile(r"https?://\S+|www\.\S+|@[\w.]+|#\w+")
HASHTAG = re.compile(r"#(\w+)")
NUMBER_ONLY = re.compile(r"^[\d.,:/%-]+$")
CJK = re.compile(r"[㐀-鿿]")


def load_stop_words(path=STOP_WORDS_FILE):
    return {word.lower() for line in path.read_text().splitlines() if not line.startswith("#") for word in line.split()}


def post_datetime(post):
    return datetime.datetime.fromisoformat(post["date"])


def count_by_source(posts):
    return {source: sum(post["source"] == source for post in posts) for source in SOURCES}


def count_by_hour(posts):
    hours = collections.Counter(post_datetime(post).hour for post in posts)
    return [hours[hour] for hour in range(24)]


def count_by_weekday(posts):
    """Monday is index 0."""
    weekdays = collections.Counter(post_datetime(post).weekday() for post in posts)
    return [weekdays[day] for day in range(7)]


def longest_streak(dates):
    """Most consecutive calendar days that each have at least one post."""
    days = sorted(set(dates))
    best = current = 1 if days else 0
    for previous, day in zip(days, days[1:]):
        current = current + 1 if (day - previous).days == 1 else 1
        best = max(best, current)
    return best


def normalize_word(word):
    """Lowercase, straighten curly apostrophes, and drop a possessive 's, so NASA's and NASA’s count as nasa."""
    word = word.lower().replace("\u2019", "'")
    return word[:-2] if word.endswith("'s") else word


def keep_word(word, stop_words):
    if not re.search(r"\w", word) or NUMBER_ONLY.match(word) or word in stop_words:
        return False
    return len(word) >= 2 if CJK.search(word) else len(word) >= 3


def top_words(token_lists, sources, stop_words, limit=TOP_WORD_COUNT):
    """token_lists[i] holds the words of the post whose source is sources[i]."""
    by_source = {source: collections.Counter() for source in SOURCES}
    for tokens, source in zip(token_lists, sources):
        words = (normalize_word(token) for token in tokens)
        by_source[source].update(word for word in words if keep_word(word, stop_words))
    total = sum(by_source.values(), collections.Counter())
    return [{"word": word, "n": n, **{source: by_source[source][word] for source in SOURCES}} for word, n in total.most_common(limit)]


def tokenize(texts):
    with tempfile.TemporaryDirectory() as folder:
        source, target = pathlib.Path(folder) / "texts.json", pathlib.Path(folder) / "tokens.json"
        source.write_text(json.dumps(texts, ensure_ascii=False))
        subprocess.run(["swift", str(SCRIPTS_DIR / "tokenize.swift"), str(source), str(target)], check=True)
        return json.loads(target.read_text())


def main(out_dir):
    out_dir = pathlib.Path(out_dir)
    data = json.loads((out_dir / "posts.json").read_text())
    posts = data["posts"]
    start, end = datetime.date.fromisoformat(data["start"]), datetime.date.fromisoformat(data["end"])
    dates = [post_datetime(post).date() for post in posts]
    per_day = collections.Counter(dates)
    busiest_day, busiest_count = per_day.most_common(1)[0] if per_day else (None, 0)
    texts = [URL_OR_MENTION.sub(" ", post["text"]) for post in posts]
    all_text = "\n".join(post["text"] for post in posts)
    stats = {
        "handle_ig": data["ig"], "handle_threads": data["threads"], "start": data["start"], "end": data["end"],
        "total": len(posts),
        "by_source": count_by_source(posts),
        "days_in_range": (end - start).days + 1,
        "active_days": len(per_day),
        "longest_streak": longest_streak(dates),
        "busiest_day": {"date": busiest_day.isoformat() if busiest_day else None, "count": busiest_count},
        "by_hour": count_by_hour(posts),
        "by_weekday": count_by_weekday(posts),
        "night_share": round(sum(post_datetime(p).hour in NIGHT_HOURS for p in posts) / len(posts), 3) if posts else 0,
        "average_text_length": round(sum(len(p["text"]) for p in posts if p["source"] != "highlight") / max(1, sum(p["source"] != "highlight" for p in posts))),
        "top_tags": [{"tag": tag, "n": n} for tag, n in collections.Counter(t.lower() for t in HASHTAG.findall(all_text)).most_common(TOP_TAG_COUNT)],
        "top_words": top_words(tokenize(texts), [p["source"] for p in posts], load_stop_words()) if posts else [],
        "cjk_share": round(len(CJK.findall(all_text)) / max(1, len(re.findall(r"\w", all_text))), 3),
    }
    (out_dir / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1))
    print(json.dumps({k: stats[k] for k in ("total", "by_source", "active_days", "longest_streak", "busiest_day")} | {"words": len(stats["top_words"])}))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
