import React, {useEffect, useRef, useState} from 'react';

export function InterfacesView(){
 const [data,setData]=useState<{interfaces:{kind:string;name:string;observed:boolean|null;urls:string[]}[];config_error:string|null}|null>(null);
 const [error,setError]=useState(false);
 useEffect(()=>{let live=true;fetch('/api/v1/interfaces').then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(live)setData(v)}).catch(()=>{if(live)setError(true)});return()=>{live=false}},[]);
 return <div className="stack"><section className="panel"><h2>Existing web interfaces</h2><p>Links open the existing service in a new tab. Configure URLs in config/interfaces.json.</p></section>
 {error?<p>Interface inventory unavailable.</p>:!data?<p>Loading interfaces…</p>:<>
 {data.config_error&&<p>{data.config_error}</p>}
 {data.interfaces.map(i=><section className="panel" key={i.kind}><h2>{i.name}</h2>
 <p>{i.observed===null?'Discovery unavailable':i.observed?'Installation or runtime observed':'Not observed in available inventory'}</p>
 {i.urls.length?i.urls.map(url=><p key={url}><a href={url} target="_blank" rel="noopener noreferrer">Open {i.name} ↗</a></p>):<p>No URL configured.</p>}</section>)}</>}
 </div>
}
export function HostDetails({kind}:{kind:'boot'|'tailscale'}){
 const [data,setData]=useState<any>(null),[error,setError]=useState(false);
 useEffect(()=>{let live=true;fetch(kind==='boot'?'/api/v1/os/boot-entries':'/api/v1/system/tailscale')
 .then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(live)setData(v)}).catch(()=>{if(live)setError(true)});return()=>{live=false}},[kind]);
 return <section className="panel hostdetails"><h2>{kind==='boot'?'Boot entries':'Tailscale status'}</h2>
 {error?<p>Inventory unavailable.</p>:!data?<p>Loading…</p>:!data.available?<p>{data.reason}</p>:kind==='boot'?<>
 <p>Source {data.source}</p>{data.entries.length?data.entries.map((e:string,i:number)=><p key={i}>{e}</p>):<p>No entries found.</p>}
 </>:<><p>State {data.state||'Unavailable'}</p><p>{data.dns_name||'No DNS name reported'}</p><p>{data.addresses.join(' · ')||'No addresses reported'}</p></>}
 {kind==='boot'&&data?.switch_commands&&Object.entries(data.switch_commands).map(([k,v])=><p key={k}>{k} · {String(v||'Not found')}</p>)}
 </section>
}
type Source={kind:'container'|'service';target:string;label:string};
export function LogsView({initial}:{initial?:Source}){
 const [sources,setSources]=useState<Source[]>([]),[selected,setSelected]=useState(initial?initial.kind+'|'+initial.target:'');
 const [lines,setLines]=useState<string[]>([]),[follow,setFollow]=useState(true),[filter,setFilter]=useState(''),[error,setError]=useState('');
 const output=useRef<HTMLDivElement>(null);
 useEffect(()=>{let live=true;fetch('/api/v1/log-sources').then(r=>r.json())
 .then(v=>{if(live)setSources(v.sources||[])}).catch(()=>{});return()=>{live=false}},[]);
 useEffect(()=>{if(!selected)return;let live=true;
 const load=()=>{const [kind,...rest]=selected.split('|');fetch('/api/v1/logs?kind='+encodeURIComponent(kind)+'&target='+encodeURIComponent(rest.join('|')))
 .then(r=>{if(!r.ok)throw Error();return r.json()}).then(v=>{if(live){setLines(v.lines);setError(v.available?'':v.reason)}})
 .catch(()=>{if(live){setLines([]);setError('Logs unavailable.')}})};
 load();const timer=follow?setInterval(load,5000):undefined;return()=>{live=false;clearInterval(timer)}},[selected,follow]);
 useEffect(()=>{if(follow&&output.current)output.current.scrollTop=output.current.scrollHeight},[lines,follow]);
 const shown=lines.filter(l=>l.toLowerCase().includes(filter.toLowerCase()));
 const copy=()=>navigator.clipboard?.writeText(shown.join('\n'));
 const download=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([shown.join('\n')],{type:'text/plain'}));a.download='lanternscope-logs.txt';a.click();URL.revokeObjectURL(a.href)};
 return <section className="panel logs"><h2>Application logs</h2><p>Read-only output, up to 200 lines. Logs may contain sensitive application data.</p>
 <label>Source <select value={selected} onChange={e=>{setSelected(e.target.value);setLines([]);setError('')}}>
 <option value="">Select a source</option>{initial&&!sources.some(s=>s.kind+'|'+s.target===initial.kind+'|'+initial.target)&&<option value={initial.kind+'|'+initial.target}>{initial.label}</option>}
 {sources.map(s=><option key={s.kind+'|'+s.target} value={s.kind+'|'+s.target}>{s.kind} · {s.label}</option>)}</select></label>
 <div className="logcontrols"><input placeholder="Filter output" value={filter} onChange={e=>setFilter(e.target.value)}/>
 <label><input type="checkbox" checked={follow} onChange={e=>setFollow(e.target.checked)}/> Follow</label>
 <button onClick={copy} disabled={!shown.length}>Copy</button><button onClick={download} disabled={!shown.length}>Download</button></div>
 {error&&<p>{error}</p>}<div className="logoutput" ref={output}><pre>{shown.join('\n')||(selected?'No lines reported.':'Choose a log source.')}</pre></div></section>
}
export type {Source};
