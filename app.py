"""CareerWay API: FastAPI, JWT, SQLite, and skill-based job matching.

Start: uvicorn app:app --reload
"""
from __future__ import annotations

import hashlib
import hmac
import io
import os
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

from db import connect, init

BASE = Path(__file__).resolve().parent
SECRET = os.environ.get('CAREERWAY_JWT_SECRET', 'LOCAL_DEMO_ONLY_CHANGE_THIS_BEFORE_DEPLOY')
JWT_ALG = 'HS256'
KNOWN_SKILLS = ['Python','JavaScript','TypeScript','React','HTML','CSS','FastAPI','SQL','Docker','Git',
                'Figma','Accessibility','UI Design','Power BI','Excel','Pytest','JWT','Flutter','Dart',
                'Linux','Networking','Machine Learning','CI/CD']
STAGES = ['Saved','Applied','Interview','Offer','Rejected','Withdrawn']
app = FastAPI(title='CareerWay API', version='1.0.0', description='Career discovery, profiles, skill matching and verified proof-of-work APIs. See /docs for endpoints.')
init()

class Credentials(BaseModel):
    name: str = Field(default='', max_length=100)
    email: str = Field(min_length=5, max_length=200)
    password: str = Field(min_length=8, max_length=128)

class ProfileUpdate(BaseModel):
    headline: str = Field(default='', max_length=180)
    education: str = Field(default='', max_length=250)
    skills: str = Field(default='', max_length=500)
    location: str = Field(default='', max_length=120)
    target_role: str = Field(default='', max_length=150)
    github: str = Field(default='', max_length=300)
    about: str = Field(default='', max_length=1200)

