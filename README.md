# Website

The source of https://www.rohailtaimour.com: plain HTML and one stylesheet, in
`site/`. There is nothing to build.

## Write a post

1. Copy the folder of an existing post in `site/`. Its name is the post's
   address: `site/my-post/index.html` is served at `/my-post/`.
2. Change the title (in `<title>` and `<h1>`), the description, the date and
   the text. Images go in the same folder.
3. Add the post to the top of the list in `site/index.html`.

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

`/uploads/resume.pdf` is the latest `general-v*` release of the private
`cv-data` repository. A new CV goes live with the next release here. To publish
one without other changes, deploy the current release again:

```bash
gh workflow run deploy.yml -f tag=v1.0.0
```

The deploy reads `cv-data` with the `CV_DATA_TOKEN` secret of the
`github-pages` environment.
