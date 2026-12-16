from pathlib import Path
import re,json,os,zipfile,xml.etree.ElementTree as ET,shutil,random
from html import escape as e
from markdown_it import MarkdownIt
from lessons import experiments, introductions, tree_steps
os.chdir(Path(__file__).resolve().parents[1])
def read(p):return Path(p).read_text('utf-8-sig')
def write(p,s):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,'utf8')
def seq(s):
 for t in filter(None,s.split(',')):
  a,*b=map(int,t.split('-'));yield from range(a,(b or [a])[0]+1)
def xml(f,name):return ET.fromstring(zipfile.ZipFile(f).read(name))
def txt(p):return ''.join(p.itertext()).strip()
lect=[['']]+[[txt(p) for p in xml(f,'word/document.xml').findall('.//{*}body/{*}p')] for f in sorted(Path('../lecture').glob('*.docx'))]
bank=[]
for i in range(1,5):
 for r in xml(next(Path('..').glob('*.xlsx')),f'xl/worksheets/sheet{i}.xml').findall('.//{*}row')[1:]:
  c=[txt(p) for p in r];bank.append((c[0],c[2]+('\n'+c[3] if i==1 else ''),'\n'.join(c[4:6] if i==1 else c[3:4 if i==4 else 5])))
md=MarkdownIt().enable('table')
raw=re.split(r'^### ',read(next(Path('..').glob('05*md'))),flags=re.M)[1:]
F=[None]
for s in raw:
 title,body=s.split('\n',1)
 body=re.sub(r'^\*\*Числовой пример:\*\* нет верифицированного.*$', '',body,flags=re.M)
 body=re.split(r'\n## |\n---',body)[0]
 body=re.sub(r'\n\*\*',r'\n\n**',body)
 F.append((re.sub(r'^\d+\. ','',title),md.render(body)))
from corrections import update,legacy
update(lect,bank,F)
topics=[None]+[s.split('|') for s in read('build/topics').splitlines()]
groups=['Основы RL для LLM','Градиент политики','KL, TRPO и PPO','RLHF и предпочтения','Прямая оптимизация','RLVR и рассуждения','Агенты и инфраструктура','Оценка и проект']
dirs='rl-foundations policy-gradient ppo rlhf dpo rlvr agentic-rl evaluation'.split()
starts=[1,9,16,22,28,33,39,43,46]
ids={};paths={};terms={};links={};texts={}
for i,row in enumerate(topics[1:],1):
 g=next(j for j in range(8) if starts[j]<=i<starts[j+1])
 ids[i]=f'{g+1}.{i-starts[g]+1}';paths[i]=f'modules/0{g+1}-{dirs[g]}/{ids[i]}.html'
 title,part,fs,tex,term,defn,*_=row
 terms.setdefault(term,(i,defn))
 for k in seq(fs):links.setdefault(k,i)
 l,rg=part.split(':')
 texts[i]=''.join('<p>'+e(re.sub(r'\[u\d-[^\]]+\]','',s))+'</p>' for t in filter(None,rg.split(',')) for a,b in [map(int,t.split('-'))] for s in lect[int(l)][a:b] if s)
for s in read('build/terms').splitlines():
 i,t,d=s.split('|');terms[t]=(int(i),d)
problems=read('build/problems').splitlines()
print(len(terms),len(F)-1,len(bank),set(range(1,104))-links.keys())
codes=['import math, torch\nimport torch.nn.functional as F\ntorch.manual_seed(7)\ntorch.set_num_threads(1)\n\n'+c.strip()+'\n' for c in read('build/code').split('@@')]
names='tokens reinforce gae ppo reward dpo grpo evaluation tree transformer'.split()
notes=read('build/notes').splitlines()
for n,c in zip(names,codes):
 write('practice/pytorch/'+n+'.py',c)
 write('practice/notebooks/'+n+'.ipynb',json.dumps(dict(nbformat=4,nbformat_minor=5,metadata={'kernelspec':dict(name='python3',language='python',display_name='Python 3')},cells=[dict(cell_type='code',metadata={},execution_count=None,outputs=[],source=c.splitlines(True),id=n)])))
