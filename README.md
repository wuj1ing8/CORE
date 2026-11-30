# CORE++

Research project page for **Conflict-Oriented Reasoning for General Multimodal Manipulation Detection and Beyond** and CAC+.

Website: https://wuj1ing8.github.io/CORE/

## Website contents

- Framework and corpus overview with manuscript figures.
- Ten experimental tables and an interactive few-sample comparison across four benchmarks.
- Paper, project repository, and verified Google Scholar author links.

## Publishing

The website is static and requires no build or dependencies. In repository **Settings → Pages**, select **GitHub Actions** as the source. Pushing to `main` runs the included deployment workflow.

Edit `index.html` for page content, `styles.css` for styling, `experiments-data.js` for experimental values, and `app.js` for interactive behavior. Keep figures, fonts, and the manuscript in `assets/`.

Project repository: https://github.com/shen8424/CORE

Visual layout reference: https://0112hy.github.io/OmniFakeWeb/

## Latest manuscript synchronization

Updated from the author-provided LaTeX archive on 2026-11-30. The website retains the author order and verified Scholar links, refreshes the abstract and method description, uses the updated dataset/framework figures, and adds the supplied time-sensitive news examples.

The prompting comparison reports CORE++ DGM⁴ accuracy as 61.0, and the standard CPT-volume setting is 29k. Other displayed numerical values were rechecked against active LaTeX table rows. Source experiments still marked as pending updates are not added to the public result tables.

The downloadable 22-page PDF is compiled from this archive. Only typographic punctuation was made compatible with the local TeX engine in a separate build copy; the original source archive is preserved. Existing draft notes and unresolved references in the manuscript are retained.

To synchronize the ten result tables from a future extracted manuscript, run `python scripts/update-experiments.py <paper-directory>` and review the reported changes. This extractor assumes the current method-row order, so source row reordering requires review. Run `python scripts/check-site.py` to check rendered values, selectors, and responsive layout (requires BeautifulSoup and Playwright with Microsoft Edge).
