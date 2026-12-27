import React, {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
import {InterfacesView, HostDetails, LogsView, type Source} from './DiscoveryViews';
import {DockerResources} from './DockerResources';
import {ServicesView} from './ServicesView';
import {ResourceHistory, EventHistory, ThresholdSettings, useThresholds} from './Monitoring';

type OS = {id:string;name:string;pretty_name:string;kernel:string;architecture:string;hostname:string;boot_time:number;version_id:string|null;boot_id:string|null};
type Disk = {device:string;mount:string;filesystem:string;total:number;used:number;free:number;percent:number};
type Net = {name:string;up:boolean|null;addresses:string[];sent:number|null;received:number|null;sent_per_second:number|null;received_per_second:number|null};
type Snapshot = {timestamp:number;os:OS;cpu:{model:string|null;percent:number;cores:number|null;threads:number|null;temperature:number|null};memory:{total:number;available:number;percent:number};swap:{total:number;percent:number};disks:Disk[];network:Net[]};
type Block = {name:string;model?:string;size:number;type:string;fstype?:string;tran?:string;children?:Block[]};
type Container = {id:string;name:string;image:string;state:string;status:string;ports:string;health?:string};
const paths:Record<string,string> = {
 grid:'M3 3h8v8H3z M15 3h6v8h-6z M3 15h8v6H3z M15 15h6v6h-6z',
 chip:'M6 6h12v12H6z M9 9h6v6H9z M9 2v4 M15 2v4 M9 18v4 M15 18v4 M2 9h4 M2 15h4 M18 9h4 M18 15h4',
 os:'M3 4h18v13H3z M8 21h8 M12 17v4',
 disk:'M3 5h18v14H3z M3 14h18 M16 17h2',
 net:'M12 3v6 M5 15v-4h14v4 M2 15h6v6H2z M16 15h6v6h-6z M9 3h6v6H9z',
 box:'M12 3l9 5-9 5-9-5z M3 8v9l9 5 9-5V8 M12 13v9',
 activity:'M2 12h5l3-8 4 16 3-8h5',
 settings:'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z M12 2v3 M12 19v3 M2 12h3 M19 12h3 M5 5l2 2 M17 17l2 2 M19 5l-2 2 M7 17l-2 2',
 server:'M3 3h18v8H3z M3 13h18v8H3z M6 7h2 M6 17h2',
};
function Icon({name,size=20}:{name:string;size?:number}) {return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name]||paths.server}/></svg>}
const bytes=(n:number|null)=>n===null?'Unavailable':n>=2**40?(n/2**40).toFixed(1)+' TiB':n>=2**30?(n/2**30).toFixed(1)+' GiB':n>=2**20?(n/2**20).toFixed(1)+' MiB':(n/1024).toFixed(1)+' KiB';
const duration=(s:number)=>{const m=Math.max(0,Math.floor(s/60));return Math.floor(m/1440)+'d '+Math.floor(m%1440/60)+'h '+m%60+'m'};
const pages=[['Dashboard','grid'],['System overview','chip'],['Operating system','os'],['Services','server'],['Docker','box'],['Applications','server'],['Interfaces','os'],['Logs','activity'],['Storage','disk'],['Network','net'],['Notifications','activity'],['Settings','settings']];
function BlockRow({block,depth=0}:{block:Block;depth?:number}){return <div className="blockrow" style={{marginLeft:depth*14}}><strong>{block.name}</strong> · {block.type} · {bytes(block.size)} {block.model||''} {block.fstype||''}{block.children?.map(b=><BlockRow key={b.name} block={b} depth={depth+1}/>)}</div>}
function Meter({value}:{value:number}) {return <div className="meter"><i style={{width:Math.min(100,Math.max(0,value))+'%'}}/></div>}
function App(){
 const [logSource,setLogSource]=useState<Source|undefined>();
 const [page,setPage]=useState('Dashboard'),[data,setData]=useState<Snapshot|null>(null),[status,setStatus]=useState('Connecting'),[last,setLast]=useState<OS|null>(null);
 const [containers,setContainers]=useState<{available:boolean;reason:string|null;containers:Container[]}|null>(null);
 const [blocks,setBlocks]=useState<{available:boolean;devices:Block[]}|null>(null);
 const [apps,setApps]=useState<{available:boolean;reason:string|null;registry_error?:string|null;applications:{name:string;id:string;description:string;registered:boolean;containers:Container[];services?:{name:string;active:string}[];processes?:{pid:number;name:string}[]}[]}|null>(null);
 const [light,setLight]=useState(localStorage.getItem('theme')==='light');
 const thresholds=useThresholds();
 useEffect(()=>{document.documentElement.dataset.theme=light?'light':'dark';localStorage.setItem('theme',light?'light':'dark')},[light]);
 useEffect(()=>{
  let stopped=false, socket:WebSocket|undefined, timer:ReturnType<typeof setTimeout>;
  const connect=()=>{if(stopped)return;setStatus('Connecting');socket=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/api/v1/ws/metrics');
   socket.onmessage=e=>{try{const x=JSON.parse(e.data) as Snapshot;setData(x);setLast(x.os);setStatus('Connected')}catch{setStatus('Error')}};
   socket.onclose=()=>{if(!stopped){setStatus('Disconnected');setData(null);timer=setTimeout(connect,4000)}};
   socket.onerror=()=>socket?.close();
  };connect();return()=>{stopped=true;clearTimeout(timer);socket?.close()};
 },[]);
 useEffect(()=>{if(page==='Docker'&&status==='Connected'){setContainers(null);fetch('/api/v1/docker/containers').then(r=>{if(!r.ok)throw Error();return r.json()}).then(setContainers).catch(()=>setContainers({available:false,reason:'Inventory unavailable',containers:[]}))}},[page,status]);
 useEffect(()=>{if(page==='Applications'&&status==='Connected'){setApps(null);fetch('/api/v1/applications').then(r=>{if(!r.ok)throw Error();return r.json()}).then(setApps).catch(()=>setApps({available:false,reason:'Inventory unavailable',applications:[]}))}},[page,status]);
 useEffect(()=>{if(page==='Storage'&&status==='Connected'){setBlocks(null);fetch('/api/v1/system/block-devices').then(r=>r.json()).then(setBlocks).catch(()=>setBlocks({available:false,devices:[]}))}},[page,status]);
 const alerts=data?[...(data.cpu.percent>=thresholds.cpu?['CPU usage above threshold']:[]),...(data.memory.percent>=thresholds.memory?['Memory usage above 90%']:[]),...data.disks.filter(d=>d.percent>=thresholds.disk).map(d=>'Low free space on '+d.mount),...(data.cpu.temperature!==null&&data.cpu.temperature>=thresholds.temperature?['CPU temperature above threshold']:[])]:[];
 const go=(p:string)=>{if(p==='Logs')setLogSource(undefined);setPage(p);window.scrollTo(0,0)};
 return <div className="shell">
  <aside><div className="brand"><div className="logo"><Icon name="server" size={25}/></div><div><strong>LanternScope</strong><small>CONTROL / V1.0</small></div></div>
   <div className="navlabel">WORKSPACE</div><nav>{pages.map(([p,icon])=><button key={p} className={page===p?'active':''} onClick={()=>go(p)}><Icon name={icon}/><span>{p}</span></button>)}</nav>
   <div className="sidefoot"><span className={'dot '+(status==='Connected'?'ok':'bad')}/><div>Local workspace<small>{status}</small></div></div>
  </aside>
  <main><header><div className="breadcrumb">WORKSPACE <span>/</span> {page.toUpperCase()}</div><div className={'badge '+(status==='Connected'?'online':'offline')}><span className="dot"/>{status}</div></header>
   <div className="content"><div className="heading"><div><div className="eyebrow">LanternScope</div><h1>{page}</h1></div><div className="version">V1.0</div></div>
    {!data&&page!=='Settings'&&<section className="panel notice"><h2>Server disconnected</h2><p>Waiting for live data. {last?'Last reported OS: '+last.pretty_name+'.':''}</p></section>}
    {data&&page==='Dashboard'&&<>
     <section className="hero"><div className="heroicon"><Icon name="server" size={32}/></div><div><div className="eyebrow">CURRENT OPERATING SYSTEM</div><h2>{data.os.pretty_name}</h2><p>{data.os.hostname} <span>·</span> {data.os.architecture} <span>·</span> Kernel {data.os.kernel}</p></div><div className="heroLive"><span className="dot ok"/> Currently running</div></section>
     <div className="sectiontitle"><h2>Live resources</h2><span>Updates every 5 seconds</span></div>
     <div className="cards">
      <section className="panel metric"><div className="metriclabel"><Icon name="chip"/> CPU usage</div><b>{data.cpu.percent.toFixed(1)}%</b><Meter value={data.cpu.percent}/><p>{data.cpu.threads??'Unknown'} threads · {data.cpu.temperature===null?'Temperature unavailable':data.cpu.temperature.toFixed(1)+' °C'}</p></section>
      <section className="panel metric"><div className="metriclabel"><Icon name="activity"/> Memory</div><b>{data.memory.percent.toFixed(1)}%</b><Meter value={data.memory.percent}/><p>{bytes(data.memory.available)} available / {bytes(data.memory.total)}</p></section>
      <section className="panel metric"><div className="metriclabel"><Icon name="disk"/> Storage</div><b>{data.disks[0]?data.disks[0].percent.toFixed(1)+'%':'Unavailable'}</b><Meter value={data.disks[0]?.percent||0}/><p>{data.disks[0]?bytes(data.disks[0].free)+' free on '+data.disks[0].mount:'No mounted filesystem reported'}</p></section>
     </div>
     <ResourceHistory/>
     <div className="sectiontitle"><h2>System details</h2></div><section className="panel details"><div><span>Processor</span><strong>{data.cpu.model||'Unavailable'}</strong></div><div><span>Uptime</span><strong>{duration(data.timestamp-data.os.boot_time)}</strong></div><div><span>Swap</span><strong>{data.swap.total?data.swap.percent+'% of '+bytes(data.swap.total):'Not configured'}</strong></div><div><span>Active interfaces</span><strong>{data.network.filter(n=>n.up).length}</strong></div></section>
     <div className="sectiontitle"><h2>Notifications</h2><button className="link" onClick={()=>go('Notifications')}>View all →</button></div><section className="panel"><p>{alerts.length?alerts.join(' · '):'No current resource threshold alerts.'}</p></section>
    </>}
    {data&&page==='System overview'&&<section className="panel details">{Object.entries({Hostname:data.os.hostname,Processor:data.cpu.model||'Unavailable',Cores:data.cpu.cores??'Unavailable',Threads:data.cpu.threads??'Unavailable',Temperature:data.cpu.temperature===null?'Unavailable':data.cpu.temperature+' °C',Uptime:duration(data.timestamp-data.os.boot_time),Memory:bytes(data.memory.total),Swap:bytes(data.swap.total)}).map(([k,v])=><div key={k}><span>{k}</span><strong>{v}</strong></div>)}</section>}
    {data&&page==='Operating system'&&<><section className="panel details">{Object.entries(data.os).map(([k,v])=><div key={k}><span>{k.replaceAll('_',' ')}</span><strong>{v??'Unavailable'}</strong></div>)}</section><p>Boot switching is unavailable in this read-only build.</p><HostDetails kind="boot"/></>}
    {data&&page==='Storage'&&<div className="stack"><section className="panel"><h2>Physical devices</h2>{!blocks?<p>Loading…</p>:!blocks.available?<p>Device inventory unavailable.</p>:blocks.devices.map(b=><BlockRow key={b.name} block={b}/>)}</section>{data.disks.map(d=><section key={d.mount} className="panel"><h2>{d.mount}</h2><p>{d.device} · {d.filesystem}</p><Meter value={d.percent}/><p>{bytes(d.used)} used · {bytes(d.free)} free · {bytes(d.total)} total</p></section>)}{!data.disks.length&&<p>No mounted filesystems reported.</p>}</div>}
    {data&&page==='Network'&&<div className="stack"><HostDetails kind="tailscale"/>{data.network.map(n=><section key={n.name} className="panel"><h2>{n.name}</h2><p>{n.up?'Up':'Down or unavailable'}</p><p>{n.addresses.join(' · ')||'No IP address reported'}</p><p>Received {bytes(n.received)} · Sent {bytes(n.sent)}</p><p>↓ {n.received_per_second===null?'Unavailable':bytes(n.received_per_second)+'/s'} · ↑ {n.sent_per_second===null?'Unavailable':bytes(n.sent_per_second)+'/s'}</p></section>)}</div>}
    {data&&page==='Interfaces'&&<InterfacesView/>}
    {data&&page==='Logs'&&<LogsView initial={logSource}/>}
    {data&&page==='Services'&&<ServicesView/>}
    {data&&page==='Docker'&&<><div className="stack">{!containers?<p>Loading inventory…</p>:!containers.available?<section className="panel"><h2>Inventory unavailable</h2><p>{containers.reason}</p></section>:containers.containers.length?containers.containers.map(c=><section className="panel" key={c.id}><h2>{c.name}</h2><p>{c.image} · {c.status}</p><p>{c.ports||'No published ports'}</p></section>):<p>No containers reported.</p>}</div><DockerResources/></>}
    {data&&page==='Applications'&&<div className="stack">{apps?.registry_error&&<section className="panel"><p>{apps.registry_error}</p></section>}{!apps?<p>Loading applications…</p>:!apps.available?<section className="panel"><h2>Inventory unavailable</h2><p>{apps.reason}</p></section>:apps.applications.length?apps.applications.map(a=><section className="panel" key={a.id}><h2>{a.name}</h2><p>{a.registered?'Registered':'Discovered'}{a.description?' · '+a.description:''}</p>{a.containers.length===0&&<p>No matching containers found.</p>}{a.containers.map(c=><p key={c.id}>{c.name} · {c.status} · {c.health||'Health not reported'} <button className="link" onClick={()=>{setPage('Logs');setLogSource({kind:'container',target:c.id,label:c.name})}}>Logs</button></p>)}
     {a.services?.map(u=><p key={u.name}>{u.name} · {u.active} <button className="link" onClick={()=>{setPage('Logs');setLogSource({kind:'service',target:u.name,label:u.name})}}>Logs</button></p>)}
     {a.processes?.map(p=><p key={p.pid}>{p.name} · PID {p.pid}</p>)}</section>):<p>No applications discovered in available inventory.</p>}</div>}
    {data&&page==='Notifications'&&<><section className="panel"><h2>Current alerts</h2>{alerts.length?alerts.map(a=><p key={a}>{a}</p>):<p>No current resource threshold alerts.</p>}</section><EventHistory/></>}
    {page==='Settings'&&<><section className="panel settings"><h2>Preferences</h2><label>Light appearance <input type="checkbox" checked={light} onChange={e=>setLight(e.target.checked)}/></label></section><ThresholdSettings/></>}
   </div>
  </main>
 </div>
}
createRoot(document.getElementById('root')!).render(<App/>);
if('serviceWorker' in navigator && import.meta.env.PROD) window.addEventListener('load',()=>navigator.serviceWorker.register('/sw.js').catch(()=>{}));
