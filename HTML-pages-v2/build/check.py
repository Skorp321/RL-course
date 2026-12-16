from playwright.sync_api import sync_playwright
from pathlib import Path
import re,os
root=Path(__file__).resolve().parents[1]
files=list(root.rglob('*.html'))
for f in files:
 for s in re.findall('(?:src|href)="([^"]+)"',f.read_text('utf8')):
  if not s.startswith(('http','#','mailto','data:')) and not (f.parent/s.split('#')[0]).exists():print('link',f.name,s[:70])
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True)
 p=b.new_page(viewport=dict(width=1440,height=920))
 p.on('pageerror',lambda e:print('ERROR',p.url,e))
 for f in files:
  p.goto(f.as_uri())
  if 'modules' in f.parts:
   if not p.locator('.katex').count() or p.locator('fieldset').count()!=4 or not p.locator('svg polyline').count():print('missing',f.name)
   p.locator('.experiment button').nth(1).click()
   p.locator('.experiment button').nth(2).click()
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
