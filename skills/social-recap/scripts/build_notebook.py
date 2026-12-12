"""Build the recap notebook (index.html, numbers.html, timeline.html) from posts.json and stats.json.

Usage: python3 -I build_notebook.py <out_dir>
The page language follows the posts: Traditional Chinese labels when most letters are CJK, English otherwise.
"""
import datetime
import html
import json
import pathlib
import shutil
import sys

ASSETS_DIR = pathlib.Path(__file__).resolve().parent.parent / "assets"
CJK_LABEL_THRESHOLD = 0.3
EXCERPT_CHARS = 280
COVER_PHOTO_COUNT = 1

LABELS = {
    "en": {
        "lang": "en", "stamp": "Recap", "cover": "Cover", "numbers": "Numbers", "timeline": "Timeline",
        "lede": "{total} posts between {start} and {end}: {parts}.", "lede_last_join": " and ", "lede_join": ", ",
        "lede_parts": {"ig": "{n} Instagram posts", "highlight": "{n} story highlight frames", "threads": "{n} Threads posts"},
        "total": "Posts in this range", "active": "Days with at least one post, of {days}", "streak": "Longest run of days in a row",
        "busiest": "Most posts in one day ({date})", "night": "Share posted between 10 pm and 4 am", "length": "Average caption length, in characters",
        "hours": "Posts by hour of day", "weekdays": "Posts by day of week", "weekday_names": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "words": "Words used most", "words_note": "The {n} words used most in captions, Threads posts and the text on story frames. A bigger, darker word means more uses. Filler words are removed. Point at a word to see its count.",
        "list": "Show all {n} words as a list", "tags": "Hashtags used most", "no_image": "text only", "open": "Open post",
        "foot": "Built by the social-recap skill from public posts. Times use the time zone of the computer that built it.",
        "source": {"ig": "Instagram", "highlight": "Highlight", "threads": "Threads"},
        "card_when": "A look back · {start} → {end}", "card_posts": "posts", "card_days": "active days", "card_streak": "days in a row",
        "card_night": "posted 10\u00a0pm–4\u00a0am", "card_cloud": "The word used most: {word}, {n} times", "card_cta": "Open the notebook ↓",
        "card_foot": "Full notebook · link in bio",
    },
    "zh": {
        "lang": "zh-Hant", "stamp": "回顧", "cover": "封面", "numbers": "數字", "timeline": "時間軸",
        "lede": "{start} 到 {end} 共 {total} 則：{parts}。", "lede_last_join": "、", "lede_join": "、",
        "lede_parts": {"ig": "Instagram 貼文 {n} 篇", "highlight": "精選動態 {n} 格", "threads": "Threads {n} 篇"},
        "total": "這段期間的貼文", "active": "有發文的天數（共 {days} 天）", "streak": "最長連續發文天數",
        "busiest": "單日最多貼文（{date}）", "night": "晚上 10 點到凌晨 4 點發文的比例", "length": "文案平均字數",
        "hours": "每個小時的發文數", "weekdays": "星期幾的發文數", "weekday_names": ["一", "二", "三", "四", "五", "六", "日"],
        "words": "最常用的詞", "words_note": "文案、Threads 和精選動態畫面文字中最常用的 {n} 個詞。字越大、顏色越深，用得越多。已移除虛詞。指向一個詞可以看次數。",
        "list": "用清單看全部 {n} 個詞", "tags": "最常用的標籤", "no_image": "純文字", "open": "開啟貼文",
        "foot": "由 social-recap 技能從公開貼文產生。時間使用產生它的電腦所在時區。",
        "source": {"ig": "Instagram", "highlight": "精選動態", "threads": "Threads"},
        "card_when": "回顧 · {start} → {end}", "card_posts": "則貼文", "card_days": "天有發文", "card_streak": "天連續發文",
        "card_night": "深夜 10 點到 4 點發文", "card_cloud": "最常用的詞是「{word}」，{n} 次", "card_cta": "翻開筆記本 ↓",
        "card_foot": "完整筆記本 · 連結在個人檔案",
    },
}


def lede_text(labels, stats):
    """Names only the sources that have posts, so a profile with no highlights reads cleanly."""
    parts = [labels["lede_parts"][source].format(n=n) for source, n in stats["by_source"].items() if n]
    joined = labels["lede_last_join"].join([labels["lede_join"].join(parts[:-1]), parts[-1]]) if len(parts) > 1 else "".join(parts)
    return labels["lede"].format(total=stats["total"], start=stats["start"], end=stats["end"], parts=joined)


def esc(value):
    return html.escape(str(value), quote=True)


def post_url(post, stats):
    if post["source"] == "ig":
        return f"https://www.instagram.com/p/{post['id']}/"
    if post["source"] == "threads":
        return f"https://www.threads.com/@{stats['handle_threads']}/post/{post['id']}"
    return None


