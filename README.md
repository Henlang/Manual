# The Hen Manual

The manual of the Hen programming language, version 0.1.0 (a work in
progress). Read it online at <https://henlang.github.io/Manual/>.

Found a mistake, or a problem with the compiler? Open an issue:
<https://github.com/Henlang/Manual/issues>.

## Building it

Python 3.10 or later:

```
python -m pip install -r requirements.txt
python -m sphinx -b html . _build/html
```

Open `_build/html/index.html`. On Windows, `make.bat html` does the same;
elsewhere, `make html`.

## Publishing (GitHub Pages)

`.github/workflows/pages.yml` builds the manual on every push to `main` and
publishes it to GitHub Pages. A pull request is built too, to check it,
but not published. Warnings fail the build.

To turn it on, once:

1. On GitHub, open the repository's **Settings**, then **Pages**.
2. Under **Build and deployment**, set **Source** to **GitHub Actions**.
3. Push to `main`, or open **Actions**, choose **Build and publish the
   manual**, and **Run workflow**.

The site is at `https://henlang.github.io/Manual/`. The **Actions** tab
shows each run; a red mark means the build failed, and its log says why.

On a private repository, GitHub Pages needs a paid plan; once the
repository is public it is free.

## License

The manual is © 2026 Alrick Grandison (Algodal). You may read it, build it
and use its examples; see [LICENSE.md](LICENSE.md) for the full terms.
