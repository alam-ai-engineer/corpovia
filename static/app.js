const $ = (id) => document.getElementById(id);
const roomPos = {sales:[16,17],inventory:[50,17],production:[83,17],boardroom:[50,50],marketing:[16,82],support:[50,82],cms:[83,82]};
const homeOffset = {manager:[0,0],sales:[-4,4],inventory:[-4,4],production:[-4,4],marketing:[-4,4],support:[-4,4],cms:[-4,4]};
let agents = [], stack = [], mission = null, source = null;

function money(n){return 'PKR ' + Number(n).toLocaleString('en-PK');}
function moveAgent(id, room){
  const el = document.querySelector(`[data-agent="${id}"]`);
  if(!el || !roomPos[room]) return;
  const [x,y] = roomPos[room];
  el.style.left = x + '%'; el.style.top = y + '%';
  document.querySelectorAll('.room').forEach(r=>r.classList.toggle('active', r.dataset.room===room));
  document.querySelectorAll('.agent').forEach(a=>a.classList.toggle('working', a.dataset.agent===id));
}
function showBubble(agentId, text){
  const bubble = $('bubble'), el = document.querySelector(`[data-agent="${agentId}"]`);
  if(!el) return;
  bubble.textContent = text; bubble.classList.remove('hidden');
  const x = parseFloat(el.style.left), y = parseFloat(el.style.top);
  bubble.style.left = Math.min(Math.max(x-8,2),58) + '%';
  bubble.style.top = Math.max(y-24,3) + '%';
}
function addLog(event){
  const li = document.createElement('li');
  li.innerHTML = `<b>${event.type}</b> · ${event.agent}: `;
  li.append(document.createTextNode(event.message));
  $('log').prepend(li);
}
function renderSurface(surface){
  const rows = (surface.updateComponents || []).map(r=>`<div class="stat"><span>${r.label}</span><strong>${r.value}</strong></div>`).join('');
  $('surface').innerHTML = `<h3>${surface.createSurface.title}</h3>${rows}`;
}
function drawChart(days){
  const budget = Number($('budget').value);
  fetch(`/api/forecast?days=${days}&budget=${budget}`).then(r=>r.json()).then(({forecast})=>{
    const c=$('chart'), ctx=c.getContext('2d'); ctx.clearRect(0,0,c.width,c.height);
    const max=Math.max(...forecast.map(d=>d.leads),1);
    ctx.strokeStyle='#f43f5e'; ctx.lineWidth=4; ctx.beginPath();
    forecast.forEach((d,i)=>{const x=20+i*(c.width-40)/Math.max(forecast.length-1,1);const y=c.height-24-(d.leads/max)*(c.height-50); i?ctx.lineTo(x,y):ctx.moveTo(x,y);});
    ctx.stroke();
    const last=forecast[forecast.length-1];
    $('futureText').textContent=`Day ${last.day}: ${last.leads} expected leads, ${last.orders} orders, ${money(last.revenue_pkr)} expected revenue.`;
  });
}
async function runMission(chaos=''){
  if(source) source.close();
  $('log').innerHTML=''; $('approve').disabled=true; $('approveResult').textContent='';
  $('crisisBanner').classList.toggle('hidden', !chaos);
  $('crisisBanner').textContent = chaos ? 'CRISIS MODE' : '';
  $('missionStatus').textContent = chaos ? 'Crisis injected. Watch the agents recover.' : 'Mission running. Agents are collaborating live.';
  const res = await fetch('/api/mission',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({command:$('command').value,budget_pkr:Number($('budget').value),chaos})});
  mission = await res.json();
  $('mAudience').textContent=mission.metrics.audience;
  $('mLeads').textContent=mission.metrics.expected_leads;
  $('mOrders').textContent=mission.metrics.expected_orders;
  $('mRevenue').textContent=money(mission.metrics.expected_revenue_pkr);
  source = new EventSource(`/api/mission/stream?id=${mission.id}`);
  source.onmessage = (msg)=>{
    const event=JSON.parse(msg.data);
    if(event.type==='STREAM_END'){source.close();$('approve').disabled=false;$('missionStatus').textContent='Plan ready. Human approval is required before anything is sent.';return;}
    moveAgent(event.agent,event.room); showBubble(event.agent,event.message); addLog(event);
    if(event.surface && event.surface.createSurface){
      renderSurface(event.surface);
      $('draft').classList.remove('hidden');
      $('draft').textContent=`Subject: ${mission.draft.subject}\n\nEmail:\n${mission.draft.email}\n\nWhatsApp:\n${mission.draft.whatsapp}\n\nAudience: ${mission.draft.audience} opted-in customers`;
    }
  };
}
async function init(){
  const state=await (await fetch('/api/state')).json();
  agents=state.agents; stack=state.stack;
  $('agents').innerHTML=agents.map(a=>`<button class="agent" data-agent="${a.id}" data-name="${a.name}" title="${a.name}" style="background:${a.color};color:${a.color}"><span style="color:#071527">${a.icon}</span></button>`).join('');
  agents.forEach(a=>{const [x,y]=roomPos[a.room];const el=document.querySelector(`[data-agent="${a.id}"]`);el.style.left=x+'%';el.style.top=y+'%';
    el.onclick=()=>{showBubble(a.id, a.name+': '+a.role);};
  });
  drawChart(30);
}
document.querySelectorAll('[data-preset]').forEach(b=>b.onclick=()=>{$('command').value=b.dataset.preset;});
$('budget').oninput=()=>{$('budgetLabel').textContent=money($('budget').value);drawChart(Number($('future').value));};
$('future').oninput=()=>{$('futureLabel').textContent='Day '+$('future').value;drawChart(Number($('future').value));};
$('launch').onclick=()=>runMission('');
$('breakCompany').onclick=()=>runMission($('chaos').value);
$('approve').onclick=async()=>{
  const res=await fetch('/api/approve',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mission_id:mission.id})});
  const data=await res.json(); $('approveResult').textContent=data.message+` Queued for ${data.queued} opted-in customers.`;
  $('approve').disabled=true; $('missionStatus').textContent='Approved. The announcement is queued for the selected customers.';
};
$('reset').onclick=()=>location.reload();
init();

