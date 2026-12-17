import os,joblib,pandas as pd
from fastapi import FastAPI,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from .schemas import Job
from src.preprocessing import prepare_frame
from src.decision_engine import decide
from src.explain import explain_pipeline
app=FastAPI(title='IMDX Transfer Failure Early Warning API',version='1.0')
cors_origins=[origin.strip().rstrip('/') for origin in os.getenv('CORS_ORIGINS','').split(',') if origin.strip()]
if cors_origins:
 app.add_middleware(CORSMiddleware,allow_origins=cors_origins,allow_credentials=False,allow_methods=['GET','POST'],allow_headers=['Content-Type'])
MODEL=joblib.load('models/champion_model.joblib') if os.path.exists('models/champion_model.joblib') else None
META=__import__('json').load(open('models/model_metadata.json')) if os.path.exists('models/model_metadata.json') else {}
def is_supported(d):
 for c in ['tenant_id','file_type','protocol','source','region','quota_warning']:
  if d.get(c) is None or str(d[c]) not in [str(v) for v in META.get('categories',{}).get(c,[])]: return False
 for c in ['size_mb','hour_of_day','day_of_week','concurrent_jobs','queue_depth','dest_latency_ms','chunk_size_mb']:
  try: lo,hi=META.get('ranges',{}).get(c,(-float('inf'),float('inf'))); v=float(d[c])
  except Exception: return False
  if not lo<=v<=hi:return False
 return True
