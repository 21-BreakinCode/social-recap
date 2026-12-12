"""Download the first image of each post to <out_dir>/media/<id>.jpg, then read the text on
highlight frames that have no caption with Apple Vision (ocr.swift). Updates posts.json in place.

Usage: python3 -I fetch_media.py <out_dir>
"""
import concurrent.futures
import json
import pathlib
import subprocess
import sys
import urllib.request

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent
OCR_BATCH = 40


def download(url, target):
    if target.exists() and target.stat().st_size > 0:
        return
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        target.write_bytes(response.read())


def ocr_lines(images):
    results = {}
    for start in range(0, len(images), OCR_BATCH):
        chunk = [str(path) for path in images[start:start + OCR_BATCH]]
        output = subprocess.run(["swift", str(SCRIPTS_DIR / "ocr.swift"), *chunk], capture_output=True, text=True, check=True).stdout
        for line in output.splitlines():
            row = json.loads(line)
            results[row["path"]] = row["lines"]
    return results


def main(out_dir):
    out_dir = pathlib.Path(out_dir)
    data = json.loads((out_dir / "posts.json").read_text())
    media_dir = out_dir / "media"
    media_dir.mkdir(exist_ok=True)
    jobs = {post["id"]: (post["media"][0], media_dir / f"{post['id']}.jpg") for post in data["posts"] if post["media"]}
    failures = []
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        futures = {pool.submit(download, url, target): post_id for post_id, (url, target) in jobs.items()}
        for future in concurrent.futures.as_completed(futures):
            if future.exception():
                failures.append(f"{futures[future]}: {future.exception()}")

    needs_ocr = [post for post in data["posts"] if post["source"] == "highlight" and not post["text"] and (media_dir / f"{post['id']}.jpg").exists()]
    lines_by_path = ocr_lines([media_dir / f"{post['id']}.jpg" for post in needs_ocr]) if needs_ocr else {}
    posts = [post | {"text": "\n".join(lines_by_path.get(str(media_dir / f"{post['id']}.jpg"), []))} if post in needs_ocr else post
             for post in data["posts"]]
    (out_dir / "posts.json").write_text(json.dumps(data | {"posts": posts}, ensure_ascii=False, indent=1))
    print(json.dumps({"downloaded": len(jobs) - len(failures), "failed": failures[:5], "ocr_frames": len(needs_ocr)}))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