write('practice/datasets/tasks.json',json.dumps([r[:2] for r in bank],ensure_ascii=False,indent=2))
write('practice/solutions/keys.json',json.dumps(dict((r[0],r[2]) for r in bank),ensure_ascii=False,indent=2))
# Supplementary labs can draw on several lessons, so link them after their last prerequisite.
labs = {
 25: [('u2-kl-token', 'KL по токенам')],
 24: [('u2-bt-rm', 'Модель наград Bradley–Terry')],
 28: [('u3-dpo-loss', 'Функция потерь DPO'), ('u2-reward-overopt', 'Переоптимизация награды')],
 32: [('u3-simpo-length', 'Нормировка длины в SimPO')],
 36: [('u4-grpo-adv', 'Групповое преимущество и RLOO'),
      ('u1-gae', 'GAE и оценки преимущества'),
      ('u1-kl-penalty', 'Регуляризация политики с KL'),
      ('u1-ppo-clip', 'Клиппинг PPO'),
      ('u3-family-map', 'Выбор между методами обучения')],
 37: [('u4-r1-pipeline', 'Этапы обучения DeepSeek-R1')],
 38: [('u4-passatk', 'Расчёт pass@k')],
 40: [('u5-credit', 'Распределение заслуг между ходами')],
 42: [('u5-rollout-cost', 'Стоимость генерации')],
 44: [('u5-stats', 'Парная оценка')],
}
for i, items in labs.items():
 for name, _ in items:
  p=Path('../HTML-pages')/(name+'.html')
  back=f'<a style="display:block;padding:14px;background:#133e39;color:white" href="../{paths[i]}">← К уроку {ids[i]}</a>'
  content=re.sub('<body[^>]*>',lambda m:m[0]+back,legacy(p,read(p)),count=1)
  write('labs/'+p.name,content.replace('href="index.html','href="../index.html'))
refs=dict(glossary='Глоссарий',formulas='Формулы',algorithms='Карта методов',comparison='Сравнение',sources='Библиотека',tasks='Банк задач')
def anchor(i,label=''):return f'<a href="@{paths[i]}">{label or ids[i]+" · "+topics[i][0]}</a>'
def det(t,b,op=False):return '<details'+(' open' if op else '')+'><summary>'+t+'</summary>'+b+'</details>'
def page(path,title,body,i=0,toc=''):
 root='../'*path.count('/')
 nav='<a href="@index.html">Обзор курса</a>'+''.join(det(f'0{j+1}　{g}',''.join(anchor(k) for k in range(starts[j],starts[j+1])),i in range(starts[j],starts[j+1])) for j,g in enumerate(groups))
 nav+='<h4>Справочники</h4>'+''.join(f'<a href="@reference/{p}.html">{v}</a>' for p,v in refs.items())
 nav=nav.replace(f'href="@{path}"',f'class="active" href="@{path}"')
 s=f'''<!doctype html><html lang="ru"><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>{title} · RL для LLM</title>
<link rel=stylesheet href="@assets/vendor/katex.min.css"><link rel=stylesheet href="@assets/style.css">
<body data-root="{root}" data-id="{i}"><header><button id=menu aria-label="Оглавление">☰</button><a href="@index.html" class=brand>◈　RL / LLM</a><input type=search placeholder="Поиск по курсу…" aria-label="Поиск по курсу"><span id=count></span><button id=theme aria-label="Сменить тему">◐</button></header><div id=results hidden></div>
<nav>{nav}</nav><main>{body}</main><aside>{toc}</aside>
<script src="@assets/vendor/katex.min.js"></script><script src="@assets/vendor/highlight.js"></script><script src="@assets/search.js"></script><script src="@assets/lab.js"></script><script src="@assets/app.js"></script></body></html>'''
 write(path,s.replace('href="@','href="'+root).replace('src="@','src="'+root))
