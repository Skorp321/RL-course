from pathlib import Path
import re,json,os,zipfile,xml.etree.ElementTree as ET,shutil,random
from html import escape as e
from markdown_it import MarkdownIt
os.chdir(Path(__file__).resolve().parents[1])
def read(p):return Path(p).read_text('utf-8-sig')
def write(p,s):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,'utf8')
def seq(s):
 for t in s.split(','):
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
 terms[term]=(i,defn)
 for k in seq(fs):links.setdefault(k,i)
 l,rg=part.split(':')
 texts[i]=''.join('<p>'+e(re.sub(r'\[u\d-[^\]]+\]','',s))+'</p>' for t in rg.split(',') for a,b in [map(int,t.split('-'))] for s in lect[int(l)][a:b] if s)
for s in read('build/terms').splitlines():
 i,t,d=s.split('|');terms[t]=(int(i),d)
links[29]=38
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
old=dict(zip([14,17,20,24,18,26,28,31,32,34,38,37,40,42,44],sorted(Path('../HTML-pages').glob('u*.html'))))
for i,p in old.items():
 write('labs/'+p.name,re.sub('<body[^>]*>',lambda m:m[0]+f'<a style="display:block;padding:14px;background:#133e39;color:white" href="../{paths[i]}">← К уроку {ids[i]}</a>',legacy(p,read(p)),count=1).replace('href="index.html','href="../index.html'))
refs=dict(glossary='Глоссарий',formulas='Формулы',algorithms='Карта методов',comparison='Сравнение',sources='Библиотека',tasks='Банк задач')
labs=[0,0,1,0,2,1,1,2,1,3,3,3,4,5,5,6,6,6,6,6,7,7,6,8,8,5,12,8,9,9,0,9,9,10,10,10,10,13,13,15,15,15,11,12,14,14]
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
def formula(k):return det(f'{k:03}　'+e(F[k][0]),F[k][1])
papers=[('Алгоритмы RL • Sutton & Barto, главы 3, 5, 6 и 13','http://incompleteideas.net/book/the-book-2nd.html'),('GAE • смесь оценок, §3','1506.02438'),('TRPO • локальная аппроксимация, §4–5','1502.05477'),('PPO • clipped surrogate, §3','1707.06347'),('InstructGPT • сбор данных и обучение, §3','2203.02155'),('DPO • переход от награды к парам, §4 и приложение','2305.18290'),('DeepSeekMath • GRPO, §4','2402.03300'),('DAPO • модификации обучения, §3','2503.14476'),('Dr. GRPO • смещения нормировки','2503.20783'),('GSPO • отношение для ответа','2507.18071'),('DeepSeek-R1 • этапы, §2','2501.12948'),('Codex • оценка pass@k, §2','2107.03374'),('ReAct • действие и наблюдение','2210.03629'),('vLLM • управление KV-кешем','2309.06180'),('SimPO • нормировка длины','2405.14734'),('KTO • бинарная обратная связь','2402.01306'),('ORPO • логарифм шансов','2403.07691'),('IPO • конечный зазор','2310.12036')]
def paper(k):
 n,url=papers[k];return '<p><a href="'+(url if url.startswith('http') else 'https://arxiv.org/abs/'+url)+'">'+n+' ↗</a></p>'
def task(r):return '<article><b>'+r[0]+'</b><p style="white-space:pre-line">'+e(r[1])+'</p>'+det('Ответ и решение','<p>'+e(r[2])+'</p>')+'</article>'
def quiz(q,opts,correct,why):
 random.shuffle(opts)
 return '<fieldset><legend>'+q+'</legend>'+''.join(f'<button data-right="{int(v==correct)}">{e(v)}</button>' for v in opts)+det('Объяснение',e(correct)+' — '+why)+'</fieldset>'
