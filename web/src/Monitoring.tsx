import React, {useEffect, useState} from 'react';
export type Thresholds = {cpu:number;memory:number;disk:number;temperature:number};
type Point = {timestamp:number;cpu:number;memory:number;disk:number|null;temperature:number|null};
type Event = {id:number;timestamp:number;key:string;message:string;active:boolean};
const defaults:Thresholds={cpu:85,memory:90,disk:90,temperature:80};
async function read<T>(path:string):Promise<T>{
 const response=await fetch('/api/v1/monitoring/'+path);
 if(!response.ok) throw Error('Request failed');
 return response.json();
}
export function useThresholds(){
 const [value,setValue]=useState<Thresholds>(defaults);
 useEffect(()=>{let live=true;const refresh=()=>read<Thresholds>('thresholds').then(v=>{if(live)setValue(v)}).catch(()=>{});
 refresh();const timer=setInterval(refresh,30000);return()=>{live=false;clearInterval(timer)}},[]);
 return value;
}
export function ResourceHistory(){
 const [points,setPoints]=useState<Point[]>([]),[error,setError]=useState(false),[hours,setHours]=useState(1);
 useEffect(()=>{let live=true;const refresh=()=>read<Point[]>('history?hours='+hours).then(v=>{if(live){setPoints(v);setError(false)}}).catch(()=>{if(live)setError(true)});
 refresh();const timer=setInterval(refresh,30000);return()=>{live=false;clearInterval(timer)}},[hours]);
 const end=Date.now()/1000, start=end-hours*3600;
 const line=(key:'cpu'|'memory'|'disk')=>points.filter(p=>p[key]!==null).map(p=>[Math.max(0,Math.min(600,(p.timestamp-start)/(end-start)*600)),110-(p[key] as number)] as const).map(p=>p.join(',')).join(' ');
 return <section className="panel history"><div className="sectiontitle"><h2>Resource history</h2><select aria-label="History range" value={hours} onChange={e=>{setPoints([]);setHours(Number(e.target.value))}}><option value={1}>1 hour</option><option value={24}>24 hours</option><option value={168}>7 days</option></select></div>
 {error?<p>History unavailable.</p>:points.length<2?<p>Collecting samples. History is recorded every 30 seconds.</p>:<>
 <div className="chart"><div className="chartlabels"><span>100%</span><span>50%</span><span>0%</span></div><svg viewBox="0 0 600 120" preserveAspectRatio="none" role="img" aria-label="CPU, memory and maximum disk usage history">
 {[10,60,110].map(y=><line key={y} x1="0" x2="600" y1={y} y2={y} stroke="var(--border)" strokeDasharray="4 4"/>)}
 {(['cpu','memory','disk'] as const).map((k,i)=><polyline key={k} points={line(k)} fill="none" stroke={['#76b7ff','#57d6a0','#e9a35c'][i]} strokeWidth="2" vectorEffect="non-scaling-stroke"/>)}
 </svg></div><div className="legend"><span>● CPU</span><span>● Memory</span><span>● Max disk</span></div></>}
 </section>
}
export function EventHistory(){
 const [events,setEvents]=useState<Event[]>([]),[error,setError]=useState(false);
 useEffect(()=>{let live=true;const refresh=()=>read<Event[]>('events').then(v=>{if(live){setEvents(v);setError(false)}}).catch(()=>{if(live)setError(true)});
 refresh();const timer=setInterval(refresh,30000);return()=>{live=false;clearInterval(timer)}},[]);
 return <section className="panel eventlist"><h2>Alert history</h2>{error?<p>History unavailable.</p>:events.length?events.map(e=><div key={e.id}><span className={'dot '+(e.active?'warn':'ok')}/><div><strong>{e.message}</strong><p>{new Date(e.timestamp*1000).toLocaleString()}</p></div></div>):<p>No alert transitions recorded.</p>}</section>
}
export function ThresholdSettings(){
 const [value,setValue]=useState<Thresholds>(defaults),[message,setMessage]=useState(''),[loaded,setLoaded]=useState(false);
 useEffect(()=>{read<Thresholds>('thresholds').then(v=>{setValue(v);setLoaded(true)}).catch(()=>setMessage('Unable to load thresholds.'))},[]);
 async function save(e:React.FormEvent){e.preventDefault();setMessage('');
  try{const r=await fetch('/api/v1/monitoring/thresholds',{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(value)});if(!r.ok)throw Error();setValue(await r.json());setMessage('Thresholds saved.')}catch{setMessage('Unable to save thresholds.')}}
 return <form className="panel settings" onSubmit={save}><h2>Alert thresholds</h2>
 {(['cpu','memory','disk','temperature'] as const).map(k=><label key={k}>{({cpu:'CPU usage (%)',memory:'Memory usage (%)',disk:'Disk usage (%)',temperature:'CPU temperature (°C)'})[k]}
 <input required type="number" min="1" max={k==='temperature'?120:100} step="any" value={value[k]} onChange={e=>setValue({...value,[k]:Number(e.target.value)})}/></label>)}
 <button className="primary" disabled={!loaded} type="submit">Save thresholds</button><p role="status">{message}</p></form>
}
