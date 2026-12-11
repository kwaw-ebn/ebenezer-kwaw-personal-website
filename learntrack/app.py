import os, secrets, datetime, html, json
from pathlib import Path
from flask import Flask, request, Response
app = Flask(__name__)
roadmap = [('Python, SQL, Git and Linux','https://cs50.harvard.edu/python/'),('Machine learning foundations','https://developers.google.com/machine-learning/crash-course'),('Advanced ML and SHAP','https://scikit-learn.org/stable/user_guide.html'),('Deep learning with PyTorch','https://pytorch.org/tutorials/'),('NLP and transformers','https://huggingface.co/learn'),('Generative AI and LLMs','https://platform.openai.com/docs/'),('RAG and vector databases','https://qdrant.tech/documentation/'),('Agents and FastAPI','https://fastapi.tiangolo.com/tutorial/'),('Cloud and Docker','https://docs.docker.com/get-started/'),('MLOps','https://mlflow.org/docs/latest/'),('Portfolio and interviews','https://skills.github.com/')]
first = ['Python functions and parameters','Lists, dictionaries and comprehensions','Exception handling and debugging','Object-oriented programming','Python health-data processing project','Weekly Python coding assessment']
@app.after_request
def secure(response):
    response.headers['Cache-Control']='no-store'
    response.headers['X-Robots-Tag']='noindex, nofollow'
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['Content-Security-Policy']="default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'"
    return response
