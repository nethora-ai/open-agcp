# Publishing openagcp.org

Run from the project root on Linux with Pandoc, Python 3, Playwright and Chromium at `/usr/bin/chromium`.

```sh
curl -fsSL https://cdn.jsdelivr.net/npm/mermaid@11.12.0/dist/mermaid.min.js -o /tmp/mermaid.js
python site/build.py /tmp/mermaid.js
```

The build verifies the Mermaid bundle and renders both diagrams locally. Preview
`/tmp/index.html` and upload `/tmp/worker.js` as the main ES module of the
`openagcp-reference` Cloudflare Worker. The custom domains are openagcp.org
and www.openagcp.org. Rebuild and redeploy after changing the draft.
