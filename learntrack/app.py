import os, secrets, datetime, html, json
from pathlib import Path
from flask import Flask, request, Response
app = Flask(__name__)
roadmap = [('Python, SQL, Git and Linux','https://cs50.harvard.edu/python/'),('Machine learning foundations','https://developers.google.com/machine-learning/crash-course'),('Advanced ML and SHAP','https://scikit-learn.org/stable/user_guide.html'),('Deep learning with PyTorch','https://pytorch.org/tutorials/'),('NLP and transformers','https://huggingface.co/learn'),('Generative AI and LLMs','https://platform.openai.com/docs/'),('RAG and vector databases','https://qdrant.tech/documentation/'),('Agents and FastAPI','https://fastapi.tiangolo.com/tutorial/'),('Cloud and Docker','https://docs.docker.com/get-started/'),('MLOps','https://mlflow.org/docs/latest/'),('Portfolio and interviews','https://skills.github.com/')]
import psycopg


ORIGIN = 'https://kwaw-ebn.github.io'
app.config['MAX_CONTENT_LENGTH'] = 1024

@app.after_request
def secure(response):
    response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Access-Control-Allow-Origin'] = ORIGIN
    response.headers['Access-Control-Allow-Headers'] = 'Authorization, Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response

@app.get('/')
def home():
    page = (Path(__file__).resolve().parent.parent / 'learning' / 'index.html').read_text(encoding='utf-8')
    return page.replace('href="../', 'href="' + ORIGIN + '/ebenezer-kwaw-personal-website/').replace('href="/Ebenezer-', 'href="' + ORIGIN + '/Ebenezer-')

def lessons():
    start = datetime.date(2026,12,14)
    curriculum=json.loads(Path(__file__).with_name('curriculum-2027.json').read_text(encoding='utf-8'))
    december=['Python functions and parameters','Lists, dictionaries and comprehensions','Exception handling and debugging','Object-oriented programming','Python health-data processing project','Weekly Python coding assessment','NumPy arrays and vectorization','Pandas DataFrames and CSV files','Data cleaning and missing values','SQL SELECT and filtering','SQL joins and aggregation','Python and SQL assessment','Git commits and branches','Linux shell and file management','Python virtual environments and dependencies','Reproducible health-data pipeline']
    dates=[start+datetime.timedelta(days=i) for i in range(18) if (start+datetime.timedelta(days=i)).weekday()!=6]
    curriculum=[dict(date=str(d),topic=t,resource='https://cs50.harvard.edu/python/',exercise='Complete a worked example and independent practice.') for d,t in zip(dates,december)]+curriculum
    return curriculum

@app.get('/ready')
def ready():
    try:
        with psycopg.connect(os.environ['DATABASE_URL'], connect_timeout=8) as db:
            db.execute('SELECT lesson_date, completed FROM learning_progress LIMIT 0')
        return '', 204
    except (KeyError, psycopg.Error):
        return '', 503

@app.route('/progress', methods=['GET','POST'])
def progress():
    password = os.environ.get('PORTAL_PASSWORD','')
    auth = request.authorization
    if len(password)<16 or not auth or auth.type!='basic' or auth.username!='learner' or not secrets.compare_digest((auth.password or '').encode(),password.encode()):
        return '', 401
    curriculum = lessons()
    if request.method == 'POST':
        data = request.get_json()
        if not isinstance(data,dict) or data.get('date') not in [x['date'] for x in curriculum] or type(data.get('completed')) is not bool:
            return '', 400
    try:
        with psycopg.connect(os.environ['DATABASE_URL'], connect_timeout=8) as db:
            if request.method == 'POST':
                db.execute("""INSERT INTO learning_progress (lesson_date,completed) VALUES (%s,%s)
                    ON CONFLICT (lesson_date) DO UPDATE SET completed=EXCLUDED.completed, updated_at=now()""",
                    (data['date'],data['completed']))
                return '', 204
            done = db.execute('SELECT lesson_date FROM learning_progress WHERE completed').fetchall()
            return dict(lessons=curriculum, roadmap=roadmap, completed=[str(row[0]) for row in done])
    except (KeyError, psycopg.Error):
        return '', 503
