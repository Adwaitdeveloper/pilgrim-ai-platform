import { useEffect, useState } from 'react'
import { api } from './api'
import { LayoutDashboard, ShoppingBag, Network, Activity, Sparkles, ShieldCheck, Database, Search, ChartNoAxesCombined } from 'lucide-react'

type Mode='ops'|'store'|'hub'
const money=(n:number)=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n||0)
function App(){
 const [mode,setMode]=useState<Mode>('ops'),[health,setHealth]=useState('checking')
 useEffect(()=>{api('/api/health').then(()=>setHealth('API connected')).catch(()=>setHealth('API offline — start FastAPI'))},[])
 return <div className="app">
  <header className="topbar"><div className="brand"><span className="brandmark">P</span><div><b>PILGRIM AI</b><small>COMMERCE INTELLIGENCE</small></div></div>
   <nav>{([{id:'ops',label:'Internal Ops',icon:LayoutDashboard},{id:'store',label:'Consumer Storefront',icon:ShoppingBag},{id:'hub',label:'Architecture Hub',icon:Network}] as const).map(x=><button className={mode===x.id?'active':''} onClick={()=>setMode(x.id)} key={x.id}><x.icon size={16}/>{x.label}</button>)}</nav>
   <span className="status"><i/> {health}</span>
  </header>
  <main>{mode==='ops'?<Ops/>:mode==='store'?<Store/>:<Hub/>}</main>
  <footer><span>Independent portfolio demonstration · Not affiliated with Pilgrim</span><span>Data: synthetic fixtures unless explicitly marked otherwise</span></footer>
 </div>
}
function Panel({title,sub,children}:{title:string,sub?:string,children:any}){return <section className="panel"><div className="panelhead"><div><h3>{title}</h3>{sub&&<p>{sub}</p>}</div></div>{children}</section>}
function Ops(){
 const [ticket,setTicket]=useState('My skin feels dry and tight after using glycolic acid and retinol.'),[triage,setTriage]=useState<any>(null),[bundle,setBundle]=useState<any>(null),[claim,setClaim]=useState('This serum cures acne and guarantees permanent results.'),[audit,setAudit]=useState<any>(null),[pipeline,setPipeline]=useState<any>(null),[search,setSearch]=useState('ceramide hydration'),[hits,setHits]=useState<any>(null),[roi,setRoi]=useState<any>(null),[busy,setBusy]=useState('')
 const [aiMessage, setAiMessage] = useState('')
 const [aiResult, setAiResult] = useState<any>(null)
 
 const run=async(name:string,fn:()=>Promise<any>,setter:(x:any)=>void)=>{setBusy(name);try{setter(await fn())}catch(e:any){alert(e.message)}finally{setBusy('')}}
 return <><div className="hero"><div><span className="eyebrow">OPERATIONS INTELLIGENCE / MVP</span><h1>Make every decision<br/><em>traceable.</em></h1><p>Customer experience, product intelligence and commercial workflows in one workspace.</p></div><div className="heroBadge"><Sparkles/><b>Deterministic-first AI</b><small>AI explains. Rules decide.</small></div></div>
 <div className="grid two">
  <Panel title="CX escalation & formulation triage" sub="Rule-based demonstration triage · not a medical assessment">
   <textarea value={ticket} onChange={e=>setTicket(e.target.value)}/><div className="actions"><button onClick={()=>setTicket('I have swelling and difficulty breathing after applying a new product.')} className="ghost">Load escalation sample</button><button disabled={!!busy} onClick={()=>run('triage',()=>api('/api/triage',{method:'POST',body:JSON.stringify({text:ticket})}),setTriage)}>{busy==='triage'?'Processing…':'Run triage'}</button></div>
   {triage&&<Result data={triage} title="Triage result"/>}
  </Panel>
  <Panel title="Bundle & margin architect" sub="Synthetic product prices and cost assumptions">
   <label>Customer concern<select id="concern"><option>hydration</option><option>dryness</option><option>oiliness</option><option>sun protection</option></select></label>
   <label>Budget (INR)<input id="budget" type="number" defaultValue="1500"/></label>
   <button onClick={()=>run('bundle',()=>api('/api/bundles',{method:'POST',body:JSON.stringify({concern:(document.getElementById('concern') as HTMLSelectElement).value,budget_inr:Number((document.getElementById('budget') as HTMLInputElement).value)})}),setBundle)}>Generate bundle</button>
   {bundle&&<div className="result"><b>{money(bundle.final_price_inr)}</b><p>{bundle.items.map((p:any)=>p.name).join(' · ')}</p><small>Gross margin: {bundle.gross_margin_pct??'Unavailable'}% · {bundle.cost_basis}</small></div>}
  </Panel>
  <Panel title="Marketing claim-risk auditor" sub="Versioned keyword screening; not legal approval">
   <textarea value={claim} onChange={e=>setClaim(e.target.value)}/><button onClick={()=>run('claim',()=>api('/api/claims/audit',{method:'POST',body:JSON.stringify({claim})}),setAudit)}>Audit claim</button>{audit&&<Result data={audit} title="Claim assessment"/>}
  </Panel>
  <Panel title="Bronze → Silver → Gold pipeline" sub="Executes validation and normalization on local demo catalog">
   <div className="pipeline"><span>BRONZE<small>Raw fixtures</small></span><b>→</b><span>SILVER<small>Validate / normalize</small></span><b>→</b><span>GOLD<small>Curated records</small></span></div>
   <button onClick={()=>run('pipeline',()=>api('/api/pipeline/run',{method:'POST',body:JSON.stringify({dataset:'catalog'})}),setPipeline)}>Execute pipeline</button>{pipeline&&<Result data={pipeline} title="Execution result"/>}
  </Panel>
  <Panel title="Hybrid retrieval debugger" sub="Lexical search with transparent dense-score proxy; embeddings not configured">
   <input value={search} onChange={e=>setSearch(e.target.value)}/><button onClick={()=>run('search',()=>api('/api/retrieval/search',{method:'POST',body:JSON.stringify({query:search})}),setHits)}>Search catalog</button>
   {hits&&hits.results.map((r:any)=><div className="hit" key={r.id}><b>{r.title}</b><small>Overlap {r.sparse_overlap} · proxy {r.dense_proxy_score} · fused {r.fused_score}</small><p>{r.text}</p></div>)}
  </Panel>
  <Panel title="Optional AI assistant" sub="OpenAI-compatible provider · server-side key only · human review required">
   <textarea value={aiMessage} onChange={e=>setAiMessage(e.target.value)}/>
   <button onClick={()=>run('assistant',()=>api('/api/ai/assist',{method:'POST',body:JSON.stringify({message:aiMessage})}),setAiResult)}>Ask configured AI</button>
   {aiResult&&<div className="result"><b>{aiResult.status}</b><p>{aiResult.answer||aiResult.message}</p><small>{aiResult.model||'No provider configured'}</small></div>}
  </Panel>
  <Panel title="AI FinOps & ROI simulator" sub="All values below are hypothetical user-controlled assumptions">
   <div className="actions"><button onClick={()=>run('roi',()=>api('/api/finops/roi',{method:'POST',body:JSON.stringify({monthly_tickets:1000,automation_rate_pct:35,minutes_per_ticket:6,hourly_cost_inr:250,monthly_ai_cost_inr:1200})}),setRoi)}>Calculate sample ROI</button></div>
   {roi&&<div className="metricgrid"><Metric label="Hours saved" value={roi.human_hours_saved_assumption}/><Metric label="Net projected value" value={money(roi.net_projected_value_inr)}/><Metric label="ROI" value={roi.roi_pct===null?'N/A':`${roi.roi_pct}%`}/></div>}
  </Panel>
 </div></>
}
function Result({data,title}:{data:any,title:string}){return <div className="result"><b>{title}</b><pre>{JSON.stringify(data,null,2)}</pre></div>}
function Metric({label,value}:{label:string,value:any}){return <div className="metric"><small>{label}</small><b>{value}</b></div>}
function Store(){
 const [catalog,setCatalog]=useState<any[]>([]),[weather,setWeather]=useState('UNAVAILABLE'),[cart,setCart]=useState<any[]>([]),[screen,setScreen]=useState<any>(null)
 useEffect(()=>{api('/api/catalog').then(x=>setCatalog(x.products)).catch(()=>{})},[])
 const add=(p:any)=>setCart(c=>[...c,p])
 return <><div className="hero storehero"><div><span className="eyebrow">CONSUMER EXPERIENCE / DEMO</span><h1>Care, with a little<br/><em>more clarity.</em></h1><p>Explore demo products and understand how a transparent routine assistant could work.</p></div><div className="weatherbox"><Activity/><b>Micro-climate</b><small>{weather} · No live weather provider configured</small></div></div>
 <div className="sectiontitle"><h2>Explore the catalog</h2><span className="tag">SYNTHETIC PRODUCTS</span></div><div className="productgrid">{catalog.map(p=><article className="product" key={p.id}><div className="productart"><span>{p.category.toUpperCase()}</span><Sparkles size={32}/></div><div className="productbody"><small>{p.category}</small><h3>{p.name}</h3><p>{p.description}</p><b>{money(p.price_inr)}</b><button onClick={()=>add(p)}>Add to routine</button></div></article>)}</div>
 <div className="grid two storebottom"><Panel title={`Routine cart (${cart.length})`} sub="No universal ingredient compatibility assumptions are made"><div>{cart.map((p,i)=><div className="cartrow" key={i}><span>{p.name}</span><b>{money(p.price_inr)}</b></div>)}</div>{cart.length>0&&<div className="result"><b>Review required</b><p>Product directions and verified formulation compatibility are not available for these demo records. No automated safety clearance is issued.</p><button className="ghost" onClick={()=>setCart([])}>Clear routine</button></div>}</Panel>
 <Panel title="Visual concern screening" sub="Image validation demo only; no diagnosis or inference"><p className="muted">The API accepts a supported image format and size, but vision inference is not configured. Your image is not retained by this demo endpoint.</p><input type="file" accept="image/png,image/jpeg,image/webp" onChange={async e=>{const f=e.target.files?.[0];if(!f)return;const form=new FormData();form.append('file',f);try{const r=await fetch('http://127.0.0.1:8000/api/visual-screening',{method:'POST',body:form});setScreen(await r.json())}catch{setScreen({status:'API_OFFLINE'})}}}/>{screen&&<Result data={screen} title="Screening status"/>}</Panel></div></>
}
function Hub(){
 const [arch,setArch]=useState<any>(null),[evalResult,setEvalResult]=useState<any>(null)
 useEffect(()=>{api('/api/architecture').then(setArch).catch(()=>{})},[])
 return <><div className="hero"><div><span className="eyebrow">INTERVIEWER & ARCHITECTURE HUB</span><h1>Explain the system.<br/><em>Prove the decisions.</em></h1><p>A stakeholder-ready view of the implemented MVP, its boundaries and the next engineering milestones.</p></div><div className="heroBadge"><ShieldCheck/><b>Safety by design</b><small>Unknown means review.</small></div></div>
 <div className="grid two"><Panel title="System architecture" sub="Implemented versus planned components"><div className="archflow">{(arch?.nodes||['Data Sources','Bronze','Silver','Gold','Retrieval','Guardrails','AI Gateway','Evaluation','APIs','UI','FinOps']).map((n:string,i:number)=><div key={n} className="archnode"><span>{String(i+1).padStart(2,'0')}</span>{n}</div>)}</div>{arch&&<div className="twocol"><div><b>Implemented</b>{arch.implemented.map((x:string)=><p className="check" key={x}>✓ {x}</p>)}</div><div><b>Planned / not configured</b>{arch.planned.map((x:string)=><p className="muted" key={x}>○ {x}</p>)}</div></div>}</Panel>
 <Panel title="Evaluation lab" sub="Small hand-authored test set; not a production benchmark"><p>Run the triage regression fixtures and inspect exact expected versus actual classifications.</p><button onClick={()=>api('/api/evaluation/run',{method:'POST',body:JSON.stringify({dataset_version:'demo-v1'})}).then(setEvalResult).catch(e=>alert(e.message))}>Run evaluation</button>{evalResult&&<Result data={evalResult} title="Evaluation run"/>}</Panel>
 <Panel title="Three-stage rollout"><div className="roadmap"><div><b>01 · Internal Operations</b><p>Catalog, triage, deterministic rules, bundle arithmetic and human review.</p><span className="tag good">MVP PARTIALLY IMPLEMENTED</span></div><div><b>02 · AI Intelligence Expansion</b><p>Verified RAG corpus, real embeddings, model gateway, evals and FinOps.</p><span className="tag">NEXT</span></div><div><b>03 · Consumer Experience</b><p>Weather, controlled visual observations, recommendations and routine workflows.</p><span className="tag">PARTIAL DEMO</span></div></div></Panel>
 <Panel title="Three-minute demo checklist"><ol className="demoList"><li>Run a customer ticket through triage.</li><li>Generate a budget-constrained product bundle.</li><li>Audit a marketing claim.</li><li>Execute the local data pipeline.</li><li>Inspect retrieval results and their limitations.</li><li>Open the storefront and add demo products to a routine.</li><li>Run the evaluation fixtures and discuss rollout risks.</li></ol></Panel></div></>
}
export default App
