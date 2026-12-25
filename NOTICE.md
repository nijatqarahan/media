# Third-party components

| Component | Licence | Where |
|---|---|---|
| pdf-lib 1.17.1 | MIT | `web/lib/pdf-lib.min.js` |
| PDF.js 6.2 (legacy build) | Apache-2.0 | `web/lib/pdfjs/` |
| lamejs (MP3 encoder) | LGPL | `web/lame.min.js` |
| UKIJ and serqut fonts | LGPL (Uyghur Computer Science Association, http://www.ukij.org) | `web/fonts/uy.zip` |
| Alkatip, AlipSoft, iqbal and uyghur-fonts packs | **No redistribution licence is embedded in the files** | `web/fonts/uy.zip` |

**Before you publish the app or make this repository public**, confirm that you may redistribute the fonts in the last row,
or remove them: unzip `web/fonts/uy.zip`, delete those files and the matching rows of the `window.UYFONTS` list in `web/index.html`, zip again.
See `uy/LICENSES.txt` inside the zip for details.