def formula(k, full=True):
 title, body = F[k]
 if not full:
  body = re.sub(r'<p><strong>Где:</strong>.*?</p>', '', body, count=1)
  body = body.split('<p><strong>Смысл:', 1)[0].split('<p><strong>Как читать', 1)[0]
  if k == 69:
   body = body.replace(' (порядка 0,2…0,28), в DAPO асимметрия 0,2/0,28', '').replace('; в DeepSeekMath KL вынесен в награду, в DAPO β = 0 (член убран из лосса полностью)', '')
  body += f'<p><a href="@reference/formulas.html#f{k}">Полная карточка в справочнике →</a></p>'
 return det(f'{k:03}　'+e(title),body.strip())
papers=[('Алгоритмы RL • Sutton & Barto, главы 3, 5, 6 и 13','http://incompleteideas.net/book/the-book-2nd.html'),('GAE • смесь оценок, §3','1506.02438'),('TRPO • локальная аппроксимация, §4–5','1502.05477'),('PPO • clipped surrogate, §3','1707.06347'),('InstructGPT • сбор данных и обучение, §3','2203.02155'),('DPO • переход от награды к парам, §4 и приложение','2305.18290'),('DeepSeekMath • GRPO, §4','2402.03300'),('DAPO • модификации обучения, §3','2503.14476'),('Dr. GRPO • смещения нормировки','2503.20783'),('GSPO • отношение для ответа','2507.18071'),('DeepSeek-R1 • этапы, §2','2501.12948'),('Codex • оценка pass@k, §2','2107.03374'),('ReAct • действие и наблюдение','2210.03629'),('vLLM • управление KV-кешем','2309.06180'),('SimPO • нормировка длины','2405.14734'),('KTO • бинарная обратная связь','2402.01306'),('ORPO • логарифм шансов','2403.07691'),('IPO • конечный зазор','2310.12036')]
def paper(k):
 n,url=papers[k];return '<p><a href="'+(url if url.startswith('http') else 'https://arxiv.org/abs/'+url)+'">'+n+' ↗</a></p>'
def task(r):return '<article><b>'+r[0]+'</b><p style="white-space:pre-line">'+e(r[1])+'</p>'+det('Ответ и решение','<p>'+e(r[2])+'</p>')+'</article>'
def quiz(q,opts,correct,why):
 random.shuffle(opts)
 return '<fieldset><legend>'+q+'</legend>'+''.join(f'<button data-right="{int(v==correct)}">{e(v)}</button>' for v in opts)+det('Объяснение',e(correct)+' — '+why)+'</fieldset>'
random.seed(74)
def practice(c):
 name = names[c]
 return (f'<p>{notes[c]}</p><p><a href="@practice/pytorch/{name}.py" download>Скачать .py</a>'
         f'　<a href="@practice/notebooks/{name}.ipynb" download>Notebook</a></p>'
         '<button class=copy>Копировать код</button>'
         f'<pre><code class="language-python">{e(codes[c])}</code></pre>')

