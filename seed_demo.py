"""Creates fictional sample accounts for local demonstrations only."""
from db import connect, init
from app import password_hash

init()
accounts = [
 ('Ayesha Malik','candidate@careerway.demo','candidate','React,JavaScript,HTML,CSS,Git','Frontend Developer Intern'),
 ('Campus Reviewer','reviewer@careerway.demo','reviewer','',''),
]
with connect() as c:
 for name,email,role,skills,target in accounts:
  row=c.execute('SELECT id FROM users WHERE email=?',(email,)).fetchone()
  if row: continue
  user_id=c.execute('INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)',
      (name,email,password_hash('DemoPass123!'),role)).lastrowid
  c.execute('INSERT INTO profiles(user_id,headline,education,skills,location,target_role,github,about) VALUES(?,?,?,?,?,?,?,?)',
       (user_id,'Aspiring software engineer' if role=='candidate' else '',
        'BS Software Engineering (in progress)' if role=='candidate' else '',skills,
        'Islamabad, Pakistan',target,'https://github.com/example' if role=='candidate' else '',
        'Building practical skills with student projects.' if role=='candidate' else ''))
print('Demo accounts available: candidate@careerway.demo, reviewer@careerway.demo')
print('Demo password (local seed only): DemoPass123!')