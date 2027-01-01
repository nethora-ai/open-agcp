"""Run python site/build.py /tmp/mermaid.js from the repository root."""
import base64, gzip, hashlib, html, json, re, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

spec = Path('specification/OpenAGCP-SPEC-v1.1.0-draft.md')
repo = 'https://github.com/nethora-ai/open-agcp'
source = subprocess.check_output(['pandoc','-f','gfm','-t','html5','--wrap=none',spec],text=True)
source = source[source.index('<h2 id="1-'):]
source = source.replace('href="../',f'href="{repo}/blob/main/')
mermaid = Path(sys.argv[1])
assert hashlib.sha256(mermaid.read_bytes()).hexdigest() == '07e37dfa97b337ccc85365d57eddf99b9706f09db3b59b260d0333b23b343c4b'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium')
    page = browser.new_page()
    page.add_script_tag(path=mermaid)
    page.evaluate("""mermaid.initialize({startOnLoad:false,theme:'base',htmlLabels:false,
        themeVariables:{primaryColor:'#e1f7ef',primaryBorderColor:'#219876',lineColor:'#58706d'}})""")
    def diagram(match):
        code = html.unescape(match[1])
        svg = page.evaluate("async ([id,src])=>(await mermaid.render(id,src)).svg",['diagram'+str(match.start()),code])
        return '<figure>'+svg+'</figure>'
    source = re.sub('<pre class="mermaid"><code>(.*?)</code></pre>',diagram,source,flags=re.S)
    browser.close()
nav = ''
for key,num,title in re.findall('<h2 id="([^"]+)">(\\d+)\\. (.*?)</h2>',source):
    nav += f'<a href="#{key}"><span>{num.zfill(2)}</span>{title}</a>\n'
    source = source.replace(f'>{num}. {title}</h2>',f'><small>{num.zfill(2)}</small>{title}</h2>')
assert nav.count('<a ') == 19
source = source.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
logo = "data:image/svg+xml;base64," + base64.b64encode(Path("site/openagcp.svg").read_bytes()).decode()
document = Path('site/index.html').read_text().replace('NAVIGATION',nav).replace('DOCUMENT',source).replace('REPO',repo).replace("LOGO_URI",logo)
Path('/tmp/index.html').write_text(document)
packed = base64.b64encode(gzip.compress(document.encode(),mtime=0)).decode()
Path('/tmp/worker.js').write_text(Path('site/worker.js').read_text().replace('PACKED',packed))
