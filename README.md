# Jiani Zhang’s personal website

GitHub Pages serves the homepage at [jennyzhang0215.github.io](https://jennyzhang0215.github.io/). Edit `index.html` to update the bio, research highlights, or publications. The shared stylesheet is `assets/site.css`.

To preview locally, run `python3 -m http.server 8000` from the repository root and open [localhost:8000](http://localhost:8000/).

## Publish a technical blog post

1. Copy `_writing/draft-template.md` to `_writing/posts/your-post-slug.md`. Create the directory if needed. Use lowercase letters, digits, and single hyphens in the filename. The filename sets the post URL.
2. Set the title, date, and summary, then write the post in Markdown. Start with `##` for section headings because the page uses the title as its main heading.
3. With Python 3.11+ and [Pandoc](https://pandoc.org/installing.html), run `python3 _writing/build.py`.
4. Preview `/blog/` locally, then commit the Markdown source and the generated files in `blog/` together. GitHub Pages serves the generated HTML after the PR is merged into `main`.

Keep drafts outside `_writing/posts/` until they’re ready to publish. To include an image, save it under `assets/writing/` and use a relative URL such as `../../assets/writing/diagram.png`. Remove a post’s Markdown file and rebuild to remove its generated HTML and index entry.