@app.route('/')
def home():
    password=os.environ.get('PORTAL_PASSWORD','')
    if len(password)<16:
        return Response('Portal setup required.',503)
    auth=request.authorization
    if not auth or not secrets.compare_digest(auth.username or '', 'learner') or not secrets.compare_digest((auth.password or '').encode(),password.encode()):
        return Response('Private learning portal',401,{'WWW-Authenticate':'Basic realm="LearnTrack AI", charset="UTF-8"'})
    today=datetime.datetime.now(datetime.timezone.utc).date()
    start=datetime.date(2026,12,14)
    end=datetime.date(2027,10,30)
    offset=(today-start).days
    idx=max(0,min(10,(today.year-2026)*12+today.month-12))
    topic,resource=roadmap[idx]
    if today<start: topic='Programme starts 14 December 2026'
    elif today>end: topic='Programme complete — review portfolio'
    elif today.weekday()==6: topic='Sunday rest'
    elif 0<=offset<6: topic=first[offset]
    else: topic += ' — '+['Theory','Guided coding','Independent coding','Implementation','Project','Assessment'][today.weekday()]
    curriculum=json.loads(Path(__file__).with_name('curriculum-2027.json').read_text(encoding='utf-8'))
    december=['Python functions and parameters','Lists, dictionaries and comprehensions','Exception handling and debugging','Object-oriented programming','Python health-data processing project','Weekly Python coding assessment','NumPy arrays and vectorization','Pandas DataFrames and CSV files','Data cleaning and missing values','SQL SELECT and filtering','SQL joins and aggregation','Python and SQL assessment','Git commits and branches','Linux shell and file management','Python virtual environments and dependencies','Reproducible health-data pipeline']
    dates=[start+datetime.timedelta(days=i) for i in range(18) if (start+datetime.timedelta(days=i)).weekday()!=6]
    curriculum=[dict(date=str(d),topic=t,resource='https://cs50.harvard.edu/python/',exercise='Complete a worked example and independent practice.') for d,t in zip(dates,december)]+curriculum
    selected=next((x for x in curriculum if x['date']==str(today)),None)
    if selected: topic,resource=selected['topic'],selected['resource']
    exercise=html.escape(selected['exercise']) if selected else 'Review the upcoming curriculum.'
    schedule=''.join('<details><summary>'+html.escape(month)+'</summary><ul>'+''.join('<li>'+html.escape(x['date']+' — '+x['topic'])+' · <a href="'+html.escape(x['resource'],quote=True)+'">Resource</a></li>' for x in curriculum if x['date'].startswith(month))+'</ul></details>' for month in sorted(set(x['date'][:7] for x in curriculum)))
    rows=''.join(f'<li><strong>{m}</strong> — <a href="{u}">{html.escape(t)}</a></li>' for m,(t,u) in zip(['Dec 2026','Jan 2027','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct'],roadmap))
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LearnTrack AI</title><style>*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}body{{margin:0;background:#f3f6f8;color:#24354a;font:16px/1.65 system-ui,sans-serif}}.shell{{max-width:1120px;margin:auto;padding:24px}}header{{background:#17334a;color:white;padding:28px;border-radius:20px}}header h1{{margin:0;font-size:30px}}header small{{color:#c5dce4}}nav{{display:flex;flex-wrap:wrap;gap:12px;margin-top:18px}}nav a{{color:white;background:#294b60;padding:8px 14px;border-radius:8px;text-decoration:none}}.layout{{display:grid;grid-template-columns:2fr 1fr;gap:20px;margin-top:20px;align-items:start}}section{{background:white;border:1px solid #dfe7eb;border-radius:16px;padding:24px;margin:0 0 20px;box-shadow:0 3px 12px #17334a08}}h2{{font-size:20px;margin:0 0 12px;color:#17334a}}h3{{font-size:24px;line-height:1.3;margin:12px 0}}p{{margin:10px 0}}a{{color:#087c78;text-underline-offset:3px}}.actions{{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}}.actions a{{background:#087c78;color:white;text-decoration:none;padding:10px 15px;border-radius:8px;font-weight:600}}.eyebrow{{font-size:12px;font-weight:700;letter-spacing:1.4px;color:#087c78;text-transform:uppercase}}.stats{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:20px}}.stat{{background:#fff;border:1px solid #dfe7eb;border-radius:12px;padding:16px}}.stat strong{{display:block;font-size:25px;color:#17334a}}.stat small{{color:#536779}}details{{border-bottom:1px solid #e4ebef;padding:12px 0}}summary{{cursor:pointer;font-weight:600;color:#17334a}}li{{margin:10px 0}}ol,ul{{padding-left:22px}}.slot{{border-left:3px solid #087c78;padding:6px 12px;margin:12px 0;background:#f3faf9;border-radius:0 8px 8px 0}}.slot strong{{display:block}}footer{{color:#536779;text-align:center;padding:12px}}a:focus-visible,summary:focus-visible{{outline:3px solid #e1a744;outline-offset:3px}}@media(max-width:720px){{.shell{{padding:12px}}.layout{{grid-template-columns:1fr;gap:0}}header,section{{padding:18px}}.stat{{padding:10px}}.stat strong{{font-size:20px}}h3{{font-size:21px}}}}</style><body><main class="shell"><header><h1>LearnTrack AI</h1><small>Private learning workspace · Ghana time</small><nav><a href="#today">Today</a><a href="#curriculum">Curriculum</a><a href="#roadmap">Roadmap</a><a href="https://calendar.google.com/">Calendar</a></nav></header><div class="stats"><div class="stat"><strong>{len(curriculum)}</strong><small>Planned lessons</small></div><div class="stat"><strong>6 hrs</strong><small>Weekly AI study</small></div><div class="stat"><strong>Oct 2027</strong><small>Target completion</small></div></div><div class="layout"><div><section id="today"><div class="eyebrow">Today's learning</div><h2>{today:%A, %d %B %Y}</h2><h3>{html.escape(topic)}</h3><p>Open your calendar for the exact daily topic and ChatGPT for the full lesson.</p><div class="actions"><a href="https://chatgpt.com/">Open daily lesson</a><a href="{resource}">Learning resource</a></div></section><section id="curriculum"><h2>Daily curriculum · {len(curriculum)} sessions</h2><p>{exercise}</p>{schedule}</section></div><aside><section><h2>Daily timetable</h2><small>Monday–Saturday</small><div class="slot"><strong>03:00–04:00</strong>AI engineering</div><div class="slot"><strong>04:00–05:00</strong>MSc lecture notes</div><div class="slot"><strong>05:00–06:00</strong>Assignments and research</div><p>Sunday: rest</p><a href="https://sakai.ug.edu.gh/">UG Sakai</a></section><section id="roadmap"><h2>Roadmap</h2><ol>{rows}</ol></section><section><h2>Practice</h2><p>Read the daily ChatGPT lesson, reproduce its worked example, complete the independent exercise and record your mastery in the lesson conversation.</p><p>No paid AI API required. Calendar and ChatGPT are the authoritative daily schedule and lesson sources.</p></section></aside></div><footer>LearnTrack AI · Personal learning workspace</footer></main></body></html>"""
