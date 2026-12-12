#!/usr/bin/env python3
"""Turn posts/*.md into pages in site/, and list them on the homepage.

  tools/build-posts.py

posts/my-post.md becomes site/my-post/index.html. Its images go next to that
page, in site/my-post/. Needs pandoc: brew install pandoc, or apt-get install
pandoc. Posts without a Markdown file are left alone.
"""
import datetime
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = ROOT / "site/index.html"
TEMPLATE = ROOT / "tools/post-template.html"


class PostError(Exception):
    pass


def human_date(iso):
    try:
        day = datetime.datetime.strptime(iso, "%Y-%m-%d")
    except ValueError:
        raise PostError(f"date must look like 2026-12-31, not '{iso}'")
    return f"{day.day} {day:%B %Y}"


def image_size(image):
    if not image.is_file():
        raise PostError(f"image missing: put it at {image.relative_to(ROOT)}")
    info = subprocess.run(["file", "-b", str(image)], capture_output=True, text=True).stdout
    sizes = re.findall(r"\b(\d+) ?x ?(\d+)\b", info)
    if not sizes:
        return ""
    width, height = sizes[-1]  # a JPEG lists its density first
    if re.search(r"orientation=(upper-right|lower-left)", info):  # stored sideways
        width, height = height, width
    return f' width="{width}" height="{height}"'


def figure(tag, folder):
    """An image on its own line: sized, loaded lazily, its title as caption."""
    attr = dict(re.findall(r'(\w+)="([^"]*)"', tag))
    size = "" if re.match(r"https?:|/", attr["src"]) else image_size(folder / attr["src"])
    caption = f'<figcaption>{attr["title"]}</figcaption>\n' if attr.get("title") else ""
    return (f'<figure>\n<img src="{attr["src"]}" alt="{attr.get("alt", "")}"{size}'
            f' loading="lazy">\n{caption}</figure>')


def build(source, plain_code):
    slug = source.stem
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        raise PostError("name the file with lowercase letters, digits and hyphens: it's the address")
    run = subprocess.run(
        ["pandoc", "-f", "gfm+smart", "-t", "html5", "--wrap=none", plain_code,
         f"--template={TEMPLATE}", str(source)],
        capture_output=True, text=True, encoding="utf-8")
    if run.returncode:
        raise PostError(run.stderr.strip())
    page = run.stdout

    title = re.search(r"<h1>(.*?)</h1>", page).group(1)
    date = re.search(r'<time datetime="(.*?)">', page).group(1)
    description = re.search(r'name="description" content="(.*?)">', page).group(1)
    for name, value in (("title", title), ("date", date), ("description", description)):
        if not value:
            raise PostError(f"no {name} at the top")
    time = f'<time datetime="{date}">{human_date(date)}</time>'
    page = page.replace(f'<time datetime="{date}">{date}</time>', time, 1)

    folder = ROOT / "site" / slug
    page = re.sub(r"<p>(<img [^>]*>)</p>", lambda m: figure(m.group(1), folder), page)
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(page, encoding="utf-8")
    return slug, date, f'  <li><a href="/{slug}/">{title}</a> {time}</li>\n'


def list_on_homepage(posts):
    """Put each post in the homepage list, newest first."""
    home = HOME.read_text(encoding="utf-8")
    start = home.index('<ul class="posts">\n') + len('<ul class="posts">\n')
    end = home.index("</ul>", start)
    items = home[start:end].splitlines(keepends=True)

    def date_of(item):
        return re.search(r'datetime="(.*?)"', item).group(1)

    for slug, date, entry in posts:
        listed = [i for i, item in enumerate(items) if f'href="/{slug}/"' in item]
        if listed and date_of(items[listed[0]]) == date:
            items[listed[0]] = entry  # same place, perhaps a new title
            continue
        items = [item for i, item in enumerate(items) if i not in listed]
        place = next((i for i, item in enumerate(items) if date_of(item) <= date), len(items))
        items.insert(place, entry)
    HOME.write_text(home[:start] + "".join(items) + home[end:], encoding="utf-8")


def main():
    try:
        options = subprocess.run(["pandoc", "--help"], capture_output=True, text=True).stdout
    except FileNotFoundError:
        sys.exit("build-posts: pandoc isn't installed")
    # Renamed in newer pandoc versions.
    plain_code = ("--syntax-highlighting=none" if "--syntax-highlighting" in options
                  else "--no-highlight")
    posts, failed = [], False
    for source in sorted((ROOT / "posts").glob("*.md")):
        try:
            posts.append(build(source, plain_code))
            print(f"  site/{source.stem}/index.html")
        except PostError as error:
            print(f"  ✗ posts/{source.name}: {error}", file=sys.stderr)
            failed = True
    list_on_homepage(posts)
    if failed:
        sys.exit(1)
    print(f"posts: {len(posts)} built")


if __name__ == "__main__":
    main()
