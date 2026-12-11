"""Reproducible six-page PDF report for the CareerWay course implementation."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'docs'/'Assignment3_Report.pdf'
W,H=A4
INK=HexColor('#18181B'); TEAL=HexColor('#0F766E'); SLATE=HexColor('#334155'); LIGHT=HexColor('#F4F4F2'); LINE=HexColor('#D8DDE1'); AMBER=HexColor('#B45309')
c=canvas.Canvas(str(OUT), pagesize=A4)
c.setTitle('CareerWay | Assignment 3 Website Implementation | CS344')

def text(x,y,s,size=9,bold=False,color=INK):
    c.setFillColor(color);c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x,y,str(s))

def wrap(s,maxw,size=9,font='Helvetica'):
    words=str(s).split();lines=[];line=''
    for w in words:
        tryit=(line+' '+w).strip()
        if stringWidth(tryit,font,size)>maxw and line:lines.append(line);line=w
        else:line=tryit
    if line:lines.append(line)
    return lines

def para(s,x,y,maxw=500,size=9,leading=13,color=SLATE):
    for row in wrap(s,maxw,size):text(x,y,row,size,color=color);y-=leading
    return y

def heading(s,y):
    c.setStrokeColor(LINE);c.line(40,y-9,W-40,y-9)
    text(40,y,s,12,True,INK)
    return y-29

def page(n,title,subtitle):
    c.setFillColor(TEAL);c.rect(0,H-14,W,14,fill=1,stroke=0)
    text(40,H-43,'CAREERWAY  /  CS344 WEB ENGINEERING',9,True,TEAL)
    text(40,H-76,title,21,True)
    text(40,H-98,subtitle,9,color=SLATE)
    c.setStrokeColor(LINE);c.line(40,H-109,W-40,H-109)
    text(40,29,'CareerWay  |  Website Implementation  |  December 2026',7,color=SLATE)
    text(W-55,29,f'{n} / 6',7,True,TEAL)

def show(img,x,y,w,h):
    p=ROOT/'screenshots'/img
    c.setFillColor(LIGHT);c.rect(x,y,w,h,fill=1,stroke=0)
    if p.exists():
        from PIL import Image
        im=Image.open(p)
        iw,ih=im.size
        # Top-anchored crop rather than distorted full-page screenshot
        target_ratio=w/h
        crop_h=min(ih,int(iw/target_ratio))
        im=im.crop((0,0,iw,crop_h))
        c.drawImage(ImageReader(im),x,y,w,h,preserveAspectRatio=True,anchor='c')
    c.setStrokeColor(LINE);c.rect(x,y,w,h,fill=0,stroke=1)

# PAGE 1
page(1,'Website implementation','Project recap, refinements and SRS scope')
y=H-139
y=heading('1  Project recap and refinements',y)
y=para('CareerWay is a student-focused career platform joining job discovery, profile-based matching, tailored resumes, application progress, and GitHub-backed coding bounties. It targets university students, graduates, recruiters and placement officers.',40,y,510);y-=13
y=para('Assignment 2 added job-linked bounties and a dedicated manual external-job import modal. Assignment 3 realizes the candidate-to-reviewer workflow as a working browser, API and persistent database application.',40,y,510);y-=14
y=heading('2  Implemented SRS requirements',y)
requirements=[
 ('FR-01 / FR-02','JWT login and role gates; persistent candidate profiles, education and skills.'),
 ('FR-03 / FR-04','SQLite job filters/import; ATS-style skill match and explicit gaps.'),
 ('FR-05 / FR-06','Missing-skill bounty recommendations; 48-hour claim windows.'),
 ('FR-07 / FR-08','GitHub evidence submission; role-restricted 1-5 reviewer rubric.'),
 ('FR-09 / FR-10','Approved submissions yield badges/points and a public leaderboard.'),
 ('FR-11 / FR-13','Saved-fact PDF resume generation, linked approved proof, and version history.'),
 ('FR-12 / FR-14','Persistent Kanban stages and 36 fictional seed job rows + 12 bounties.')]
for code,meaning in requirements:
    text(43,y,code,8,True,TEAL); y=para(meaning,158,y,391,8.5,12)-4
y-=12
y=heading('3  Future work and transparent scope changes',y)
y=para('Deferred: live authorized job APIs, production-grade identity/session security, recruiter posting tools, automated expiration workers, stronger semantic AI matching, and cloud CI/deployment. Skill-overlap scores are not certified ATS scores.',40,y,510);y-=11
y=para('The originally proposed React/MySQL stack was simplified to standards-based JavaScript + FastAPI + SQLite to create a self-contained offline evaluable application. Assignment 3 permits these alternatives.',40,y,510)
c.showPage()

# PAGE 2
page(2,'Technology and architecture','Browser API calls -> FastAPI service -> SQLite relational storage')
y=H-138
y=heading('4  Chosen implementation stack',y)
for a,b in [('Frontend','HTML5, external CSS, vanilla JavaScript. Responsive pages, accessible forms, dark mode, no build process.'),('Backend','Python FastAPI and Pydantic validation. JSON REST interfaces and role-specific routes.'),('Persistence','SQLite with foreign keys and prepared parameters. Local demo launches without a DB server.'),('Authentication','PBKDF2-SHA256 with unique salt; signed HS256 JWT; ownership/role checks.'),('PDF export','ReportLab creates tailored candidate resumes. Approved GitHub proof links are embedded.'),('Testing','Pytest/FastAPI TestClient integration tests and Chromium desktop/mobile render captures.')]:
    text(42,y,a,9,True,TEAL);y=para(b,154,y,395,8.6,12)-8
y-=11
y=heading('5  Data flow',y)
for x,w,label in [(40,125,'Browser / JS UI'),(221,147,'FastAPI / Pydantic'),(424,128,'SQLite tables')]:
    c.setFillColor(LIGHT);c.roundRect(x,y-43,w,42,3,fill=1,stroke=0);text(x+10,y-27,label,9,True)
text(175,y-28,'->',15,True,TEAL);text(379,y-28,'->',15,True,TEAL)
y-=78
y=heading('6  Relational schema (tables and essential fields)',y)
for a,b in [('users','id, name, email UNIQUE, password_hash, role, created_at'),('profiles','user_id FK, headline, education, skills, location, target_role, github, about'),('jobs','id, title, company, location, work_mode, job_type, salary, skills, description, owner_id FK'),('applications','id, user_id FK, job_id FK, status, notes, updated_at; unique user/job'),('bounties','id, title, description, skills, difficulty, points, job_id FK, active'),('claims','id, bounty_id FK, user_id FK, status, expires_at, github_url, score, feedback'),('resumes','id, user_id FK, job_id FK, filename, created_at')]:
    text(43,y,a,8.2,True,TEAL);y=para(b,139,y,411,8.1,11)-5
c.showPage()

# PAGE 3
page(3,'Frontend implementation','Representative desktop and mobile browser captures from the running demo')
text(40,H-137,'7  Landing and job discovery',12,True)
show('desktop_home.png',40,H-400,340,240)
show('mobile_home.png',402,H-400,150,240)
text(40,H-415,'Desktop landing page: responsive hero, primary workflow actions, example match.',8,color=SLATE)
show('desktop_jobs.png',40,H-688,340,244)
show('mobile_jobs.png',402,H-688,150,244)
text(40,H-705,'Job feed: real database results with accessible text search and filters.',8,color=SLATE)
c.showPage()

# PAGE 4
page(4,'Interactive candidate workflow','Role matching, tracking and tailored PDF generation')
text(40,H-137,'8  Match analyzer and skill gaps',12,True)
show('desktop_match.png',40,H-344,330,187)
show('mobile_match.png',389,H-344,163,187)
text(40,H-358,'Match endpoint: browser -> bearer token -> profile + job DB reads -> skill gap JSON.',8,color=SLATE)
text(40,H-388,'9  Application tracker and resume preview',12,True)
show('desktop_tracker.png',40,H-615,240,202)
show('desktop_resume.png',296,H-615,256,202)
y=H-637
y=para('Tracker: saving/advancing a job updates the applications table, so a reload retains its stage. Resume: the selected job and stored candidate facts generate a real PDF response; the resumes table records each version. PDF output never invents credentials.',40,y,512,8.8,13)
c.showPage()

# PAGE 5
page(5,'GitHub proof verification','Bounty submission, reviewer-only decision and verified points')
text(40,H-137,'10  Claim, submit and review evidence',12,True)
show('desktop_bounties.png',40,H-375,325,213)
show('desktop_review.png',380,H-375,172,213)
y=H-400
y=para('Claim: POST /api/bounties/{id}/claim stores bounty_id, user_id, status, and expiry (48 hours). Submit: POST /api/claims/{id}/submit stores a validated HTTPS GitHub URL and notes. Review: a reviewer-only POST /api/review/{id} records a 1-5 score, feedback, and approval or requested revisions.',40,y,510,9,13);y-=12
y=para('Awarded skill badges and leaderboard points are calculated only from approved claim records; candidates cannot approve their own work. The code does not run untrusted submissions.',40,y,510,9,13);y-=18
y=heading('11  Functional checks executed',y)
for line in ['PASS: registration, login and salted password validation.', 'PASS: profile saving, job import/search and exact overlap score.', 'PASS: application ownership and cross-user write denial.', 'PASS: 48-hour claim, GitHub evidence, reviewer role restriction.', 'PASS: 1-5 rubric approval, points, PDF generation and version history.']:
    text(49,y,'[PASS]',8,True,TEAL);y=para(line.replace('PASS: ',''),96,y,450,8.8,12)-6
text(40,y-6,'Automated run: pytest -q -> 2 integration tests passed. Screenshots: Chromium renderer.',8,color=SLATE)
c.showPage()

# PAGE 6
page(6,'Version control and contribution','Repository: github.com/M-TALHA24/Careerway')
y=H-140
y=heading('12  Repository and collaboration evidence',y)
y=para('Main repository: https://github.com/M-TALHA24/Careerway. The initial implementation commits were created using the connected account. Real per-member commit evidence and branches/pull requests must be added by teammates before the group submits to the LMS. No fictional contributions or screenshots are claimed.',40,y,510,9,13);y-=17
y=heading('13  Contribution table (planned ownership, not verified commits)',y)
for a,b in [('Muhammad Talha','Backend REST endpoints, authentication, matching and resume PDF.'),('Shaheer Ahmed Qaiser','Database/bounty flow, review process and automated test responsibility.'),('Shehroz Shoukat Ali','UI layout, navigation, job views, accessibility and mobile QA.')]:
    c.setFillColor(LIGHT);c.rect(40,y-20,512,27,fill=1,stroke=0)
    text(47,y-10,a,8.4,True,INK)
    y-=38
    y=para(b,47,y,500,8.5,12)-7
y-=5
y=heading('14  Challenges and lessons',y)
for a,b in [('Offline repeatability','The SRS listed external job sources; the MVP uses 36 fictional jobs plus manual text import so assessors can work without APIs.'),('Role-specific data integrity','Ownership checks and reviewer-only endpoints prevent candidates from changing others\' applications or self-awarding points.'),('Visual consistency on small screens','The same shared components stack on narrow screens; the navigation becomes a mobile menu, and Kanban supports horizontal scrolling.')]:
    text(43,y,a,9,True,TEAL);y-=14;y=para(b,43,y,500,8.5,12)-11
y-=2
text(40,y,'Submission check before grading',10,True,INK);y-=16
y=para('Each teammate should make meaningful personal commits, rehearse the workflow, and capture the genuine GitHub history/contributors page. Replace planned responsibility rows with what was actually completed. A deployed public site and production hardening are outside this classroom demonstration.',40,y,510,8.5,12)
c.save()
print(OUT)