class JobImport(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    company: str = Field(min_length=2, max_length=120)
    location: str = Field(default='Remote', max_length=120)
    work_mode: str = Field(default='Remote')
    description: str = Field(min_length=10, max_length=8000)
    source_url: str = Field(default='', max_length=500)

class ApplicationCreate(BaseModel):
    job_id: int
    status: str = 'Saved'

class ApplicationUpdate(BaseModel):
    status: str
    notes: str = Field(default='', max_length=1000)

class ClaimSubmit(BaseModel):
    github_url: str = Field(max_length=500)
    notes: str = Field(default='', max_length=2000)

class ReviewSubmit(BaseModel):
    score: int = Field(ge=1, le=5)
    decision: str
    feedback: str = Field(min_length=3, max_length=1200)

def row_dict(row):
    return dict(row) if row else None

def password_hash(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf8'), bytes.fromhex(salt), 260000)
    return f'{salt}${digest.hex()}'

def password_verify(password: str, stored: str) -> bool:
    try:
        salt = stored.split('$', 1)[0]
        return hmac.compare_digest(password_hash(password, salt), stored)
    except (ValueError, IndexError):
        return False

def make_token(user: dict):
    now = datetime.now(timezone.utc)
    return jwt.encode({'sub': str(user['id']), 'role': user['role'], 'iat': now,
                       'exp': now + timedelta(days=3)}, SECRET, algorithm=JWT_ALG)

def current_user(authorization: Optional[str] = Header(default=None)):
    if not authorization or not authorization.startswith('Bearer '):
        raise HTTPException(401, 'Sign in to continue.')
    try:
        payload = jwt.decode(authorization[7:], SECRET, algorithms=[JWT_ALG])
        uid = int(payload['sub'])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(401, 'Session expired. Sign in again.')
    with connect() as conn:
        user = row_dict(conn.execute('SELECT id,name,email,role FROM users WHERE id=?',(uid,)).fetchone())
    if user is None: raise HTTPException(401, 'Account no longer exists.')
    return user

def require_reviewer(user=Depends(current_user)):
    if user['role'] not in ('reviewer','admin'):
        raise HTTPException(403, 'Reviewer access required.')
    return user

def require_candidate(user=Depends(current_user)):
    if user['role'] != 'candidate': raise HTTPException(403, 'Candidate access required.')
    return user

def skills_list(value):
    return list(dict.fromkeys(s.strip() for s in (value or '').split(',') if s.strip()))

def extract_skills(text):
    return [s for s in KNOWN_SKILLS if re.search(r'(?<![\w])'+re.escape(s)+r'(?![\w])',text,re.I)]

def check_github(url):
    p = urlparse(url)
    return p.scheme == 'https' and p.hostname in ('github.com','www.github.com') and bool(p.path.strip('/'))

@app.get('/api/health')
def health(): return {'status':'ok','database':'sqlite','site':'CareerWay'}

@app.post('/api/register',status_code=201)
def register(item: Credentials):
    if len(item.name.strip()) < 2: raise HTTPException(422,'Please provide your full name.')
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', item.email.strip()): raise HTTPException(422,'Invalid email address.')
    with connect() as conn:
        try:
            cur = conn.execute('INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)',
                               (item.name.strip(), item.email.strip().lower(),password_hash(item.password),'candidate'))
            conn.execute('INSERT INTO profiles(user_id) VALUES(?)',(cur.lastrowid,))
        except sqlite3.IntegrityError:
            raise HTTPException(409,'Email address is already registered.')
        user = row_dict(conn.execute('SELECT id,name,email,role FROM users WHERE id=?',(cur.lastrowid,)).fetchone())
    return {'token': make_token(user), 'user': user}

@app.post('/api/login')
def login(item: Credentials):
    with connect() as conn:
        user = row_dict(conn.execute('SELECT * FROM users WHERE email=?',(item.email.strip().lower(),)).fetchone())
    if not user or not password_verify(item.password,user['password_hash']):
        raise HTTPException(401,'Incorrect email or password.')
    clean = {k:user[k] for k in ('id','name','email','role')}
    return {'token':make_token(clean),'user':clean}

@app.get('/api/me')
def me(user=Depends(current_user)): return user

@app.get('/api/profile')
def get_profile(user=Depends(current_user)):
    with connect() as conn:
        profile = row_dict(conn.execute('SELECT * FROM profiles WHERE user_id=?',(user['id'],)).fetchone())
    return {**user,**(profile or {})}

@app.put('/api/profile')
def update_profile(item: ProfileUpdate, user=Depends(require_candidate)):
    if item.github and not check_github(item.github):
        raise HTTPException(422,'Use a valid https://github.com/... link.')
    with connect() as conn:
        conn.execute('INSERT OR IGNORE INTO profiles(user_id) VALUES(?)',(user['id'],))
        conn.execute('''UPDATE profiles SET headline=?,education=?,skills=?,location=?,target_role=?,github=?,about=?
                        WHERE user_id=?''',(*[getattr(item,f).strip() for f in
                        ('headline','education','skills','location','target_role','github','about')],user['id']))
    return get_profile(user)

@app.get('/api/jobs')
def list_jobs(search: str='', mode: str='', location: str='', job_type: str='', limit: int=Query(40,ge=1,le=200)):
    query = 'SELECT * FROM jobs WHERE 1=1'; params=[]
    if search:
        query += ' AND (title LIKE ? OR company LIKE ? OR skills LIKE ?)'; params += [f'%{search}%']*3
    if mode and mode != 'All': query += ' AND work_mode=?'; params.append(mode)
    if location: query += ' AND location LIKE ?'; params.append(f'%{location}%')
    if job_type: query += ' AND job_type=?'; params.append(job_type)
    query += ' ORDER BY id DESC LIMIT ?'; params.append(limit)
    with connect() as conn:
        jobs = [dict(x) for x in conn.execute(query,params).fetchall()]
    return [{'skills_list':skills_list(j['skills']),**j} for j in jobs]

@app.get('/api/jobs/{job_id}')
def job_details(job_id: int):
    with connect() as conn:
        job = row_dict(conn.execute('SELECT * FROM jobs WHERE id=?',(job_id,)).fetchone())
    if not job: raise HTTPException(404,'Job not found.')
    return {**job,'skills_list':skills_list(job['skills'])}

@app.post('/api/jobs/import',status_code=201)
def import_job(item: JobImport,user=Depends(require_candidate)):
    if item.work_mode not in ('Remote','Hybrid','On-site'): raise HTTPException(422,'Choose a valid work mode.')
    if item.source_url:
        p = urlparse(item.source_url)
        if p.scheme not in ('https','http') or not p.netloc: raise HTTPException(422,'Invalid source URL.')
    matched = extract_skills(item.description)
    with connect() as conn:
        cur = conn.execute('''INSERT INTO jobs(title,company,location,work_mode,job_type,skills,description,source,owner_id)
                            VALUES(?,?,?,?,?,?,?,?,?)''', (item.title.strip(),item.company.strip(),item.location.strip(),
                            item.work_mode,'Imported',','.join(matched),item.description.strip(),
                            item.source_url or 'Manual job description',user['id']))
        job_id = cur.lastrowid
    return job_details(job_id)

@app.get('/api/jobs/{job_id}/match')
def match_job(job_id:int,user=Depends(require_candidate)):
    job = job_details(job_id)
    profile = get_profile(user)
    expected=skills_list(job['skills'])
    owned={s.lower() for s in skills_list(profile['skills'])}
    matched=[s for s in expected if s.lower() in owned]
    missing=[s for s in expected if s.lower() not in owned]
    # Transparent deterministic skill-overlap proxy; not a proprietary ATS prediction.
    score=round(100*len(matched)/len(expected)) if expected else 0
    with connect() as conn:
        rec = [dict(x) for x in conn.execute('SELECT * FROM bounties WHERE active=1').fetchall()]
    recommended = sorted([b for b in rec if set(s.lower() for s in skills_list(b['skills'])) &
                          set(s.lower() for s in missing)],key=lambda b:b['points'],reverse=True)[:4]
    return {'job':job,'score':score,'matched':matched,'missing':missing,'recommended_bounties':recommended,
            'method':'Deterministic overlap of required skills and candidate profile; not an official ATS score.'}

@app.get('/api/applications')
def list_applications(user=Depends(require_candidate)):
    with connect() as conn:
        return [dict(x) for x in conn.execute('''SELECT a.*,j.title,j.company,j.location FROM applications a
          JOIN jobs j ON j.id=a.job_id WHERE a.user_id=? ORDER BY a.updated_at DESC,a.id DESC''',(user['id'],))]

@app.post('/api/applications',status_code=201)
def save_application(item:ApplicationCreate,user=Depends(require_candidate)):
    if item.status not in STAGES: raise HTTPException(422,'Invalid application stage.')
    job_details(item.job_id)
    with connect() as conn:
        conn.execute('''INSERT INTO applications(user_id,job_id,status) VALUES(?,?,?)
          ON CONFLICT(user_id,job_id) DO UPDATE SET status=excluded.status,updated_at=CURRENT_TIMESTAMP''',
          (user['id'],item.job_id,item.status))
        result = row_dict(conn.execute('SELECT * FROM applications WHERE user_id=? AND job_id=?',
                                       (user['id'],item.job_id)).fetchone())
    return result

@app.patch('/api/applications/{application_id}')
def change_application(application_id:int,item:ApplicationUpdate,user=Depends(require_candidate)):
    if item.status not in STAGES: raise HTTPException(422,'Invalid application stage.')
    with connect() as conn:
        cur=conn.execute('''UPDATE applications SET status=?,notes=?,updated_at=CURRENT_TIMESTAMP
                            WHERE id=? AND user_id=?''',(item.status,item.notes,application_id,user['id']))
        if cur.rowcount==0: raise HTTPException(404,'Application not found.')
    return {'ok':True,'status':item.status}

@app.delete('/api/applications/{application_id}',status_code=204)
def delete_application(application_id:int,user=Depends(require_candidate)):
    with connect() as conn:
        cur=conn.execute('DELETE FROM applications WHERE id=? AND user_id=?',(application_id,user['id']))
        if not cur.rowcount: raise HTTPException(404,'Application not found.')
    return Response(status_code=204)

@app.get('/api/bounties')
def get_bounties(search:str='',skill:str=''):
    with connect() as conn:
        return [dict(x) for x in conn.execute('''SELECT * FROM bounties WHERE active=1
           AND (title LIKE ? OR skills LIKE ? OR description LIKE ?) AND skills LIKE ? ORDER BY points DESC''',
           (f'%{search}%',)*3+(f'%{skill}%',))]

@app.post('/api/bounties/{bounty_id}/claim',status_code=201)
def claim_bounty(bounty_id:int,user=Depends(require_candidate)):
    with connect() as conn:
        bounty = row_dict(conn.execute('SELECT * FROM bounties WHERE id=? AND active=1',(bounty_id,)).fetchone())
        if not bounty: raise HTTPException(404,'Bounty unavailable.')
        active=conn.execute('''SELECT id FROM claims WHERE bounty_id=? AND user_id=?
          AND (status='submitted' OR status='approved' OR (status='claimed' AND expires_at>datetime('now')))''',
          (bounty_id,user['id'])).fetchone()
        if active: raise HTTPException(409,'You already have a claim for this bounty.')
        expires=(datetime.now(timezone.utc)+timedelta(hours=48)).strftime('%Y-%m-%d %H:%M:%S')
        cur=conn.execute('INSERT INTO claims(bounty_id,user_id,expires_at) VALUES(?,?,?)',
                         (bounty_id,user['id'],expires))
    return {'id':cur.lastrowid,'bounty_id':bounty_id,'status':'claimed','expires_at':expires}

@app.get('/api/claims/me')
def my_claims(user=Depends(require_candidate)):
    with connect() as conn:
        return [dict(x) for x in conn.execute('''SELECT c.*,b.title,b.points,b.skills FROM claims c
         JOIN bounties b ON c.bounty_id=b.id WHERE c.user_id=? ORDER BY c.id DESC''',(user['id'],))]

@app.post('/api/claims/{claim_id}/submit')
def submit_claim(claim_id:int,item:ClaimSubmit,user=Depends(require_candidate)):
    if not check_github(item.github_url): raise HTTPException(422,'A GitHub repository or pull-request link is required.')
    with connect() as conn:
        cur=conn.execute('''UPDATE claims SET status='submitted',github_url=?,notes=?
             WHERE id=? AND user_id=? AND status IN ('claimed','changes_requested')
             AND expires_at>datetime('now')''',(item.github_url,item.notes,claim_id,user['id']))
        if not cur.rowcount: raise HTTPException(409,'Claim expired, missing or already submitted.')
    return {'ok':True,'status':'submitted'}

@app.get('/api/review/queue')
def review_queue(user=Depends(require_reviewer)):
    with connect() as conn:
        return [dict(x) for x in conn.execute('''SELECT c.*,u.name as candidate,b.title,b.points,b.skills
              FROM claims c JOIN users u ON u.id=c.user_id JOIN bounties b ON b.id=c.bounty_id
              WHERE c.status='submitted' ORDER BY c.id ASC''')]

@app.post('/api/review/{claim_id}')
def review_claim(claim_id:int,item:ReviewSubmit,user=Depends(require_reviewer)):
    if item.decision not in ('approved','changes_requested'):
        raise HTTPException(422,'Decision must be approved or changes_requested.')
    with connect() as conn:
        cur=conn.execute('''UPDATE claims SET status=?,score=?,feedback=?,reviewed_at=CURRENT_TIMESTAMP
            WHERE id=? AND status='submitted' ''',(item.decision,item.score,item.feedback,claim_id))
        if not cur.rowcount: raise HTTPException(404,'Pending submission not found.')
    return {'ok':True,'status':item.decision}

@app.get('/api/verified-skills')
def verified_skills(user=Depends(require_candidate)):
    with connect() as conn:
        rows=[dict(x) for x in conn.execute('''SELECT b.title,b.skills,b.points,c.github_url,c.score
                 FROM claims c JOIN bounties b ON b.id=c.bounty_id
                 WHERE c.user_id=? AND c.status='approved' ORDER BY c.reviewed_at DESC''',(user['id'],))]
    verified=sorted({skill for row in rows for skill in skills_list(row['skills'])})
    return {'badges':verified,'proof':rows,'points':sum(r['points'] for r in rows)}

@app.get('/api/leaderboard')
def leaderboard():
    with connect() as conn:
        return [dict(x) for x in conn.execute('''SELECT u.id,u.name,p.headline,p.github,
         COALESCE(SUM(CASE WHEN c.status='approved' THEN b.points ELSE 0 END),0) AS points,
         COUNT(CASE WHEN c.status='approved' THEN 1 END) AS verified_bounties
         FROM users u LEFT JOIN profiles p ON p.user_id=u.id
         LEFT JOIN claims c ON c.user_id=u.id LEFT JOIN bounties b ON b.id=c.bounty_id
         WHERE u.role='candidate' GROUP BY u.id ORDER BY points DESC,u.name ASC''')]

@app.get('/api/resumes')
def resume_history(user=Depends(require_candidate)):
    with connect() as conn:
        return [dict(x) for x in conn.execute('''SELECT r.*,j.title as job_title,j.company FROM resumes r
             JOIN jobs j ON j.id=r.job_id WHERE r.user_id=? ORDER BY r.id DESC''',(user['id'],))]

@app.post('/api/resumes/{job_id}')
def generate_resume(job_id:int,user=Depends(require_candidate)):
    job=job_details(job_id); profile=get_profile(user)
    if not profile['skills'] and not profile['education']:
        raise HTTPException(422,'Complete your profile skills or education before generating a resume.')
    analysis=match_job(job_id,user)
    buffer=io.BytesIO(); pdf=canvas.Canvas(buffer,pagesize=A4)
    W,H=A4; y=H-58
    pdf.setTitle(f"{user['name']} — Resume for {job['title']}")
    def block(label,text,size=10):
        nonlocal y
        pdf.setFont('Helvetica-Bold',12);pdf.drawString(48,y,label);y-=20
        pdf.setFont('Helvetica',size)
        for line in simpleSplit(text or 'Not specified','Helvetica',size,W-100):
            pdf.drawString(48,y,line);y-=15
        y-=16
    pdf.setFont('Helvetica-Bold',22);pdf.drawString(48,y,user['name']);y-=26
    pdf.setFont('Helvetica',10);pdf.drawString(48,y,user['email']);y-=33
    block('PROFILE',profile['headline'] or profile['about'] or 'Early-career technical candidate')
    block('EDUCATION',profile['education'])
    block('RELEVANT SKILLS',', '.join(analysis['matched']) or profile['skills'])
    block('ADDITIONAL SKILLS',', '.join(s for s in skills_list(profile['skills']) if s not in analysis['matched']) or '—')
    if profile['github']: block('PORTFOLIO',profile['github'])
    if profile['about']: block('ABOUT',profile['about'])
    verified=verified_skills(user)
    if verified['proof']:
        block('VERIFIED GITHUB PROOF',', '.join(verified['badges']))
        for proof in verified['proof'][:4]:
            if y < 75: break
            link=proof['github_url']
            pdf.setFont('Helvetica',9)
            pdf.setFillColorRGB(.04,.46,.43)
            pdf.drawString(48,y,link[:85]);pdf.linkURL(link,(48,y-2,W-50,y+12),relative=0)
            pdf.setFillColorRGB(.09,.09,.11);y-=18

    pdf.setFont('Helvetica-Oblique',8)
    pdf.drawString(48,42,f"Prepared for {job['title']} at {job['company']} | CareerWay")
    pdf.save();buffer.seek(0)
    filename=re.sub(r'[^A-Za-z0-9_-]+','_',user['name'])+f'_job_{job_id}.pdf'
    with connect() as conn:
        conn.execute('INSERT INTO resumes(user_id,job_id,filename) VALUES(?,?,?)',(user['id'],job_id,filename))
    return Response(buffer.read(),media_type='application/pdf',headers={'Content-Disposition':f'attachment; filename="{filename}"'})

# Serve the responsive site while leaving /api/* and /docs for the backend.
@app.get('/')
@app.get('/jobs')
@app.get('/dashboard')
@app.get('/tracker')
@app.get('/bounties')
@app.get('/resume')
@app.get('/profile')
@app.get('/leaderboard')
@app.get('/review')
@app.get('/login')
@app.get('/register')
def frontend(): return FileResponse(BASE/'public'/'index.html')

@app.get('/assets/{filename}')
def asset(filename:str):
    if filename not in ('style.css','app.js'):
        raise HTTPException(404,'Asset not found.')
    return FileResponse(BASE/'public'/filename)
