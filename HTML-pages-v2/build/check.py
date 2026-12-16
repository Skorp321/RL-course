from playwright.sync_api import sync_playwright
from pathlib import Path
import html,os,re
root=Path(__file__).resolve().parents[1]
files=list(root.rglob('*.html'))
for f in files:
 for s in re.findall('(?:src|href)="([^"]+)"',f.read_text('utf8')):
  if not s.startswith(('http','#','mailto','data:')) and not (f.parent/s.split('#')[0]).exists():print('link',f.name,s[:70])
# Check the lesson body in route order. Navigation intentionally lists future lessons.
known_terms=set()
for lesson in sorted(root.glob('modules/*/*.html')):
 main=lesson.read_text('utf8').split('<main>',1)[1].split('</main>',1)[0]
 content=main.split('<footer>',1)[0]
 definitions=content.split('<h2>Термины</h2>',1)[1].split('</section>',1)[0]
 known_terms.update(map(html.unescape,re.findall(r'<b>(.*?)</b>',definitions)))
 options=set(map(html.unescape,re.findall(r'<button data-right="[01]">(.*?)</button>',content)))
 assert options<=known_terms, (lesson, options-known_terms)
 if 'REINFORCE' not in known_terms:
  assert not re.search(r'\breinforce\b',content,re.IGNORECASE), lesson

with sync_playwright() as pw:
 b=pw.chromium.launch(channel=os.environ.get('RL_COURSE_BROWSER','msedge'),headless=True)
 p=b.new_page(viewport=dict(width=1440,height=920))
 p.on('pageerror',lambda e:print('ERROR',p.url,e))
 for f in files:
  p.goto(f.as_uri())
  if 'modules' in f.parts:
   assert p.locator('.katex').count() and p.locator('fieldset').count()==4, f
   for experiment in p.locator('.experiment').all():
    assert experiment.locator('svg polyline').count()==1, f
    experiment.get_by_role('button',name='+ шаг',exact=True).click()
    experiment.get_by_role('button',name='Сброс',exact=True).click()
   p.locator('fieldset button').first.click()
   if p.locator('.katex-error').count():print('math',f.name)
  if f.name=='index.html':assert p.locator('.grid a').count()==45
  if 'labs' not in f.parts:
   p.set_viewport_size(dict(width=390,height=844))
   if p.evaluate('document.documentElement.scrollWidth>390'):print('overflow',f.name)
   p.set_viewport_size(dict(width=1440,height=920))
 print('loaded',len(files))
 p.goto((root/'index.html').as_uri())
 p.locator('#resume').click()
 p.locator('#finish').click()
 p.locator('footer a').click()
 print('progress',p.locator('#count').inner_text())
 p.locator('header input').fill('GAE')
 print('search',p.locator('#results a').count())
 p.locator('#theme').click()
 print('theme',p.locator('body').get_attribute('class'))
 b.close()