def bar_chart(values, labels, title):
    width, height, top, bottom = 1000, 240, 24, 34
    slot = width / len(values)
    peak = max(values) or 1
    bars = []
    for index, (value, label) in enumerate(zip(values, labels)):
        bar_height = (height - top - bottom) * value / peak
        x, y = index * slot + slot * 0.18, height - bottom - bar_height
        bars.append(f'<rect class="bar" x="{x:.1f}" y="{y:.1f}" width="{slot * 0.64:.1f}" height="{bar_height:.1f}" rx="4" fill="#2350c8"><title>{esc(label)}: {value}</title></rect>')
        if value:
            bars.append(f'<text class="val" x="{x + slot * 0.32:.1f}" y="{y - 6:.1f}" text-anchor="middle">{value}</text>')
        bars.append(f'<text x="{x + slot * 0.32:.1f}" y="{height - 12}" text-anchor="middle">{esc(label)}</text>')
    return f'<div class="chart"><h3>{esc(title)}</h3><svg viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">{"".join(bars)}</svg></div>'


def page(labels, current, title, body, extra_head=""):
    tabs = "".join(
        f'<a class="t-{key}" href="{href}"{" aria-current=\"page\"" if key == current else ""}>{esc(labels[name])}</a>'
        for key, href, name in (("home", "index.html", "cover"), ("numbers", "numbers.html", "numbers"), ("timeline", "timeline.html", "timeline")))
    return f"""<!DOCTYPE html>
<html lang="{labels['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<link rel="icon" href="data:,">
<link rel="stylesheet" href="notebook.css">
<link rel="stylesheet" href="recap.css">
{extra_head}</head>
<body>
<nav class="tabs" aria-label="Notebook sections">{tabs}</nav>
{body}
<footer class="foot wrap" style="padding-left:clamp(20px,5vw,56px);padding-right:clamp(20px,5vw,72px)"><span>{esc(labels['foot'])}</span></footer>
</body>
</html>
"""


def build_index(stats, posts, labels, handle):
    photo_post = next((p for p in posts if p["source"] == "ig" and p["media"]), next((p for p in posts if p["media"]), None))
    photo = (f'<figure class="photo"><img src="media/{esc(photo_post["id"])}.jpg" alt="{esc(photo_post["text"][:120])}">'
             f'<figcaption>{esc(photo_post["date"][:10])}</figcaption></figure>') if photo_post else ""
    lede = lede_text(labels, stats)
    body = f"""<header class="cover">
  <div class="stamp stampin">{esc(labels['stamp'])}</div>
  <div class="text">
    <p class="when">{esc(stats['start'])} – {esc(stats['end'])}</p>
    <h1>@{esc(handle)}</h1>
    <p class="lede">{esc(lede)}</p>
    <div class="stats">
      <div class="stat"><b id="post-total">{stats['total']}</b><span>{esc(labels['total'])}</span></div>
      <div class="stat"><b>{stats['active_days']}</b><span>{esc(labels['active'].format(days=stats['days_in_range']))}</span></div>
      <div class="stat"><b>{stats['longest_streak']}</b><span>{esc(labels['streak'])}</span></div>
    </div>
  </div>
  {photo}
</header>"""
    return page(labels, "home", f"@{handle} · {stats['start']} – {stats['end']}", body)


def build_numbers(stats, labels, handle):
    words = stats["top_words"]
    tags = "".join(f"<li>#{esc(t['tag'])} · {t['n']}</li>" for t in stats["top_tags"])
    word_list = "".join(f"<li><b>{esc(w['word'])}</b> {w['n']}</li>" for w in words)
    busiest = stats["busiest_day"]
    body = f"""<section id="numbers"><div class="wrap">
  <div class="stamp stampin" style="position:relative;top:0;float:right">{esc(labels['stamp'])}</div>
  <h2>{esc(labels['numbers'])}</h2>
  <div class="stats">
    <div class="stat"><b>{stats['total']}</b><span>{esc(labels['total'])}</span></div>
    <div class="stat"><b>{busiest['count']}</b><span>{esc(labels['busiest'].format(date=busiest['date'] or '-'))}</span></div>
    <div class="stat"><b>{round(stats['night_share'] * 100)}%</b><span>{esc(labels['night'])}</span></div>
    <div class="stat"><b>{stats['active_days']}</b><span>{esc(labels['active'].format(days=stats['days_in_range']))}</span></div>
    <div class="stat"><b>{stats['longest_streak']}</b><span>{esc(labels['streak'])}</span></div>
    <div class="stat"><b>{stats['average_text_length']}</b><span>{esc(labels['length'])}</span></div>
  </div>
  {bar_chart(stats['by_hour'], [str(h) for h in range(24)], labels['hours'])}
  {bar_chart(stats['by_weekday'], labels['weekday_names'], labels['weekdays'])}
  <div class="wcloud">
    <h3>{esc(labels['words'])}</h3>
    <p class="muted">{esc(labels['words_note'].format(n=len(words)))}</p>
    <svg id="wcloud-svg" viewBox="0 0 1000 470" role="img" aria-label="{esc(labels['words'])}"></svg>
    <div id="wcloud-tip" class="wcloud-tip" hidden></div>
    <details class="wcloud-list"><summary>{esc(labels['list'].format(n=len(words)))}</summary><ol>{word_list}</ol></details>
  </div>
  {f'<h3 style="margin-top:46px">{esc(labels["tags"])}</h3><ul class="tags">{tags}</ul>' if tags else ''}
</div></section>
<script id="wcloud-data" type="application/json">{json.dumps(words, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="wordcloud.js"></script>"""
    return page(labels, "numbers", f"{labels['numbers']} · @{handle}", body)


