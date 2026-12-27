import React, {useEffect, useState} from 'react';
type Resource = {available:boolean;rows:Record<string,string|null>[]};
type Result = {available:boolean;reason:string|null;resources:Record<string,Resource>};
const names=['stats','projects','images','networks','volumes'];
export function DockerResources(){
 const [selected,setSelected]=useState('stats'),[data,setData]=useState<Result|null>(null),[error,setError]=useState(false);
 useEffect(()=>{let live=true;const load=()=>fetch('/api/v1/docker/resources').then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(live){setData(v);setError(false)}}).catch(()=>{if(live)setError(true)});
 load();const timer=setInterval(load,60000);return()=>{live=false;clearInterval(timer)}},[]);
 const resource=data?.resources[selected];
 return <section className="panel dockerresources"><h2>Docker resources</h2>
 <div className="resource-tabs">{names.map(n=><button key={n} className={n===selected?'selected':''} onClick={()=>setSelected(n)}>{n}</button>)}</div>
 {error?<p>Docker resources unavailable.</p>:!data?<p>Loading Docker resources…</p>:!data.available?<p>{data.reason}</p>:!resource?.available?<p>Inventory unavailable for this category.</p>:resource.rows.length===0?<p>No entries reported.</p>:resource.rows.map((row,i)=><div className="resource-row" key={i}>
 {Object.entries(row).filter(([,v])=>v!==null&&v!=='').map(([k,v])=><span key={k}><small>{k}</small> {v}</span>)}</div>)}
 </section>
}
