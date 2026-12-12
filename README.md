# Website

The source of https://www.rohailtaimour.com: plain HTML and one stylesheet, in
`site/`. New posts are written in Markdown, in `posts/`, and a script makes
their pages. The pages are committed, so a deploy builds nothing.

## Write a post

1. Write `posts/my-post.md`. Its name is the post's address, `/my-post/`:

   ```markdown
   ---
   title: "My post: quotes are needed if there's a colon"
   date: 2026-12-31
   description: One sentence for search results and link previews.
   ---

   The text, with **bold** and [links](https://example.com).

   ## A heading

   ![What the photo shows](photo.jpg "An optional caption")
   ```

2. Put its images in `site/my-post/`.
3. Make the page and add it to the homepage list (needs pandoc):

   ```bash
   tools/build-posts.py
   ```

Run the script again after each edit, and commit the Markdown and the page
together. Edit the Markdown, not the page: the next run overwrites the page.

The posts from before 2026-12 have no Markdown file. Edit their HTML in `site/`.
A change to the header or footer goes in `tools/post-template.html` and in those
pages.

To see it, serve `site/` with any web server, for example
`python3 -m http.server --directory site`, and open http://localhost:8000.

## Check it

```bash
tools/check-site.sh        # links, anchors and images resolve; no phone number
tools/check-spelling.sh    # needs aspell; names go in tools/spelling-words.txt
```

Turn on the commit hook once per clone. It stops credentials and personal data
from being committed:

```bash
git config core.hooksPath tools/hooks
```

Photos can carry the place they were taken, which no check looks for. Remove it
first with
`exiftool -all= --icc_profile:all -tagsfromfile @ -Orientation photo.jpg` (it
keeps the photo upright and its colours right).

## Release

Merging to `main` publishes nothing. A release does:

```bash
tools/release.sh minor     # or patch, major; add --dry-run to only look
```

It needs an up-to-date `main` that has passed CI. If the live site doesn't
match the release, the previous release is restored.

## CV

`/uploads/resume.pdf` is a copy of the PDF in the latest release of
[markdown-cv](https://github.com/roumail/markdown-cv/releases/latest). A new CV
goes live with the next release here. To publish one without other changes,
deploy the current release again:

```bash
gh workflow run deploy.yml -f tag=v1.0.0
```