def build_timeline(stats, posts, labels, handle, media_dir):
    days = {}
    for post in posts:
        days.setdefault(post["date"][:10], []).append(post)
    sections = []
    for day, day_posts in days.items():
        entries = []
        for post in day_posts:
            image = (f'<img src="media/{esc(post["id"])}.jpg" alt="" loading="lazy">' if (media_dir / f"{post['id']}.jpg").exists()
                     else f'<span class="noimg">{esc(labels["no_image"])}</span>')
            text = post["text"] if len(post["text"]) <= EXCERPT_CHARS else post["text"][:EXCERPT_CHARS] + "…"
            url = post_url(post, stats)
            link = f' <a href="{esc(url)}" rel="noopener">{esc(labels["open"])}</a>' if url else ""
            entries.append(f'<li class="entry" data-source="{post["source"]}"><time>{esc(post["date"][11:16])}</time>{image}'
                           f'<div><span class="chip {post["source"]}">{esc(labels["source"][post["source"]])}</span>{link}<p>{esc(text)}</p></div></li>')
        weekday = labels["weekday_names"][datetime.date.fromisoformat(day).weekday()]
        sections.append(f'<div class="day"><h3>{esc(day)} · {esc(weekday)}</h3><ul class="entries">{"".join(entries)}</ul></div>')
    body = f"""<section id="timeline"><div class="wrap">
  <div class="stamp stampin" style="position:relative;top:0;float:right">{esc(labels['stamp'])}</div>
  <h2>{esc(labels['timeline'])}</h2>
  {''.join(sections)}
</div></section>"""
    return page(labels, "timeline", f"{labels['timeline']} · @{handle}", body)


def build_card(stats, posts, labels, handle):
    """The share card page; scripts/cards.sh renders it as a 9:16 story and a 1:1 post."""
    photo_post = next((p for p in posts if p["source"] == "ig" and p["media"]), next((p for p in posts if p["media"]), None))
    words = stats["top_words"][:40]
    data = {
        "title": f"@{handle}", "when": labels["card_when"].format(start=stats["start"], end=stats["end"]),
        "lede": lede_text(labels, stats),
        "photo": f"../media/{photo_post['id']}.jpg" if photo_post else None,
        "photo_caption": photo_post["date"][:10] if photo_post else "",
        "stats": [[str(stats["total"]), labels["card_posts"]], [str(stats["active_days"]), labels["card_days"]],
                  [str(stats["longest_streak"]), labels["card_streak"]], [f"{round(stats['night_share'] * 100)}%", labels["card_night"]]],
        "cloud_title": labels["card_cloud"].format(word=words[0]["word"], n=words[0]["n"]) if words else "",
        "words": [[w["word"], w["n"]] for w in words], "cta": labels["card_cta"], "foot": labels["card_foot"],
    }
    template = (ASSETS_DIR / "card.html").read_text()
    return template.replace("__LANG__", labels["lang"]).replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))


def main(out_dir):
    out_dir = pathlib.Path(out_dir)
    stats = json.loads((out_dir / "stats.json").read_text())
    posts = json.loads((out_dir / "posts.json").read_text())["posts"]
    labels = LABELS["zh" if stats["cjk_share"] >= CJK_LABEL_THRESHOLD else "en"]
    handle = stats["handle_ig"] if stats["handle_ig"] != "-" else stats["handle_threads"]
    for name in ("notebook.css", "recap.css", "wordcloud.js"):
        shutil.copy(ASSETS_DIR / name, out_dir / name)
    shutil.copytree(ASSETS_DIR / "fonts", out_dir / "fonts", dirs_exist_ok=True)
    (out_dir / "index.html").write_text(build_index(stats, posts, labels, handle))
    (out_dir / "numbers.html").write_text(build_numbers(stats, labels, handle))
    (out_dir / "timeline.html").write_text(build_timeline(stats, posts, labels, handle, out_dir / "media"))
    (out_dir / "share").mkdir(exist_ok=True)
    (out_dir / "share" / "card.html").write_text(build_card(stats, posts, labels, handle))
    print(json.dumps({"pages": ["index.html", "numbers.html", "timeline.html"], "language": labels["lang"], "posts": len(posts)}))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