search=[]
for i,row in enumerate(topics[1:],1):
 title,part,fs,tex,term,defn,q,answer,ci=row
 g=int(ids[i][0])-1;c=int(ci)-1
 prev=anchor(i-1) if i>1 else 'Вероятности · PyTorch · трансформеры'
 nxt=anchor(i+1) if i<45 else '<a href="@index.html">К началу курса</a>'
 b=f'<div class=eyebrow>Урок {ids[i]}　 /　 {groups[g]}</div><h1>{title}</h1><small>Перед уроком　{prev}</small>'
 sections=[]
 def section(label,content):
  k='s'+str(len(sections));sections.append((k,label));return f'<section id="{k}"><h2>{label}</h2>{content}</section>'
 ts=[(t,d) for t,(j,d) in terms.items() if j==i]
 b+=section('Термины',''.join(f'<p><b>{t}</b> — {d}.</p>' for t,d in ts))
 intro=''.join(f'<p>{e(p)}</p>' for p in introductions.get(i, []))
 b+=section('От задачи к формуле',intro+texts[i]+f'<div class=math>{e(tex)}</div>'
            '<noscript>Формула записана в формате LaTeX.</noscript>'+det(q,f'<p>{answer}</p>'))
 if fs:
  b+=section('Вывод и обозначения',''.join(formula(k, full=False) for k in seq(fs)))
 if i in tree_steps:
  label, example = tree_steps[i]
  content = f'<p>{example}</p>' if example else practice(names.index('tree'))
  if i != min(tree_steps):
   previous = max(k for k in tree_steps if k<i)
   content += '<p>Предыдущий шаг примера　'+anchor(previous)+'</p>'
  b+=section('Сквозной пример',det(label,content))
 if i in experiments:
  b+=section('Эксперимент',f'<div class=experiment data-i="{experiments[i]}"></div>')
 if i in labs:
  b+=section('Дополнительные разборы',''.join(
   f'<p><a href="@labs/{name}.html">{label} →</a></p>' for name,label in labs[i]))
 if ci != '0':
  b+=section('Практика PyTorch',practice(c))
 if i == 12:
  b+=section('Практика PyTorch','<p>В практикуме предыдущего урока замените <code>returns = a</code> '
             'на <code>returns = a - dist.probs.detach()</code>. Здесь вероятность успеха равна ожидаемой награде '
             'и служит ориентиром для всех действий в партии.</p><p>'+anchor(11)+'</p>')
 pq,pa=problems[i-1].split('|')
 challenges='<article><b>Задача '+ids[i]+'</b><p>'+pq+'</p>'+det('Решение',pa)+'</article>'
 known=[(t,d) for t,(j,d) in terms.items() if j<=i]
 recent=sorted(((t,d) for t,d in known if terms[t][0]<i),key=lambda pair: terms[pair[0]][0],reverse=True)
 for t,d in (ts+recent)[:4]:
  others=random.sample([k for k,_ in known if k!=t],2)
  challenges+=quiz(d[0].upper()+d[1:]+'. Какой это термин?',[t]+others,t,d)
 if i in (30,45):
  b+=section('Практикум на CPU или GPU','<p>Миниатюрный Transformer предсказывает один токен по трём входным. Сначала обучите его на демонстрациях с шумом, затем сравните выбранный токен и альтернативу относительно замороженной SFT-копии. Посмотрите на accuracy и NLL восьми отложенных запросов. Измените долю шумных меток, β и шаг оптимизатора по одному. Восемь примеров не дают оснований переносить результат на реальные LLM.</p><a download href="@practice/pytorch/transformer.py">Скачать transformer.py</a> · <a download href="@practice/notebooks/transformer.ipynb">Notebook</a><pre><code class="language-python">'+e(codes[9])+'</code></pre>')
 b+=section('Самопроверка',challenges+'<p><a href="@reference/tasks.html">Перейти к задачам из банка →</a></p>')
 reading = {14:[1],19:[2],20:[3],22:[4],28:[5],31:[14,15,16,17],
            34:[6],36:[7,8,9],37:[10],38:[11],41:[12],42:[13]}
 if g==0 or i in reading:
  b+=section('Читать дальше',''.join(paper(k) for k in reading.get(i,[0])))
 b+=f'<button class=cta id=finish>Отметить пройденным</button><footer>Далее　{nxt}</footer>'
 page(paths[i],title,b,i,'<h4>В уроке</h4>'+''.join(f'<a href="#{k}">{n}</a>' for k,n in sections))
 search.append([title,paths[i],' '.join([term,defn,q,answer,*introductions.get(i, []),texts[i]])])

