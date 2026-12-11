"""Capture real rendered web UI in a locked-down browser with API calls proxied via Python."""
from pathlib import Path
import json
import httpx
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'screenshots'; OUT.mkdir(exist_ok=True)
BASE='http://127.0.0.1:8765'
html=(ROOT/'public/index.html').read_text()
# No remote fonts or links are necessary for screen rendering.
html=html.replace('<script src="/assets/app.js" defer></script>','')
html=html.replace('<link href="/assets/style.css" rel="stylesheet">','')
html=html.replace('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>','')
html=__import__('re').sub(r'<link href="https://fonts.googleapis.com[^>]+>', '', html)
css=(ROOT/'public/style.css').read_text();js=(ROOT/'public/app.js').read_text()
with httpx.Client(base_url=BASE) as api:
    auth=api.post('/api/login',json={'email':'candidate@careerway.demo','password':'DemoPass123!'}).json()
    review=api.post('/api/login',json={'email':'reviewer@careerway.demo','password':'DemoPass123!'}).json()
    candidate_headers={'Authorization':'Bearer '+auth['token']}
    # Seed realistic, fictional status cards for screenshot evidence only.
    for job_id,stage in [(1,'Saved'),(2,'Applied'),(3,'Interview'),(4,'Offer')]:
        api.post('/api/applications',headers=candidate_headers,json={'job_id':job_id,'status':stage})
    claim=api.post('/api/bounties/1/claim',headers=candidate_headers)
    if claim.status_code==201:
        api.post(f"/api/claims/{claim.json()['id']}/submit",headers=candidate_headers,json={'github_url':'https://github.com/example/proof','notes':'Implemented a JWT endpoint and unit tests.'})
    paths=[('home','',None),('jobs','',None),('jobs','?job=1','match'),('dashboard','',None),('profile','',None),('resume','',None),('tracker','',None),('bounties','',None),('leaderboard','',None),('review','',None),('login','',None)]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'],headless=True)
        for size,viewport in [('desktop',{'width':1366,'height':900}),('mobile',{'width':390,'height':844})]:
            for route,query,alias in paths:
                page=browser.new_page(viewport=viewport,device_scale_factor=1)
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                who=review if route=='review' else auth
                def bridge(source,url,opts=None):
                    opts=opts or {};method=opts.get('method','GET');headers=opts.get('headers',{});body=opts.get('body')
                    try:
                        res=api.request(method,url,headers=headers,content=body)
                        return {'status':res.status_code,'body':res.text,'contentType':res.headers.get('content-type','application/json')}
                    except Exception as exc:
                        return {'status':503,'body':json.dumps({'detail':str(exc)}),'contentType':'application/json'}
                page.expose_binding('bridgeApi',bridge)
                page.set_content(html,wait_until='domcontentloaded')
                config=f"""
                window.__CAREERWAY_SCREENSHOT_ROUTE={json.dumps(route)};
                window.__CAREERWAY_SCREENSHOT_QUERY={json.dumps(query)};
                const fakeLocal={{careerway_theme:'light'}};
                const fakeSession={{careerway_token:{json.dumps(who['token'])},careerway_user:{json.dumps(json.dumps(who['user']))}}};
                Object.defineProperty(window,'localStorage',{{configurable:true,value:{{getItem(k){{return fakeLocal[k]||null}},setItem(k,v){{fakeLocal[k]=String(v)}},removeItem(k){{delete fakeLocal[k]}}}}}});
                Object.defineProperty(window,'sessionStorage',{{configurable:true,value:{{getItem(k){{return fakeSession[k]||null}},setItem(k,v){{fakeSession[k]=String(v)}},removeItem(k){{delete fakeSession[k]}}}}}});
                window.fetch=async (url,opts={{}})=>{{const result=await window.bridgeApi(url,opts);return new Response(result.body,{{status:result.status,headers:{{'content-type':result.contentType}}}})}};
                """
                page.evaluate(config)
                page.add_style_tag(content=css)
                page.add_script_tag(content=js)
                page.wait_for_timeout(750)
                name=alias or route
                page.screenshot(path=str(OUT/f'{size}_{name}.png'),full_page=True)
                print('CAPTURED',size,name,'len',len(page.locator('main').inner_text()),'ERRORS',errors[:2])
                page.close()
        browser.close()