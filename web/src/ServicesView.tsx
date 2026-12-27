import React, {useEffect, useState} from 'react';
type Service={name:string;description:string|null;active:string;substate:string;startup:string|null};
type Inventory={available:boolean;reason:string|null;services:Service[]};
export function ServicesView(){
 const [data,setData]=useState<Inventory|null>(null),[filter,setFilter]=useState(''),[error,setError]=useState(false);
 useEffect(()=>{let live=true;const load=()=>fetch('/api/v1/system/services').then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(live){setData(v);setError(false)}}).catch(()=>{if(live)setError(true)});
 load();const timer=setInterval(load,30000);return()=>{live=false;clearInterval(timer)}},[]);
 const rows=data?.services.filter(s=>(s.name+' '+s.description).toLowerCase().includes(filter.toLowerCase()))||[];
 return <section className="panel services"><h2>System services</h2>
 <input type="search" placeholder="Filter services" value={filter} onChange={e=>setFilter(e.target.value)}/>
 {error?<p>Service inventory unavailable.</p>:!data?<p>Loading services…</p>:!data.available?<p>{data.reason}</p>:<>
 <p>{rows.length} matching services</p>{rows.map(s=><div className="service" key={s.name}><div><strong>{s.name}</strong><p>{s.description}</p></div><div><span className={s.active==='active'?'ok':'offline'}>{s.active} · {s.substate}</span><p>{s.startup||'Startup state unavailable'}</p></div></div>)}</>}
 </section>
}