hero='<div class=hero><div class=eyebrow>Интерактивный курс　 /　 PyTorch</div><h1>Обучение с подкреплением<br>для языковых моделей</h1><p>От вероятности одного токена до обучения и оценки агента.</p><a class=cta id=resume href="@'+paths[1]+'">Начать курс →</a><p>8 разделов　·　45 уроков　·　10 практикумов</p></div>'
hero+='<h2>Учебный маршрут</h2><div class=grid>'+''.join(f'<article><div class=eyebrow>Раздел 0{j+1}</div><h3>{g}</h3>'+''.join(anchor(i) for i in range(starts[j],starts[j+1]))+'</article>' for j,g in enumerate(groups))+'</div>'
hero+='<h2>Практикумы</h2>'+''.join(f'<p>0{j}　{n}　<a download href="@practice/pytorch/{n}.py">Python</a>　<a download href="@practice/notebooks/{n}.ipynb">Notebook</a></p>' for j,n in enumerate(names,1))
hero+='<h2>Прогресс</h2><button id=save>Экспорт JSON</button> <label>Импорт <input id=load type=file accept=".json"></label><p id=status></p>'
page('index.html','Обзор',hero,toc='<h4>Быстрый доступ</h4>'+''.join(f'<a href="@reference/{p}.html">{v}</a>' for p,v in refs.items()))
def ref(n,b,filter=False):
 page('reference/'+n+'.html',refs[n],'<div class=eyebrow>Справочник</div><h1>'+refs[n]+'</h1>'+('<input id=filter placeholder="Фильтр по тексту" aria-label="Фильтр">' if filter else '')+b)
gl=''
for j,(t,(i,d)) in enumerate(sorted(terms.items())):
 gl+=f'<article id="t{j}"><b>{t}</b><p>{d}.</p>{anchor(i)}</article>'
 search.append([t,'reference/glossary.html#t'+str(j),d])
ref('glossary',gl,True)
b=''
for k,(t,body) in enumerate(F[1:],1):
 i=links[k];b+=f'<article id="f{k}">{anchor(i)}'+formula(k)+'</article>'
 search.append([t,'reference/formulas.html#f'+str(k),re.sub('<[^>]+>',' ',body)])
ref('formulas',b,True)
ref('tasks','<p>40 тестов · 15 расчётных задач · 8 прикладных кейсов · 25 вопросов к зачёту</p>'+''.join(map(task,bank)),True)
ref('sources','<p>Первоисточники открываются при подключении к интернету.</p>'+''.join(map(paper,range(len(papers))))+det('Дополнительные материалы из программы',md.render('\n'.join(l for l in re.sub(r'https?://[^\s]+',lambda m:'<'+m[0]+'>',read(next(Path('..').glob('02*md')))).splitlines() if l.startswith(('## ','- <https://'))).replace('- https://','- https://'))))
ref('algorithms',''.join('<article><h3>'+t+'</h3>'+' → '.join(anchor(i) for i in a)+'<p>'+d+'</p></article>' for t,a,d in [
('Градиент и снижение дисперсии',[10,11,12,13,14],'Математическая связь. Заменяем полный возврат оценкой преимущества.'),
('Ограничение шага',[19,20,21,25],'TRPO мотивирует ограниченный шаг. Клиппинг заменяет явное ограничение локальным штрафом за чрезмерное улучшение суррогата.'),
('Предпочтения',[17,24,28,31],'Две предпосылки DPO — оптимальная политика и модель пар. Другие методы меняют цель, данные или нормировку.'),
('Проверяемая награда',[33,34,36,40],'Варианты оценивания преимуществ и агрегации, применимые и к последовательностям действий агента.')]))
data=['REINFORCE|ответы и R|нет|нет|−G log π|генерация|шум','RLHF-PPO|RM и rollout|да|да|clip + value|генерация и критик|дрейф KL','DPO|пары|нет|да|−log σ|офлайн|сдвиг данных','SimPO|пары|нет|нет|−log σ с запасом|офлайн|длина','KTO|бинарные метки|нет|да|полезность|офлайн|баланс меток','GRPO|группы и R|нет|при KL|групповой clip|G генераций|равные награды','RLOO|группы и R|нет|при KL|policy gradient|G генераций|дисперсия']
ref('comparison','<p>Типичные конфигурации. Фильтруйте по методу, данным или стоимости.</p>'+''.join('<article><h3>'+s.split('|')[0]+'</h3>'+''.join('<p><b>'+t+'</b>　'+v+'</p>' for t,v in zip(['Данные','Критик','Эталон','Цель','Стоимость','Риск'],s.split('|')[1:]))+'</article>' for s in data),True)
write('assets/search.js','const catalog='+json.dumps(search,ensure_ascii=False))
