from playwright.sync_api import sync_playwright
from pathlib import Path
import re,html,os
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(channel=os.environ.get('RL_COURSE_BROWSER','msedge'),headless=True)
 p=b.new_page()
 p.add_script_tag(path=str(root/'assets/vendor/katex.min.js'))
 for f in root.glob('modules/*/*.html'):
  s=f.read_text('utf8')
  def render(m):
   tex=html.unescape(m[1])
   return '<div class="math rendered">'+p.evaluate('t=>katex.renderToString(t,{displayMode:true})',tex)+'</div>'
  f.write_text(re.sub('<div class=math>(.*?)</div><noscript>.*?</noscript>',render,s),encoding='utf8')
 b.close()
