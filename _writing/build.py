"""Build the blog index and render published Markdown posts."""

from dataclasses import dataclass
from datetime import date
from html import escape
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib


WRITING_ROOT = Path(__file__).resolve().parent
PUBLISHED_SOURCE = WRITING_ROOT / "posts"
BLOG = WRITING_ROOT.parent / "blog"
PUBLISHED_OUTPUT = BLOG / "posts"
BLOG_TITLE = "Technical Blogs"
WRITING_DESCRIPTION = "Technical notes on data agents, language models, and machine learning systems."


@dataclass(frozen=True)
class Post:
    slug: str
    title: str
    date: date
    summary: str
    markdown: str

    @property
    def date_markup(self):
        label = f"{self.date:%B} {self.date.day}, {self.date.year}"
        return f'<time datetime="{self.date.isoformat()}">{label}</time>'


def read_post(path):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", path.stem):
        raise ValueError(f"{path.name} must use a lowercase, hyphenated filename.")

    start, opening, remainder = path.read_text(encoding="utf-8").partition("+++\n")
    metadata, closing, markdown = remainder.partition("\n+++\n")
    if start or not opening or not closing or not markdown.strip():
        raise ValueError(f"{path.name} needs a metadata block between +++ lines and an article body.")

    fields = tomllib.loads(metadata)
    title = fields.get("title")
    published = fields.get("date")
    summary = fields.get("summary")
    if not isinstance(title, str) or not title.strip():
        raise ValueError(f"{path.name} needs a non-empty title.")
    if not isinstance(summary, str) or not summary.strip():
        raise ValueError(f"{path.name} needs a non-empty summary.")
    if type(published) is not date:
        raise ValueError(f"{path.name} needs an unquoted publication date in YYYY-MM-DD form.")

    return Post(path.stem, title.strip(), published, summary.strip(), markdown)


def page(title, description, content, root, blog):
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(description)}">
  <title>{escape(title)} | Jiani Zhang</title>
  <link rel="stylesheet" href="{root}assets/site.css">
  <link rel="stylesheet" href="{blog}blog.css">
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to content</a>
  <header class="site-header">
    <div class="shell header-inner">
      <a class="wordmark" href="{root}">Jiani Zhang</a>
      <nav aria-label="Main navigation">
        <a href="{root}#research">Research</a>
        <a href="{root}#publications">Publications</a>
        <a href="{root}#about">About</a>
        <a href="{blog}" aria-current="page">{BLOG_TITLE}</a>
      </nav>
    </div>
  </header>
  <main id="main-content">
{content}
  </main>
  <footer class="site-footer">
    <div class="shell footer-inner">
      <a href="{root}">Jiani Zhang</a>
      <a href="https://scholar.google.com/citations?user=CBmDAOEAAAAJ&amp;hl=en">Google Scholar</a>
    </div>
  </footer>
</body>
</html>
"""


def index_page(posts):
    if posts:
        entries = "\n".join(
            f"""        <li>
          <div class="writing-date">{post.date_markup}</div>
          <h2><a href="posts/{post.slug}.html">{escape(post.title)}</a></h2>
          <p>{escape(post.summary)}</p>
        </li>"""
            for post in posts
        )
        listing = f'      <ul class="writing-list">\n{entries}\n      </ul>'
    else:
        listing = '      <p class="writing-empty">No posts published yet.</p>'

    content = f"""    <header class="writing-hero">
      <div class="shell">
        <h1>{BLOG_TITLE}</h1>
        <p>{WRITING_DESCRIPTION}</p>
      </div>
    </header>
    <div class="shell writing-index">
{listing}
    </div>"""
    return page(BLOG_TITLE, WRITING_DESCRIPTION, content, "../", "./")


def article_page(post, pandoc):
    result = subprocess.run(
        [
            pandoc,
            "--from=markdown-raw_html-native_divs-native_spans-raw_attribute",
            "--to=html5",
            "--no-highlight",
            "--mathml",
            "--wrap=none",
        ],
        input=post.markdown,
        text=True,
        capture_output=True,
    )
    if result.returncode:
        raise ValueError(f"Could not render {post.slug}.md: {result.stderr.strip()}")

    content = f"""    <article class="shell writing-article">
      <header class="article-heading">
        <a class="writing-back" href="../">All technical blogs</a>
        <p class="writing-date">{post.date_markup}</p>
        <h1>{escape(post.title)}</h1>
        <p class="article-summary">{escape(post.summary)}</p>
      </header>
      <div class="article-body">
{result.stdout}      </div>
    </article>"""
    return page(post.title, post.summary, content, "../../", "../")


def build():
    posts = [read_post(path) for path in sorted(PUBLISHED_SOURCE.glob("*.md"))]
    posts.sort(key=lambda post: post.date, reverse=True)
    articles = {}
    if posts:
        pandoc = shutil.which("pandoc")
        if not pandoc:
            raise ValueError("Install Pandoc before building posts: https://pandoc.org/installing.html")
        articles = {f"{post.slug}.html": article_page(post, pandoc) for post in posts}

    PUBLISHED_OUTPUT.mkdir(parents=True, exist_ok=True)
    for filename, markup in articles.items():
        (PUBLISHED_OUTPUT / filename).write_text(markup, encoding="utf-8")
    for previous in PUBLISHED_OUTPUT.glob("*.html"):
        if previous.name not in articles:
            previous.unlink()
    (BLOG / "index.html").write_text(index_page(posts), encoding="utf-8")
    print(f"Built {BLOG_TITLE} with {len(articles)} published {'post' if len(articles) == 1 else 'posts'}.")


if __name__ == "__main__":
    try:
        build()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
