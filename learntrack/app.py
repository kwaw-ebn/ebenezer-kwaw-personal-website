import os, secrets, datetime, html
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
    rows=''.join(f'<li><strong>{m}</strong> — <a href="{u}">{html.escape(t)}</a></li>' for m,(t,u) in zip(['Dec 2026','Jan 2027','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct'],roadmap))
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LearnTrack AI</title><style>body{{font:17px system-ui;background:#f1f5f9;color:#172334;max-width:780px;margin:auto;padding:24px}}section{{background:white;border-radius:16px;padding:22px;margin:18px 0}}a{{color:#075985}}li{{margin:12px 0}}small{{color:#526274}}</style><h1>LearnTrack AI</h1><small>Private learning dashboard · Ghana time</small><section><h2>{today:%A, %d %B %Y}</h2><h3>{html.escape(topic)}</h3><p>Open your calendar for the exact daily topic and ChatGPT for the full lesson.</p><p><a href="https://calendar.google.com/">Google Calendar</a> · <a href="https://chatgpt.com/">ChatGPT</a> · <a href="{resource}">Learning resource</a></p></section><section><h2>Daily timetable</h2><p>Monday–Saturday: 03:00–04:00 AI engineering; 04:00–05:00 lecture notes; 05:00–06:00 assignments, projects and thesis.</p><p>Sunday: rest.</p><a href="https://sakai.ug.edu.gh/">UG Sakai</a></section><section><h2>Roadmap</h2><ol>{rows}</ol></section><section><h2>Practice</h2><p>Read the daily ChatGPT lesson, reproduce its worked example, complete the independent exercise and record your mastery in the lesson conversation.</p><p>No paid AI API required. Calendar and ChatGPT are the authoritative daily schedule and lesson sources.</p></section></html>"""