random.seed(74)
tree="""<p>Пусть A и B равновероятны в корне. На втором шаге A имеет вероятность 0,8 после любого префикса. Успех — две одинаковые буквы. Получаем вероятности AA, AB, BA, BB соответственно 0,4, 0,1, 0,4, 0,1. При γ=1 имеем Q(A)=0,8, Q(B)=0,2 и V=0,5. Преимущество A равно 0,3.</p><div class=experiment data-i="1"></div><p>На траектории AA при наградах 0 и 1 получаем δ₀=0,3 и δ₁=0,2. Значит при λ=0,9 оценка GAE равна 0,48. Производная J по первому логиту A равна 0,5 × 0,5 × (0,8−0,2) = 0,15. Для одного AA вклад REINFORCE без базы равен 0,4 × 1 × 0,5 = 0,2. Вычитаем 0,05 от BB и восстанавливаем 0,15.</p><p>"""+notes[8]+"""</p><a download href="@practice/pytorch/tree.py">Скачать tree.py</a> · <a download href="@practice/notebooks/tree.ipynb">Notebook</a><pre><code class="language-python">"""+e(codes[8])+"</code></pre>"
search=[]
for i,row in enumerate(topics[1:],1):
 title,part,fs,tex,term,defn,q,answer,ci=row
 g=int(ids[i][0])-1;c=int(ci)-1
 prev=anchor(i-1) if i>1 else 'Вероятности · PyTorch · трансформеры'
 nxt=anchor(i+1) if i<45 else '<a href="@index.html">К началу курса</a>'
 b=f'<div class=eyebrow>Урок {ids[i]}　 /　 {groups[g]}</div><h1>{title}</h1><p class=lead>{q}</p><small>Перед уроком　{prev}</small>'
 sections=[]
 def section(label,content):
  k='s'+str(len(sections));sections.append((k,label));return f'<section id="{k}"><h2>{label}</h2>{content}</section>'
 ts=[(t,d) for t,(j,d) in terms.items() if j==i]
 b+=section('Термины',''.join(f'<p><b>{t}</b> — {d}.</p>' for t,d in ts))
 b+=section('От задачи к формуле',f'<div class=math>{e(tex)}</div><noscript>Запись LaTeX. Текстовая версия приведена ниже в разборе формул.</noscript><blockquote>{answer}</blockquote>'+texts[i])
 b+=section('Вывод и обозначения','<p>Раскройте выражение для разбора символов, допущений и ошибок.</p>'+''.join(formula(k) for k in seq(fs)))
 b+=section('Эксперимент',f'<div class=experiment data-i="{labs[i]}"></div>'+ (f'<p><a class=cta href="@labs/{old[i].name}">Дополнительный разбор с примерами →</a></p>' if i in old else ''))
 b+=section('Практика PyTorch',f'<p>{notes[c]}</p><p>Практикум {ci} · {names[c]}.py　<a href="@practice/pytorch/{names[c]}.py" download>Скачать .py</a>　<a href="@practice/notebooks/{names[c]}.ipynb" download>Notebook</a></p><button class=copy>Копировать код</button><pre><code class="language-python">{e(codes[c])}</code></pre>')
 pq,pa=problems[i-1].split('|')
 challenges='<article><b>Задача '+ids[i]+'</b><p>'+pq+'</p>'+det('Решение',pa)+'</article>'+det(q,answer)
 for t,d in (ts+[x for x in [(k,v[1]) for k,v in terms.items() if v[0] in (i-1,i+1,i+2,i-2)]])[:4]:
  others=random.sample([k for k in terms if k!=t and abs(terms[k][0]-i)<6],2)
  challenges+=quiz(d[0].upper()+d[1:]+'. Какой это термин?',[t]+others,t,d)
 b+=section('Сквозной пример',det('Дерево AA, AB, BA, BB · сравнение градиентов',tree))
 if i in (30,45):
  b+=section('Практикум на CPU или GPU','<p>Миниатюрный Transformer предсказывает один токен по трём входным. Сначала обучите его на демонстрациях с шумом, затем сравните выбранный токен и альтернативу относительно замороженной SFT-копии. Посмотрите на accuracy и NLL восьми отложенных запросов. Измените долю шумных меток, β и шаг оптимизатора по одному. Восемь примеров не дают оснований переносить результат на реальные LLM.</p><a download href="@practice/pytorch/transformer.py">Скачать transformer.py</a> · <a download href="@practice/notebooks/transformer.ipynb">Notebook</a><pre><code class="language-python">'+e(codes[9])+'</code></pre>')
 b+=section('Самопроверка',challenges+'<p><a href="@reference/tasks.html">Перейти к задачам из банка →</a></p>')
 b+=section('Читать дальше',''.join(paper(k) for k in [[0],[0,1],[2,3],[4,3],[5,14,15,16,17],[6,7,8,9,10,11],[12,13],[11,4]][g]))
 b+=f'<button class=cta id=finish>Отметить пройденным</button><footer>Далее　{nxt}</footer>'
 page(paths[i],title,b,i,'<h4>В уроке</h4>'+''.join(f'<a href="#{k}">{n}</a>' for k,n in sections))
 search.append([title,paths[i],term+' '+defn+' '+q+' '+answer+' '+texts[i]])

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
write('README.md','''# RL для LLM
Откройте index.html в Edge или Chrome. Для переноса на другой компьютер скопируйте всю папку. При file:// прогресс сохраняется в адресах переходов и, где доступно, в localStorage. Для резервной копии на главной есть экспорт и импорт JSON.
Практикум запускается отдельно. Установите Python 3.12 и PyTorch 2.x, затем выполните py practice/pytorch/ppo.py. Для ipynb нужен Jupyter с тем же окружением. Примеры учебные, без загрузки весов. Ссылки на статьи требуют сети.
Пересборка из корня проекта — py HTML-pages-v2/build/make.py при наличии markdown-it-py и исходных материалов. HTML генерируется заново. Исходные материалы в родительской папке не меняются.
''')