@app.get('/')
def root():
 return HTMLResponse('''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#101c2c">
<title>IMDX | Transfer risk</title>
<style>
:root{color-scheme:light;--ink:#17283b;--muted:#758396;--line:#e6ebf0;--paper:#fff;--canvas:#f3f6f8;--teal:#20a88a;--navy:#101c2c;--shadow:0 18px 50px #12243a0d}
*{box-sizing:border-box}body{margin:0;background:var(--canvas);color:var(--ink);font:15px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}a{color:inherit;text-decoration:none}
.topbar{height:72px;background:var(--navy);color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 max(calc((100vw - 1200px)/2),28px)}
.brand{display:flex;align-items:center;gap:12px;font-weight:750;letter-spacing:-.03em}.brand-mark{width:34px;height:34px;border-radius:11px;background:linear-gradient(145deg,#4de0b0,#138a82);display:grid;place-items:center;color:#0c2430;font-size:18px}.brand-name{font-size:17px}.brand-sub{display:block;color:#94a2b3;font-size:11px;font-weight:500;letter-spacing:.03em;margin-top:-3px}
.top-right{display:flex;align-items:center;gap:20px;color:#c3ccd5;font-size:13px}.status{display:flex;align-items:center;gap:8px}.status-dot{width:7px;height:7px;border-radius:50%;background:#4dd7a9;box-shadow:0 0 0 4px #4dd7a91b}.docs{border:1px solid #344354;border-radius:8px;padding:8px 12px}.docs:hover{background:#ffffff0b}
main{max-width:1200px;margin:0 auto;padding:42px 28px 56px}.eyebrow{display:flex;align-items:center;gap:9px;color:#718092;font-size:11px;font-weight:750;letter-spacing:.13em;text-transform:uppercase}.eyebrow-line{width:22px;height:2px;background:var(--teal);border-radius:3px}
.hero{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin:12px 0 28px}.hero h1{font-size:clamp(30px,4vw,42px);line-height:1.12;letter-spacing:-.045em;margin:0 0 10px;font-weight:720}.hero p{margin:0;color:var(--muted);max-width:620px;font-size:15px}.model-tag{white-space:nowrap;display:flex;gap:8px;align-items:center;padding:9px 13px;border:1px solid #dce5e7;border-radius:999px;background:#fff;color:#506173;font-size:12px;font-weight:650}.model-tag span{color:#128b73}
.layout{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(330px,.8fr);gap:22px;align-items:start}.panel{background:var(--paper);border:1px solid #e8edf1;border-radius:16px;box-shadow:var(--shadow)}.form-panel{padding:26px 28px 24px}.panel-heading{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;padding-bottom:19px;border-bottom:1px solid var(--line);margin-bottom:20px}.panel-heading h2{font-size:17px;letter-spacing:-.02em;margin:0 0 4px}.panel-heading p{font-size:12px;color:var(--muted);margin:0}.step-label{border-radius:6px;background:#edf8f5;color:#18876f;padding:5px 9px;font-size:11px;font-weight:700;white-space:nowrap}
.section-title{display:flex;align-items:center;gap:9px;font-size:12px;font-weight:750;color:#536273;margin:19px 0 12px}.section-title:first-child{margin-top:0}.section-icon{width:22px;height:22px;display:grid;place-items:center;background:#eff5f5;color:#178c77;border-radius:7px;font-size:12px}
.fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:13px 15px}.field.full{grid-column:1/-1}.field label{display:flex;justify-content:space-between;gap:8px;font-size:12px;font-weight:650;color:#35465a;margin-bottom:6px}.field label small{font-weight:450;color:#96a1ae}.field input,.field select{width:100%;height:42px;border:1px solid #dce3e9;border-radius:8px;background:#fff;padding:0 11px;color:#25364a;font:inherit;font-size:13px;outline:none;transition:border-color .15s,box-shadow .15s}.field input:focus,.field select:focus{border-color:#3ab89b;box-shadow:0 0 0 3px #30b7951c}.field input::placeholder{color:#aab4bf}.field-hint{margin:5px 0 0;color:#9aa5b1;font-size:10px}
.inline-fields{display:grid;grid-template-columns:1fr 1fr;gap:10px}.submit-row{display:flex;align-items:center;justify-content:space-between;gap:18px;border-top:1px solid var(--line);margin-top:23px;padding-top:20px}.privacy-note{font-size:11px;color:#8895a3}.submit{border:0;border-radius:9px;background:var(--navy);color:#fff;min-height:44px;padding:0 18px;font:inherit;font-size:13px;font-weight:650;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:10px;transition:transform .15s,background .15s;white-space:nowrap}.submit:hover{background:#20364c;transform:translateY(-1px)}.submit:disabled{opacity:.65;cursor:wait;transform:none}.arrow{font-size:17px;color:#59d1ae}
.result-panel{padding:25px;position:sticky;top:20px;overflow:hidden}.result-panel:before{content:"";position:absolute;width:210px;height:210px;border-radius:50%;background:#eaf7f3;right:-110px;top:-115px}.result-header{position:relative;display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}.result-header h2{font-size:16px;margin:0;letter-spacing:-.02em}.live-badge{font-size:10px;font-weight:750;color:#14866f;background:#eaf7f3;border-radius:999px;padding:5px 8px;letter-spacing:.04em}
.empty-state{position:relative;text-align:center;border:1px dashed #d9e2e8;border-radius:12px;padding:33px 18px 30px;background:linear-gradient(145deg,#fbfdfd,#f8fafb)}.empty-icon{margin:0 auto 14px;width:50px;height:50px;border-radius:16px;background:#eaf7f3;color:#168d74;display:grid;place-items:center;font-size:23px}.empty-state h3{margin:0 0 6px;font-size:14px}.empty-state p{margin:0 auto;color:#8492a1;font-size:12px;max-width:240px}
.risk-result{position:relative}.risk-top{display:flex;align-items:center;gap:20px;padding:13px 0 22px}.risk-gauge{--risk:0deg;width:100px;height:100px;flex:0 0 100px;border-radius:50%;background:conic-gradient(var(--risk-color,#20a88a) var(--risk),#e9eef1 0);display:grid;place-items:center;position:relative}.risk-gauge:before{content:"";position:absolute;inset:8px;background:#fff;border-radius:50%}.risk-gauge strong{position:relative;font-size:19px;letter-spacing:-.04em}.risk-copy small{color:#8592a0;font-size:11px}.risk-copy h3{margin:3px 0 2px;font-size:17px}.risk-copy p{margin:0;color:#8492a0;font-size:11px}.decision-pill{display:inline-flex;margin-top:7px;padding:4px 8px;border-radius:999px;font-size:10px;font-weight:800;letter-spacing:.07em;background:#edf8f5;color:#16866e}.decision-pill.alert{background:#fff0ed;color:#c4513c}.decision-pill.review{background:#fff6e5;color:#9a6a13}
.reason-title{display:flex;align-items:center;justify-content:space-between;border-top:1px solid var(--line);padding-top:17px;margin-top:2px}.reason-title h3{margin:0;font-size:12px}.reason-title span{font-size:10px;color:#98a3ae}.reasons{list-style:none;padding:0;margin:12px 0 0;display:grid;gap:9px}.reasons li{display:flex;align-items:flex-start;gap:10px;padding:10px 11px;border:1px solid #edf0f2;border-radius:9px;background:#fcfdfd;font-size:11px;line-height:1.45;color:#566578}.reason-bullet{flex:0 0 7px;height:7px;border-radius:50%;background:#27ae8c;margin-top:4px}.model-version{border-top:1px solid var(--line);margin-top:17px;padding-top:13px;display:flex;justify-content:space-between;color:#9aa5b0;font-size:10px}
.error-message{position:relative;color:#b74536;background:#fff1ef;border:1px solid #f6d5d0;border-radius:9px;padding:12px;font-size:12px}.footer-note{text-align:center;color:#a1abb5;font-size:10px;margin-top:22px}
@media(max-width:850px){.layout{grid-template-columns:1fr}.result-panel{position:relative;top:auto}.hero{align-items:flex-start;flex-direction:column;gap:16px}.top-right{gap:12px}}
@media(max-width:540px){.topbar{height:64px;padding:0 18px}.top-right .status{display:none}main{padding:30px 16px 38px}.hero h1{font-size:32px}.form-panel,.result-panel{padding:20px 17px}.fields{grid-template-columns:1fr;gap:12px}.field.full{grid-column:auto}.submit-row{align-items:flex-start;flex-direction:column}.submit{width:100%}.risk-top{gap:14px}.risk-gauge{width:84px;height:84px;flex-basis:84px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{scroll-behavior:auto!important;transition:none!important}}
</style>
</head>
<body>
<header class="topbar">
 <a class="brand" href="/" aria-label="IMDX home"><span class="brand-mark">↗</span><span class="brand-name">imdx<span class="brand-sub">TRANSFER INTELLIGENCE</span></span></a>
 <div class="top-right"><span class="status"><i class="status-dot"></i> Risk engine ready</span><a class="docs" href="/docs">API docs <span aria-hidden="true">↗</span></a></div>
</header>
<main>
 <div class="eyebrow"><span class="eyebrow-line"></span> EARLY WARNING SYSTEM</div>
 <section class="hero">
  <div><h1>Know the risk<br>before the transfer.</h1><p>Get a calibrated failure estimate and clear, feature-based reasons for your next transfer job.</p></div>
  <div class="model-tag"><span>●</span> Calibrated model <span style="color:#a0aab4">·</span> v1.0</div>
 </section>
 <div class="layout">
  <section class="panel form-panel">
   <div class="panel-heading"><div><h2>Transfer details</h2><p>Tell us about the job to estimate its failure risk.</p></div><span class="step-label">JOB CONFIG</span></div>
   <form id="form">
    <div class="section-title"><span class="section-icon">01</span> File &amp; destination</div>
    <div class="fields">
     <div class="field"><label for="tenant_id">Tenant ID</label><input id="tenant_id" name="tenant_id" value="tenant_008" autocomplete="organization" required></div>
     <div class="field"><label for="file_type">File type</label><input id="file_type" name="file_type" value="csv" placeholder="e.g. csv, parquet" required></div>
     <div class="field"><label for="size_mb">File size <small>MB</small></label><input id="size_mb" name="size_mb" type="number" min="0" step=".01" value="100" required></div>
     <div class="field"><label for="chunk_size_mb">Chunk size <small>MB</small></label><input id="chunk_size_mb" name="chunk_size_mb" type="number" min="0" step="1" value="16" required></div>
     <div class="field"><label for="protocol">Transfer protocol</label><select id="protocol" name="protocol"><option>https</option><option>sftp</option><option>s3</option><option>gcs</option><option>azure-blob</option></select></div>
     <div class="field"><label for="source">Submission source</label><select id="source" name="source"><option>api</option><option>upload</option><option>scheduled</option><option>partner-push</option></select></div>
     <div class="field"><label for="region">Destination region</label><input id="region" name="region" value="us-east-1" required></div>
     <div class="field"><label for="job_start_ts">Start timestamp <small>UTC</small></label><input id="job_start_ts" name="job_start_ts" value="2026-07-01 12:00:00" required></div>
    </div>
    <div class="section-title"><span class="section-icon">02</span> Current system conditions</div>
    <div class="fields">
     <div class="field"><label for="concurrent_jobs">Active tenant jobs</label><input id="concurrent_jobs" name="concurrent_jobs" type="number" min="0" step="1" value="2" required></div>
     <div class="field"><label for="queue_depth">System queue depth</label><input id="queue_depth" name="queue_depth" type="number" min="0" step="1" value="10" required></div>
     <div class="field"><label for="dest_latency_ms">Destination latency <small>ms</small></label><input id="dest_latency_ms" name="dest_latency_ms" type="number" min="0" step="1" value="100" required></div>
     <div class="field"><label for="quota_warning">Quota warning</label><select id="quota_warning" name="quota_warning"><option value="0">No warning</option><option value="1">Warning active</option></select></div>
     <div class="field"><label for="hour_of_day">Start hour <small>0-23</small></label><input id="hour_of_day" name="hour_of_day" type="number" min="0" max="23" value="12" required></div>
     <div class="field"><label for="day_of_week">Day of week <small>Mon 0 - Sun 6</small></label><input id="day_of_week" name="day_of_week" type="number" min="0" max="6" value="2" required></div>
    </div>
    <div class="submit-row"><span class="privacy-note">Your inputs are scored by the IMDX risk model.</span><button class="submit" id="submit" type="submit"><span>Estimate transfer risk</span><span class="arrow" aria-hidden="true">→</span></button></div>
   </form>
  </section>
  <aside class="panel result-panel" aria-live="polite">
   <div class="result-header"><h2>Risk assessment</h2><span class="live-badge">READY</span></div>
   <div id="result"><div class="empty-state"><div class="empty-icon" aria-hidden="true">⌁</div><h3>Your result will appear here</h3><p>Enter the transfer details, then run an estimate to see the risk and its main drivers.</p></div></div>
   <div class="footer-note">Estimates are decision support, not a guarantee of transfer outcome.</div>
  </aside>
 </div>
</main>
<script>
const form=document.getElementById('form'),result=document.getElementById('result'),submit=document.getElementById('submit');
const numericFields=['size_mb','hour_of_day','day_of_week','concurrent_jobs','queue_depth','dest_latency_ms','chunk_size_mb','quota_warning'];
function showError(message){result.replaceChildren();const p=document.createElement('p');p.className='error-message';p.textContent=message;result.append(p)}
function renderPrediction(data){
 result.replaceChildren();
 const wrap=document.createElement('div');wrap.className='risk-result';
 const top=document.createElement('div');top.className='risk-top';
 const gauge=document.createElement('div');gauge.className='risk-gauge';gauge.style.setProperty('--risk',`${Math.max(0,Math.min(100,data.p_fail*100))}%`);
 const metric=document.createElement('strong');metric.textContent=`${(data.p_fail*100).toFixed(1)}%`;gauge.append(metric);
 const copy=document.createElement('div');copy.className='risk-copy';
 const small=document.createElement('small');small.textContent='Predicted failure probability';
 const title=document.createElement('h3');title.textContent='Transfer risk';
 const decision=document.createElement('span');decision.className=`decision-pill ${data.decision===1?'alert':data.decision===0?'':'review'}`;decision.textContent=data.decision===1?'HIGH RISK':data.decision===0?'LOW RISK':'REVIEW REQUIRED';
 copy.append(small,title,decision);top.append(gauge,copy);wrap.append(top);
 const heading=document.createElement('div');heading.className='reason-title';
 const reasonTitle=document.createElement('h3');reasonTitle.textContent='What is influencing this score?';
 const reasonHint=document.createElement('span');reasonHint.textContent='TOP MODEL FACTORS';heading.append(reasonTitle,reasonHint);wrap.append(heading);
 const list=document.createElement('ul');list.className='reasons';
 for(const reason of data.reasons||[]){const item=document.createElement('li');const bullet=document.createElement('i');bullet.className='reason-bullet';const text=document.createElement('span');text.textContent=reason;item.append(bullet,text);list.append(item)}
 wrap.append(list);
 const version=document.createElement('div');version.className='model-version';const label=document.createElement('span');label.textContent='MODEL VERSION';const value=document.createElement('strong');value.textContent=data.model_version||'v1.0';version.append(label,value);wrap.append(version);
 result.append(wrap);
}
form.addEventListener('submit',async event=>{
 event.preventDefault();
 const data=Object.fromEntries(new FormData(form));
 numericFields.forEach(key=>data[key]=Number(data[key]));
 data.job_id=`ui-${Date.now()}`;
 submit.disabled=true;submit.querySelector('span').textContent='Checking transfer...';
 result.innerHTML='<div class="empty-state"><div class="empty-icon" aria-hidden="true">…</div><h3>Analyzing your transfer</h3><p>Scoring the job details and preparing its explanation.</p></div>';
 try{
  const response=await fetch('/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  const payload=await response.json();
  if(!response.ok)throw new Error(typeof payload.detail==='string'?payload.detail:'Please check the entered job details and try again.');
  renderPrediction(payload);
 }catch(error){showError(error.message||'Unable to reach the risk service. Please try again.')}
 finally{submit.disabled=false;submit.querySelector('span').textContent='Estimate transfer risk'}
});
</script>
</body>
</html>''')
@app.get('/health')
def health(): return {'status':'ok' if MODEL else 'model_not_loaded'}
@app.get('/model-info')
def info(): return {'model_version':'v1.0','loaded':MODEL is not None}
def one(j):
 if MODEL is None: raise HTTPException(503,'Model is not trained')
 dct=j.model_dump(); frame=prepare_frame(pd.DataFrame([dct])); p=float(MODEL.predict_proba(frame)[:,1][0]); supported=is_supported(dct); d=decide(p,supported); reasons=explain_pipeline(MODEL,frame,top_n=3) if supported else ['Input is outside training support; human review is required.']*3; return {'p_fail':p,'decision':d,'reasons':reasons,'model_version':'v1.0'}
@app.post('/predict')
def predict(j:Job): return one(j)
@app.post('/predict/batch')
def batch(js:list[Job]):
 if len(js)>1000: raise HTTPException(422,'Maximum 1000 records')
 if MODEL is None: raise HTTPException(503,'Model is not trained')
 if not js: return {'predictions':[]}
 frame=prepare_frame(pd.DataFrame([j.model_dump() for j in js]))
 dcts=[j.model_dump() for j in js]; supported=[is_supported(d) for d in dcts]; probs=MODEL.predict_proba(frame)[:,1]
 batch_reasons=explain_pipeline(MODEL,frame,top_n=3,by_row=True)
 rows=[]
 for i,p in enumerate(probs):
  rows.append({'p_fail':float(p),'decision':decide(float(p),supported[i]),'reasons':batch_reasons[i] if supported[i] else ['Input is outside training support; human review is required.']*3,'model_version':'v1.0'})
 return {'predictions':rows}
