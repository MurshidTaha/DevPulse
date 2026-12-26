const el=id=>document.getElementById(id);
function node(tag,text,className){const element=document.createElement(tag);if(text!==undefined)element.textContent=text;if(className)element.className=className;return element;}
function date(value){return value?new Date(value).toLocaleString():'Never';}
function metric(label,value,detail){const card=node('article',undefined,'metric');card.append(node('span',label),node('strong',value),node('small',detail));return card;}
function duration(start,end){const minutes=Math.max(0,Math.round((new Date(end||Date.now())-new Date(start))/60000));return minutes<60?minutes+' min':Math.floor(minutes/60)+'h '+minutes%60+'m';}
function serviceCard(service){
    const card=node('article',undefined,'service'), head=node('div',undefined,'service-head'), identity=node('div');
    const link=node('a',service.url);link.href=service.url;link.rel='noopener noreferrer';
    identity.append(node('h3',service.name),link);
    head.append(identity,node('span',{up:'Operational',down:'Outage',degraded:'Degraded'}[service.status]||'Pending','status '+service.status));
    const details=node('div',undefined,'service-data');
    for(const [label,value] of [['Uptime',service.uptime_pct==null?'—':service.uptime_pct+'%'],['Latest latency',service.latest.latency_ms+' ms'],['P95 latency',service.p95_ms==null?'—':service.p95_ms+' ms'],['HTTP',service.latest.status_code??'—']]){
        const group=node('div');group.append(node('strong',value),node('span',label));details.append(group);
    }
    const bars=node('div',undefined,'bars'), history=service.history.slice(-48);
    for(let i=0;i<48-history.length;i++){const bar=node('span',undefined,'bar');bar.title='No check recorded';bars.append(bar);}
    for(const entry of history){const bar=node('span',undefined,'bar '+(entry.ok?'up':'down'));bar.title=date(entry.checked_at)+' · '+(entry.ok?'Available':'Failed')+' · '+entry.latency_ms+' ms';bars.append(bar);}
    const ticks=node('div',undefined,'ticks');ticks.append(node('span','Recent 48 checks'),node('span','Latest'));
    card.append(head,details,bars,ticks);return card;
}
function render(data){
    const services=data.monitors;
    if(!services.length)throw new Error('No monitors configured');
    const down=services.filter(s=>s.status==='down').length,degraded=services.filter(s=>s.status==='degraded').length;
    const total=services.reduce((n,s)=>n+s.history.length,0), successful=services.reduce((n,s)=>n+s.history.filter(x=>x.ok).length,0);
    const incidents=services.flatMap(service=>service.incidents.map(i=>({...i,name:service.name}))).sort((a,b)=>b.opened_at.localeCompare(a.opened_at));
    const active=incidents.filter(i=>!i.resolved_at).length;
    el('updated').textContent='Updated '+date(data.generated_at);
    el('window').textContent='Last '+data.retention_days+' days';
    el('banner').className='banner '+(down?'down':degraded?'degraded':'');
    el('overall').textContent=down?'Service outage detected':degraded?'Service performance degraded':'All systems operational';
    el('overall-detail').textContent=(services.length-down-degraded)+' of '+services.length+' services are currently responding as expected.';
    el('metrics').replaceChildren(metric('Aggregate uptime',total?(100*successful/total).toFixed(2)+'%':'—',total+' recorded checks'),metric('Active incidents',String(active),'Confirmed failures'),metric('Monitored endpoints',String(services.length),'Public HTTPS services'));
    el('services').replaceChildren(...services.map(serviceCard));
    el('incidents').replaceChildren();
    if(!incidents.length){el('incidents').append(node('p','No confirmed incidents in the recorded monitoring window.','empty'));return;}
    for(const incident of incidents){const row=node('article',undefined,'incident'),detail=node('div');detail.append(node('strong',incident.name),node('p',(incident.reason||'Check failed')+' · Opened '+date(incident.opened_at)),node('p',(incident.resolved_at?'Resolved '+date(incident.resolved_at):'Ongoing')+' · '+duration(incident.opened_at,incident.resolved_at)));row.append(detail,node('span',incident.resolved_at?'Resolved':'Investigating','status '+(incident.resolved_at?'':'down')));el('incidents').append(row);}
}
fetch(document.currentScript.dataset.statusUrl || 'status.json',{cache:'no-store'}).then(response=>{if(!response.ok)throw new Error('Monitoring data unavailable');return response.json();}).then(render).catch(error=>{el('banner').className='banner degraded';el('overall').textContent='Status unavailable';el('overall-detail').textContent=error.message;el('incidents').replaceChildren(node('p','No monitoring data available.','empty'));});
