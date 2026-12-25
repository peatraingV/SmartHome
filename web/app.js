'use strict'
const $=q=>document.querySelector(q)
const names={overview:'Tổng quan',auto:'AI Auto',charts:'Biểu đồ',weather:'Dự báo thời tiết',log:'Nhật ký',fan:'Quạt điện',lamp:'Đèn chiếu sáng',ac:'Máy lạnh',settings:'Cài đặt'}
const devices=['fan','lamp','ac'], channels={fan:'rpm',lamp:'light',ac:'temp'}
const cities={hcm:'TP. Hồ Chí Minh',hn:'Hà Nội',dn:'Đà Nẵng',ct:'Cần Thơ',dl:'Đà Lạt',hp:'Hải Phòng'}
const levels=[0,400,600,800,1000,1200]
const modes={cool:['Làm lạnh','ac'], dry:['Hút ẩm','hum'], sleep:['Ngủ','moon']}
const defaultState=()=>({fan:true,lamp:true,ac:true,speed:3,lampMode:"read",brightness:75,target:24,
 auto:false,comfort:26,scenario:'normal',habits:[],lastAuto:0,dark:false,mode:'cool',anim:true,city:'hcm',online:true,timers:{},log:[],read:0})
const load=(key,fallback)=>{try{return JSON.parse(localStorage.getItem('smarthome.'+key))??fallback}catch{return fallback}}
function save(key,value){try{localStorage.setItem('smarthome.'+key,JSON.stringify(value))}catch{toast('Không thể lưu trên trình duyệt này')}}
let state={...defaultState(),...load('state',{})}, page, toastTimeout
const round=n=>Math.round(n*10)/10
const currentRPM=()=>state.fan?levels[state.speed]:0
// Nội suy từ tốc độ đang quay, kể cả khi đổi mức liên tục.
let motor={start:0,from:currentRPM(),to:currentRPM(),duration:1},angle=0,lastFrame=0
function rpmAt(t){
 const x=Math.max(0,Math.min(1,(t-motor.start)/motor.duration))
 return motor.from+(motor.to-motor.from)*x*x*(3-2*x)
}
function motorSpeed(t){
 const goal=currentRPM()
 if(goal!==motor.to){
   const from=rpmAt(t)
   motor={start:t,from,to:goal,duration:Math.max(1250,Math.abs(goal-from)*3.8)}
 }
 return Math.round(rpmAt(t))
}
function spinFan(frame){
 const rotor=$('.rotor')
 if(rotor){
  const v=Math.round(rpmAt(Date.now()))
  if(state.anim && v){
   angle=(angle+Math.min(55,frame-lastFrame)*v*.00048)%360
   rotor.setAttribute('transform','rotate('+angle+')')
  }
  const n=$('#fanRPM')
  if(n && n.textContent!==String(v))n.textContent=v
 }
 lastFrame=frame
 requestAnimationFrame(spinFan)
}
const light=()=>state.lamp?state.brightness:0
const target=()=>state.ac?state.target:0
function toast(msg){
 $('#toast').innerText=msg;$('#toast').classList.add('show')
 clearTimeout(toastTimeout);toastTimeout=setTimeout(()=>$('#toast').classList.remove('show'),2300)
}
function record(text,device='overview'){
 state.log.unshift({text,device,t:Date.now()})
 state.log.length=Math.min(150,state.log.length)
 save('state',state)
}
// Mỗi hàng gồm thời gian, °C, %RH, RPM, độ sáng và nhiệt độ đặt (0 = tắt).
function exampleSeries(end){
 const result=[]
 for(let i=1440;i>=0;i--){
  const t=end-i*60000, a=1-Math.exp(-i/3)
  const temp=26.4+a*(1.1*Math.sin(i*.225)+.55*Math.sin(i*.57)+.75*Math.cos(i*.099)+.15*Math.sin(i*1.4))
  const rpm=currentRPM()+a*(150*Math.sin(i*.245)+110*Math.cos(i*.49)+38*Math.sin(i*1.3))
  result.push([t,round(temp),Math.round(62-(temp-26.4)*2+2*Math.sin(i/8)),Math.round(Math.max(0,rpm)),light(),target()])
 }
 return result
}
const now=Date.now()
let historyData=load('series',[])
if(!historyData.length || now-historyData.at(-1)[0]>86400000 || historyData.at(-1)[0]>now){
 historyData=exampleSeries(now)
 record('Khởi tạo 24 giờ dữ liệu mô phỏng','charts')
}
let roomTemp=historyData.at(-1)[1],roomHum=historyData.at(-1)[2]
function sample(){
 const t=Date.now(), prev=historyData.at(-1), dt=Math.max(0,(t-prev[0])/1000)
 const [,goal,tau]=thermal(roomInputs(),activePlan())
 // Không làm tròn trạng thái vật lý sau mỗi bước nhỏ.
 const change=1-Math.exp(-dt/(tau*60))
 roomTemp+=(goal-roomTemp)*change+(Math.random()-.5)*.025*Math.min(1,dt/3)
 const hGoal=state.ac?{cool:56,dry:45,sleep:60}[state.mode]:cases[state.scenario][2]
 roomHum+=(hGoal-roomHum)*(1-Math.exp(-dt/(state.ac&&state.mode==='dry'?360:1000)))
 const temp=round(roomTemp),hum=Math.round(roomHum)
 const rpm=motorSpeed(t)
 const row=[t,temp,hum,rpm,light(),target()]
 if(dt<.25)historyData.pop()
 historyData.push(row)
 // Giữ các mẫu gần nhất và một điểm mỗi phút cho dữ liệu cũ.
 let last=-Infinity
 historyData=historyData.filter(r=>{
  if(r[0]<t-86400000)return false
  if(r[0]<t-3600000 && r[0]-last<59000)return false
  last=r[0];return true
 })
 save('series',historyData)
}
function navItem(k){
 return `<a href="#${k}" data-page="${k}">${icon(k)}${names[k]}${k==='auto'?'<i data-auto-status></i>':''}${devices.includes(k)?`<i data-dot="${k}"></i>`:''}</a>`
}
function navbar(){
 $('#side').innerHTML=`<a href="#overview" class="logo"><img src="home.svg" alt="">Smart<span>Home</span></a>
 <nav><h4>Danh mục</h4>${['overview','auto','charts','weather','log'].map(navItem).join('')}
 <h4>Thiết bị</h4>${devices.map(navItem).join('')}</nav>
 <div class="foot">${navItem('settings')}<div class="sim">${icon('chip',21)}<div>Chế độ mô phỏng<small>Dữ liệu thiết bị ảo</small></div></div></div>`
 $('#menu').innerHTML=icon('menu',22);$('#bell').innerHTML=icon('bell',21)
 $('#paints').innerHTML=paints()
}
function clock(){
 const d=new Date()
 $('#clock').innerHTML=icon('calendar',17)+`<span>${['Chủ nhật','Thứ hai','Thứ ba','Thứ tư','Thứ năm','Thứ sáu','Thứ bảy'][d.getDay()]}, ${d.toLocaleDateString('vi-VN',{day:'2-digit',month:'2-digit',year:'numeric'})}</span><b>${d.toLocaleTimeString('vi-VN',{hour12:false})}</b>`
 for(const el of document.querySelectorAll('[data-countdown]')){
   const t=state.timers[el.dataset.countdown]
   el.textContent=t?'Tắt sau '+Math.max(0,Math.ceil((t-Date.now())/1000))+' giây':'Chưa hẹn giờ'
 }
}
function hero(){
 return `<section id="room">${landscape()}<div class="roominfo"><h2>Phòng khách</h2><div class="stats">
 ${[['temp','Nhiệt độ'],['hum','Độ ẩm'],['bolt','Đang bật']].map(([k,label])=>`<div><span>${icon(k,18)}${label}</span><strong id="s-${k}"></strong></div>`).join('')}
 </div></div></section>`
}
const switcher=(id,label)=>`<button role="switch" aria-label="${label}" class="switch" data-toggle="${id}"></button>`
const controls={
 fan:`<div class="levels"><span>Mức</span>${[1,2,3,4,5].map(n=>`<button aria-label="Mức ${n}" title="${levels[n]} RPM" data-speed="${n}">${n}</button>`).join('')}</div>`,
 lamp:`<div class="brightness">${icon('sun',16)}<input aria-label="Độ sáng" id="brightness" type="range" min="1" max="100">${icon('sun',24)}</div>`,
 ac:`<div class="stepper"><button aria-label="Giảm nhiệt độ" data-step="-1">${icon('minus',18)}</button><b id="degree"></b><button aria-label="Tăng nhiệt độ" data-step="1">${icon('plus',18)}</button></div>`
}
function card(k){
 return `<article class="device panel ${k}" data-device="${k}">
 <div class="line"><a class="title" href="#${k}">${names[k]}${icon('right',16)}</a>${switcher(k,names[k])}</div>
 <div class="status"></div>
 <div class="devicebody"><div class="info"><span>${{fan:'Tốc độ',lamp:'Độ sáng',ac:'Chế độ'}[k]}</span>${k==='ac'?`<label class="mode"><span id="modeIcon"></span><select id="mode" aria-label="Chế độ máy lạnh">${Object.entries(modes).map(([id,m])=>`<option value="${id}">${m[0]}</option>`).join('')}</select>${icon('down',14)}</label>`:'<strong></strong>'}${k==='lamp'?(page==='lamp'?'<span id="lampTone"></span>':lampPicker()):''}</div>${deviceArt(k)}</div>
 <div class="controls">${controls[k]}</div>${k==='lamp'&&page==='lamp'?lampButtons():''}</article>`
}
function overview(){
 return hero()+`<div class="heading"><h2>Điều khiển thiết bị</h2><div class="flex quickAuto"><a href="#auto" data-auto-status>${icon('auto',17)} AI Auto</a>${switcher('auto','AI Auto')}<button class="ghost" data-action="all"></button></div></div>
 <div class="grid cards">${devices.map(card).join('')}</div>
 <div class="heading"><h2>Giám sát trực tiếp</h2><a class="link" href="#charts">Xem tất cả ${icon('right',16)}</a></div>
 <div class="grid charts">${chart('temp')+chart('rpm')}</div>`
}
function logs(filter){
 const rows=state.log.filter(r=>!filter||filter===r.device)
 return `<section class="panel logs"><h3>Nhật ký hoạt động</h3>
 ${rows.map(r=>`<div class="event"><span class="badge">${icon(r.device,19)}</span><div>${r.text}</div><time>${new Date(r.t).toLocaleString('vi-VN')}</time></div>`).join('')||'<p>Chưa có thao tác nào.</p>'}</section>`
}
function detail(k){
 return `<div class="grid detail"><div>${card(k)}
 <section class="panel timer"><h3>${icon('time')}Hẹn giờ tắt</h3><p data-countdown="${k}"></p>
 <div class="timerbuttons">${[1,15,30,60,0].map(n=>`<button data-timer="${n}">${n?n+' phút':'Hủy'}</button>`).join('')}</div></section></div>
 ${chart(channels[k])}</div><div id="deviceLog">${logs(k)}</div>`
}
function chartsPage(){
 return `<div class="heading first"><p>Dữ liệu mô phỏng trong 24 giờ gần nhất</p><button class="ghost" data-action="csv">${icon('download',17)}Xuất CSV</button></div>
 <div class="grid charts">${Object.keys(metrics).map(chart).join('')}</div>`
}
function settings(){
 return `<section class="panel settings"><h3>Tùy chọn hiển thị</h3>
 <div class="line"><div>Giao diện tối<p>Đổi giao diện bằng nút mặt trăng hoặc mặt trời trên thanh trên cùng.</p></div>${switcher('dark','Giao diện tối')}</div><div class="line"><div>Hiệu ứng chuyển động<p>Quạt, ánh sáng, luồng gió và mây.</p></div>${switcher('anim','Hiệu ứng chuyển động')}</div>
 <div class="line"><div>Dữ liệu thời tiết trực tuyến<p>Khi mở Dự báo thời tiết, gửi tọa độ trung tâm thành phố đã chọn đến Open-Meteo.</p></div>${switcher('online','Dữ liệu trực tuyến')}</div>
 <h3>Thông tin ứng dụng</h3><p>SmartHome mô phỏng một phòng khách. Trạng thái thiết bị, lịch sử và cài đặt được lưu trong trình duyệt trên máy này.</p><p>Số liệu cập nhật mỗi 3 giây khi trang đang mở. Hẹn giờ được kiểm tra khi ứng dụng đang chạy và khi mở lại trang. Các thiết bị chưa kết nối với phần cứng.</p></section>`
}
function refresh(){
 const [,temp,hum,rpm]=historyData.at(-1)
 const count=devices.filter(k=>state[k]).length
 document.documentElement.classList.toggle('night',state.dark)
 const theme=$('#theme')
 theme.title=state.dark?'Chuyển sang giao diện sáng':'Chuyển sang giao diện tối'
 theme.innerHTML=icon(state.dark?'sun':'moon')
 document.body.classList.toggle('still',!state.anim)
 document.body.classList.toggle('darkhouse',!state.lamp)
 $('#bell').classList.toggle('new',state.log[0]?.t>state.read)
 if($('#room')){
   $('#s-temp').innerHTML=dec(temp)+'<em>°C</em>'
   $('#s-hum').innerHTML=hum+'<em>%</em>'
   $('#s-bolt').innerHTML=count+'/3 <small>thiết bị</small>'
   $('[data-action="all"]').innerHTML=icon('power',16)+(count?'Tắt tất cả':'Bật tất cả')
 }
 for(const btn of document.querySelectorAll('[data-toggle]'))btn.setAttribute('aria-checked',state[btn.dataset.toggle])
 for(const k of devices){
   $('[data-dot="'+k+'"]').classList.toggle('on',state[k])
   const el=$('[data-device="'+k+'"]')
   if(!el)continue
   const on=state[k]
   el.classList.toggle('off',!on)
   el.querySelector('.status').innerText=on?'Đang bật':'Đã tắt'
   if(k==='fan')el.querySelector('.info strong').innerHTML='<b id="fanRPM">'+rpm+'</b> <small>RPM</small>'
   for(const input of el.querySelectorAll('.controls button, input'))input.disabled=!on
   if(k==='fan'){
     el.querySelector('.info span').textContent=Date.now()<motor.start+motor.duration?(motor.to>motor.from?'Tăng tốc':'Giảm tốc'):'Tốc độ'
     el.querySelectorAll('[data-speed]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.speed==state.speed))
   }
   if(k==='lamp'){
     const slider=$('#brightness')
     if(document.activeElement!==slider||!slider.matches(':active'))slider.value=state.brightness
     showBrightness(+slider.value)
   }
   if(k==='ac'){
     $('#mode').value=state.mode
     $('#mode').disabled=!on
     el.dataset.mode=state.mode
     $('#modeIcon').innerHTML=icon(modes[state.mode][1],16)
     $('#degree').textContent=state.target+'°C'
     $('#acScreen').textContent=on?state.target+'°':''
     $('[data-step="-1"]').disabled=!on||state.target<=16
     $('[data-step="1"]').disabled=!on||state.target>=30
   }
 }
 if($('.timerbuttons'))document.querySelectorAll('[data-timer]').forEach(b=>b.disabled=+b.dataset.timer?!state[page]:!state.timers[page])
 clock();drawCharts();refreshAuto()
}
function showBrightness(v){
 renderLampMode(v)
 const el=$('.device.lamp')
 el.style.setProperty('--level',v+'%')
 el.style.setProperty('--intensity',v/100)
 el.querySelector('.info strong').innerHTML=(state.lamp?v:0)+'<small>%</small>'
}
function render(){
 page=location.hash.slice(1)
 if(!Object.hasOwn(names,page))page='overview'
 document.body.classList.remove('open')
 document.querySelectorAll('[data-page]').forEach(a=>a.classList.toggle('active',a.dataset.page===page))
 document.title=names[page]+' · SmartHome'
 $('h1').textContent=names[page]
 if(page==='log'&&state.log[0]?.t>state.read){state.read=Date.now();save('state',state)}
 $('#view').innerHTML=devices.includes(page)?detail(page):({overview,auto:autoPage,charts:chartsPage,log:logs,settings,weather:weatherPage})[page]()
 if(page==='weather')fetchWeather()
 refresh()
 window.scrollTo(0,0)
}
function changed(text,device){
 record(text,device)
 sample();refresh()
 if($('#deviceLog'))$('#deviceLog').innerHTML=logs(page)
}
function exportCSV(){
 const csv=['Thời gian (ISO),Nhiệt độ (°C),Độ ẩm (%),Quạt (RPM),Độ sáng (%),Máy lạnh (°C - 0 là tắt)']
 for(const [t,...v] of historyData)csv.push([new Date(t).toISOString(),...v].join(','))
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob(['\ufeff'+csv.join('\r\n')],{type:'text/csv;charset=utf-8'}))
 a.download='SmartHome_mo_phong.csv';a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
document.addEventListener('click',e=>{
 const el=e.target.closest('button,a')
 if(!el)return
 const {action,toggle,speed,step,timer}=el.dataset
 if(el.tagName==='A'||action==='close')document.body.classList.remove('open')
 if(el.dataset.light){setLampMode(el.dataset.light);return}
 if(action==='menu')document.body.classList.add('open')
 if(action==='csv')exportCSV()
 if(action==='refresh')fetchWeather(true)
 if(toggle==='auto'){toggleAuto();return}
 if(action==='all'||toggle==='fan'||toggle==='ac'||step||speed||(timer!==undefined&&page!=='lamp'))manual()
 if(action==='all'){
   const on=!devices.some(k=>state[k])
   state.timers={}
   devices.forEach(k=>{if(state[k]!==on)record((on?'Bật ':'Tắt ')+names[k].toLowerCase(),k);state[k]=on})
   save('state',state);sample();refresh();toast(on?'Đã bật tất cả thiết bị':'Đã tắt tất cả thiết bị')
 }
 if(toggle){
   state[toggle]=!state[toggle]
   if(devices.includes(toggle)){
     delete state.timers[toggle]
     changed((state[toggle]?'Bật ':'Tắt ')+names[toggle].toLowerCase(),toggle)
   }else{
     save('state',state);refresh()
     if(page==='weather'&&toggle==='online')fetchWeather()
   }
 }
 if(speed&&+speed===state.speed){refresh();return}
 if(speed&&+speed!==state.speed){state.speed=+speed;changed('Chỉnh quạt đến mức '+speed,'fan')}
 if(step){state.target+=+step;changed('Đặt máy lạnh ở '+state.target+'°C','ac')}
 if(timer!==undefined){
   if(+timer)state.timers[page]=Date.now()+timer*60000
   else delete state.timers[page]
   changed((+timer?'Hẹn tắt ':'Hủy hẹn giờ ')+names[page].toLowerCase()+(+timer?' sau '+timer+' phút':''),page)
 }
})
document.addEventListener('input',e=>{if(e.target.id==='brightness')showBrightness(+e.target.value)})
document.addEventListener('change',e=>{
 const el=e.target
 if(el.id==='lampMode'){setLampMode(el.value);return}
 if(el.id==='brightness'){state.brightness=+el.value;changed('Chỉnh độ sáng đến '+el.value+'%','lamp')}
 if(el.dataset.range){ranges[el.dataset.range]=+el.value;drawCharts()}
 if(el.id==='mode'){manual();state.mode=el.value;changed('Máy lạnh · '+modes[state.mode][0],'ac')}
 if(el.id==='city'){state.city=el.value;save('state',state);fetchWeather()}
})
function checkTimers(){
 for(const k of devices){
   if(state.timers[k]&&state.timers[k]<=Date.now()){
     if(k!=='lamp')manual()
     state[k]=false;delete state.timers[k]
     record('Tự tắt '+names[k].toLowerCase()+' theo hẹn giờ',k)
     sample();refresh()
     if($('#deviceLog'))$('#deviceLog').innerHTML=logs(page)
     if(page==='log')render()
     toast(names[k]+' đã tắt theo hẹn giờ')
   }
 }
}
window.addEventListener('hashchange',render)
window.addEventListener('resize',drawCharts)
window.addEventListener('keydown',e=>{if(e.key==='Escape')document.body.classList.remove('open')})
window.addEventListener('storage',e=>{
 if(e.key==='smarthome.state'&&e.newValue){state=JSON.parse(e.newValue);motorSpeed(Date.now());if(['log','weather'].includes(page))render();else{refresh();if($('#deviceLog'))$('#deviceLog').innerHTML=logs(page)}}
 if(e.key==='smarthome.series'&&e.newValue){historyData=JSON.parse(e.newValue);roomTemp=historyData.at(-1)[1];roomHum=historyData.at(-1)[2];refresh()}
})
navbar();sample();render();checkTimers();if(state.auto)applyPlan()
requestAnimationFrame(spinFan)
document.fonts.ready.then(drawCharts)
setInterval(()=>{clock();checkTimers()},1000)
setInterval(()=>{
 if(document.hidden)return
 const elapsed=Date.now()-historyData.at(-1)[0]
 const changing=Date.now()<motor.start+motor.duration||historyData.at(-1)[3]!==motor.to
 if(elapsed>=(changing?350:2950)){sample();refresh()}
},400)
document.addEventListener('visibilitychange',()=>{if(!document.hidden){checkTimers();sample();refresh()}})
