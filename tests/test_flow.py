"""Integration tests for the real server and persistent database."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ['CAREERWAY_DB'] = str(Path(__file__).resolve().parents[1] / 'data' / 'test_run.sqlite3')

from fastapi.testclient import TestClient
import app as site
import db

client = TestClient(site.app)

def auth(email, name='Example Candidate'):
    res=client.post('/api/register',json={'name':name,'email':email,'password':'StrongPass123!'})
    assert res.status_code==201,res.text
    return {'Authorization':'Bearer '+res.json()['token']}

def test_full_candidate_flow(tmp_path):
    db.DB_PATH=tmp_path/'test.sqlite3'; db.init()
    assert client.get('/api/health').json()['status']=='ok'
    assert len(client.get('/api/jobs').json())==36
    h=auth('first@test.example')
    assert client.get('/api/profile').status_code==401
    p=client.put('/api/profile',headers=h,json={'skills':'Python,FastAPI,SQL,Git','education':'BS Software Engineering','github':'https://github.com/example'} )
    assert p.status_code==200,p.text
    match=client.get('/api/jobs/2/match',headers=h)
    assert match.status_code==200 and match.json()['score']==100
    imp=client.post('/api/jobs/import',headers=h,json={'title':'Graduate Python Engineer','company':'Learning Lab','description':'Python FastAPI SQL REST APIs using Git','location':'Remote','work_mode':'Remote'})
    assert imp.status_code==201,imp.text
    jobid=imp.json()['id']
    app_result=client.post('/api/applications',headers=h,json={'job_id':jobid,'status':'Saved'})
    assert app_result.status_code==201,app_result.text
    appid=app_result.json()['id']
    assert client.patch(f'/api/applications/{appid}',headers=h,json={'status':'Interview','notes':'Recruiter call'}).status_code==200
    assert client.get('/api/applications',headers=h).json()[0]['status']=='Interview'
    resume=client.post(f'/api/resumes/{jobid}',headers=h)
    assert resume.status_code==200 and resume.content.startswith(b'%PDF-')
    assert len(client.get('/api/resumes',headers=h).json())==1
    bounty=client.get('/api/bounties').json()[0]
    claim=client.post(f"/api/bounties/{bounty['id']}/claim",headers=h)
    assert claim.status_code==201,claim.text
    cid=claim.json()['id']
    assert client.post(f'/api/claims/{cid}/submit',headers=h,json={'github_url':'https://github.com/sample/project','notes':'Working solution'}).status_code==200
    assert client.get('/api/review/queue',headers=h).status_code==403
    reviewer=auth('reviewer@test.example','Reviewer Demo')
    with db.connect() as conn:
        conn.execute("UPDATE users SET role='reviewer' WHERE email=?",('reviewer@test.example',))
    review=client.post(f'/api/review/{cid}',headers=reviewer,json={'score':5,'decision':'approved','feedback':'Meets all acceptance criteria.'})
    assert review.status_code==200,review.text
    assert client.get('/api/leaderboard').json()[0]['points']>0

def test_permissions_and_validations(tmp_path):
    db.DB_PATH=tmp_path/'test2.sqlite3';db.init()
    h1=auth('owner@example.test','Owner Test')
    h2=auth('other@example.test','Other Test')
    saved=client.post('/api/applications',headers=h1,json={'job_id':1,'status':'Saved'}).json()
    assert client.patch(f"/api/applications/{saved['id']}",headers=h2,json={'status':'Offer'}).status_code==404
    assert client.delete(f"/api/applications/{saved['id']}",headers=h2).status_code==404
    assert client.post('/api/register',json={'name':'Repeat','email':'owner@example.test','password':'StrongPass123!'}).status_code==409
    assert client.post('/api/jobs/import',headers=h1,json={'title':'Test job','company':'Sample Co','description':'this is a long description','work_mode':'Invalid'}).status_code==422
    assert client.put('/api/profile',headers=h1,json={'github':'https://evil.example/attacker'}).status_code==422
    assert client.get('/api/jobs?search=nonexistent-search-term').json()==[]