// ---- Live company: the business keeps working on its own ----
let liveOn = true, liveTimer = null, missionRunning = false;
const _origRunMission = runMission;
runMission = async function(chaos=''){ missionRunning = true; try { await _origRunMission(chaos); } finally { setTimeout(()=>missionRunning=false, 12000); } };

function renderLive(state){
  $('liveClock').textContent = state.clock;
  $('kLeads').textContent = state.kpis.leads_today;
  $('kOrders').textContent = state.kpis.orders_today;
  $('kRevenue').textContent = money(state.kpis.revenue_today);
  $('kTickets').textContent = state.kpis.open_tickets;
  $('kVisitors').textContent = state.kpis.website_visitors;
  if(!missionRunning){
    state.agents.forEach(a=>{
      moveAgent(a.id, a.room);
      const room = document.querySelector(`[data-room="${a.room}"]`);
      if(room){
        room.style.setProperty('--progress', a.progress + '%');
        let task = room.querySelector('.room-task');
        if(!task){ task = document.createElement('p'); task.className='room-task'; room.appendChild(task); }
        task.textContent = a.task + ' · ' + a.progress + '%';
      }
    });
    const latest = state.feed[0];
    if(latest) showBubble(latest.agent, latest.message);
  }
  const names={manager:'Manager',sales:'Sales',inventory:'Inventory',production:'Production',marketing:'Marketing',support:'Support',cms:'CMS'};
  $('deptPerformance').innerHTML = state.agents.map(a=>`<div class="dept"><div><strong>${names[a.id]}</strong><small>${a.task}</small></div><div class="dept-bar"><span style="width:${a.progress}%"></span></div><b>${a.tasks_completed} done</b><small>${a.response_min} min response</small></div>`).join('');
  $('liveFeed').innerHTML = state.feed.map(e=>`<li><time>${e.time}</time> <b>${e.agent} agent</b><br>${e.message}</li>`).join('');
  $('liveOrders').innerHTML = state.orders.length ? state.orders.map(o=>`<div class="record"><span class="pill">${o.status}</span><strong>${o.customer}</strong><small>${o.qty} x ${o.product} · ${o.city} · ${money(o.value)} · ${o.time}</small></div>`).join('') : '<p class="muted">Orders will appear here as customers buy.</p>';
  $('liveTickets').innerHTML = state.tickets.length ? state.tickets.map(t=>`<div class="record"><span class="pill">${t.status}</span><strong>${t.customer}</strong><small>${t.issue} · ${t.time}</small></div>`).join('') : '<p class="muted">No support tickets yet. The queue is calm.</p>';
}
async function liveTick(){
  if(!liveOn) return;
  try { renderLive(await (await fetch('/api/live/tick',{method:'POST'})).json()); } catch(e) {}
}
async function startLive(){
  try { renderLive(await (await fetch('/api/live')).json()); } catch(e) {}
  liveTimer = setInterval(liveTick, 2800);
}
$('liveToggle').onclick = ()=>{
  liveOn = !liveOn;
  $('liveToggle').textContent = liveOn ? 'Pause Live' : 'Resume Live';
  if(liveOn) liveTick();
};
startLive();
