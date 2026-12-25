icons.auto='<path d="M10 3c1 6 2 8 8 9-6 1-7 3-8 9-1-6-2-8-8-9 6-1 7-3 8-9ZM19 2v6m-3-3h6M19 16v5m-2.5-2.5h5"/>'
function roomInputs(){
 const [,temp,hum]=historyData.at(-1)
 const d=new Date()
 return {temp,hum,light:light(),ambient:cases[state.scenario][3],hour:d.getHours()+d.getMinutes()/60,goal:state.comfort}
}
function activePlan(){
 const {fan,speed,ac,mode,target}=state
 return {fan,speed,ac,mode,target}
}
const fanName=p=>p.fan?'Mức '+p.speed:'Tắt'
const acName=p=>p.ac?modes[p.mode][0]+' · '+p.target+'°C':'Tắt'
function shortPlan(p){return 'Quạt '+fanName(p).toLowerCase()+' · Máy lạnh '+acName(p).toLowerCase().replace('°c','°C')}
function manual(){
 if(!state.auto)return
 state.auto=false
 record('AI Auto đã dừng để ưu tiên điều khiển thủ công.','auto')
 toast('Đã chuyển sang điều khiển thủ công')
}
const timed=()=>!!(state.timers.fan||state.timers.ac)
function applyPlan(force=false,once=false){
 if(timed()){
  if(state.auto)manual()
  toast('Hãy hủy hẹn giờ quạt và máy lạnh trước khi dùng AI Auto.')
  refresh();return
 }
 if(!state.auto&&!once)return
 const t=Date.now()
 if(!force&&t-state.lastAuto<90000)return
 const {plan,why}=recommendation(roomInputs(),state.habits)
 if(shortPlan(plan)===shortPlan(state)){
   if(once)toast('Thiết bị đã khớp với đề xuất')
   return
 }
 state.fan=plan.fan
 if(plan.fan)state.speed=plan.speed
 state.ac=plan.ac
 if(plan.ac){state.mode=plan.mode;state.target=plan.target}
 state.lastAuto=t
 record((once?'Áp dụng một lần · ':'AI Auto · ')+shortPlan(plan)+'. '+why,'auto')
 sample();refresh()
 if($('#deviceLog'))$('#deviceLog').innerHTML=logs(page)
 if(page==='log')render()
}
function autoPage(){
 return `<section class="autoTop panel">
 <div class="autoTitle"><div class="aiLogo">${icon('auto',28)}</div><div><h2 id="aiState"></h2><p id="aiHint"></p></div>${switcher('auto','AI Auto')}</div>
 <div class="setComfort"><span>Mục tiêu</span><div class="stepper"><button aria-label="Giảm mục tiêu" data-comfort="-1">${icon('minus',16)}</button><b id="comfort"></b><button aria-label="Tăng mục tiêu" data-comfort="1">${icon('plus',16)}</button></div></div></section>
 <div class="autoGrid">
 <section class="panel outlook"><div class="line"><h3>${icon('charts')}Nhiệt độ phòng</h3><span id="airRH"></span></div>
 <div id="metricsAI"></div>
 <div id="aiCurve"></div>
 <div class="keys"><span>Tắt quạt và máy lạnh</span><span>Theo đề xuất</span></div></section>
 <section class="panel plan"><h3>${icon('auto')}Đề xuất điều khiển</h3>
 <div id="planRows"></div><p id="why"></p>
 <button id="once" data-ai="once">Áp dụng một lần</button>
 <div id="applied"></div></section>
 </div>
 <section class="panel examples"><div class="line"><h3>Thử tình huống</h3><span>Phòng mô phỏng</span></div>
 <p>Chọn một tình huống để thay đổi nhiệt độ và độ ẩm trên toàn ứng dụng.</p>
 <div class="presets">${Object.entries(cases).map(([id,[name,t,h,,ic]])=>`<button data-case="${id}">${icon(ic,22)}<span>${name}<small>${String(t).replace('.',',')}°C · ${h}%</small></span></button>`).join('')}</div>
 </section>
 <section class="panel learning"><div class="line"><div><h3>${icon('log')}Thói quen của bạn</h3><p id="habitInfo"></p></div>
 <button data-ai="save" class="ghost">Nhớ lựa chọn</button></div>
 <div id="habits"></div></section>`
}
function drawPrediction(result){
 const c=$('#aiCurve')
 const w=Math.max(240,c.clientWidth),h=184,all=result.bare.concat(result.after)
 const low=Math.floor(Math.min(...all)-.5),high=Math.ceil(Math.max(...all)+.5)
 const x=i=>32+i*(w-52)/6, y=t=>12+(high-t)*138/(high-low)
 const path=(arr,color,dashed)=>`<polyline points="${arr.map((t,i)=>x(i)+','+y(t)).join(' ')}" stroke="${color}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" fill="none" ${dashed?'stroke-dasharray="5 6"':''}/>
 ${arr.map((v,i)=>`<circle cx="${x(i)}" cy="${y(v)}" r="4" stroke="var(--card)" stroke-width="1.8" fill="${color}"><title>${i*5} phút · ${dec(v)}°C</title></circle>`).join('')}`
 c.innerHTML=`<svg viewBox="0 0 ${w} ${h}" width="100%" role="img" aria-label="Dự báo sau 30 phút khi tắt cả hai thiết bị ${dec(result.bare[6])}°C, theo đề xuất ${dec(result.after[6])}°C">
 ${[0,1,2,3,4].map(i=>{const v=low+(high-low)*i/4;return `<path stroke="var(--edge)" stroke-dasharray="4 4" d="M32 ${y(v)}H${w-14}"/><text x="0" y="${y(v)+4}">${String(round(v)).replace('.',',')}°</text>`}).join('')}
 ${result.bare.map((v,i)=>`<text x="${x(i)}" y="176" text-anchor="middle">${i?'+'+i*5:'0′'}</text>`).join('')}
 ${path(result.bare,'#f29c4b',true)}${path(result.after,'var(--purple)',false)}
 </svg>`
}
function refreshAuto(){
 for(const el of document.querySelectorAll('[data-auto-status]'))el.classList.toggle('enabled',state.auto)
 if(!$('#aiState'))return
 const room=roomInputs(),res=recommendation(room,state.habits)
 $('#aiState').textContent=state.auto?'Đang tự điều chỉnh':'Điều khiển thủ công'
 $('#aiHint').textContent=state.auto?'Chỉnh tay quạt hoặc máy lạnh để dừng.':'Bật AI Auto để điều khiển quạt và máy lạnh.'
 $('#comfort').textContent=room.goal+'°C'
 for(const b of document.querySelectorAll('[data-comfort]'))b.disabled=b.dataset.comfort<0?room.goal<=22:room.goal>=30
 $('#airRH').textContent='Độ ẩm '+room.hum+'%'
 $('#metricsAI').innerHTML=[['Hiện tại',room.temp],['Tắt · 30 phút',res.bare[6]],['Đề xuất · 30 phút',res.after[6]]].map(([k,v])=>`<div>${k}<strong>${dec(v)}°</strong></div>`).join('')
 drawPrediction(res)
 $('#planRows').innerHTML=[['fan','Quạt điện',fanName],['ac','Máy lạnh',acName]].map(([id,n,fn])=>`<div class="line"><a href="#${id}">${icon(id,19)}${n}</a><b>${fn(res.plan)}</b></div>`).join('')
 $('#why').textContent=res.why
 $('#once').hidden=state.auto
 $('#applied').textContent='Hiện tại · '+shortPlan(state)+(state.auto&&shortPlan(res.plan)!==shortPlan(state)?' · Chờ chu kỳ điều chỉnh tiếp theo':'')
 for(const b of document.querySelectorAll('[data-case]'))b.setAttribute('aria-pressed',b.dataset.case===state.scenario)
 $('#habitInfo').textContent=state.auto?'Chuyển về thủ công để lưu cách chỉnh thiết bị bạn thích.':'Chỉnh quạt và máy lạnh, rồi lưu để AI ưu tiên khi gặp điều kiện tương tự.'
 $('[data-ai="save"]').disabled=state.auto
 const box=$('#habits')
 const data=JSON.stringify(state.habits)
 if(box.dataset.key!==data){
   box.dataset.key=data
   box.innerHTML=state.habits.map((h,i)=>`<div class="line"><span>${dec(h.room.temp)}°C · ${h.room.hum}% · ${hm(h.t)} — ${shortPlan(h.plan)}</span><button data-forget="${i}">Quên</button></div>`).join('')
 }
}
function toggleAuto(){
 if(!state.auto&&timed()){toast('Hãy hủy hẹn giờ quạt và máy lạnh trước.');return}
 state.auto=!state.auto
 record(state.auto?'Bật AI Auto':'Tắt AI Auto, giữ nguyên trạng thái thiết bị','auto')
 if(state.auto)applyPlan(true)
 refresh()
}
document.addEventListener('click',e=>{
 const btn=e.target.closest('button')
 if(!btn)return
 const {ai,comfort,forget}=btn.dataset,scenario=btn.dataset.case
 if(ai==='once')applyPlan(true,true)
 if(ai==='save'&&!state.auto){
   state.habits.unshift({room:roomInputs(),plan:activePlan(),t:Date.now()})
   state.habits=state.habits.slice(0,30)
   record('Ghi nhớ · '+shortPlan(state),'auto');refresh();toast('Đã lưu lựa chọn')
 }
 if(forget!==undefined){
   state.habits.splice(+forget,1);record('Đã quên một lựa chọn','auto');refresh()
 }
 if(comfort){
   state.comfort+=Number(comfort)
   record('Đặt mục tiêu '+state.comfort+'°C','auto')
   if(state.auto)applyPlan(true)
   refresh()
 }
 if(scenario){
   state.scenario=scenario
   const [name,temp,hum]=cases[scenario]
   roomTemp=temp;roomHum=hum
   historyData.push([Date.now(),temp,hum,currentRPM(),light(),target()])
   record('Thử tình huống '+name.toLowerCase()+' · '+dec(temp)+'°C · '+hum+'%','auto')
   sample()
   if(state.auto)applyPlan(true)
   refresh()
 }
})
window.addEventListener('resize',refreshAuto)
setInterval(()=>{if(state.auto&&!document.hidden)applyPlan()},15000)
