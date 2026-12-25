// Dữ liệu thời tiết dùng múi giờ Việt Nam, độc lập với cảm biến mô phỏng trong nhà.
let requestId=0, outlook=null, selectedDay=-1, rainWeek=false
const weatherCache=new Map()
const dateVN=s=>s.slice(8,10)+'/'+s.slice(5,7)
const timeVN=s=>s.slice(11,16)
const prob=n=>n==null?'—':n+'%'
const dayTitle=(day,i)=>i===0?'Hôm nay':i===1?'Ngày mai':new Date(day.date+'T12:00:00+07:00').toLocaleDateString('vi-VN',{timeZone:'Asia/Ho_Chi_Minh',weekday:'long'})
function skyName(code,day=true){
 if(code===0)return day?'Trời nắng':'Trời quang'
 if(code<=2)return 'Có mây'
 if(code===3)return 'Nhiều mây'
 if(code<=48)return 'Sương mù'
 if(code<=57)return 'Mưa phùn'
 if(code<=67)return code===65?'Mưa to':'Có mưa'
 if(code<=77)return 'Tuyết rơi'
 if(code<=82)return 'Mưa rào'
 return code<95?'Mưa tuyết':'Mưa dông'
}
function skyIcon(code,day=true){
 const rain=code>=51,storm=code>=95,cloud=code>0
 const disc=day?`<g transform="translate(32 30)"><circle r="15" fill="url(#sunny)"/>${Array.from({length:8},(_,i)=>`<path d="M0-19v-4" transform="rotate(${i*45})" stroke="#ffc040" stroke-width="3.5" stroke-linecap="round"/>`).join('')}</g>`:
 '<path d="M39 8A22 22 0 1 0 54 41 24 24 0 0 1 39 8Z" fill="url(#moonlight)"/><path d="M49 12l1.5 5 5 1.5-5 1.5-1.5 5-1.5-5-5-1.5 5-1.5Z" fill="#ffe39a"/>'
 return `<svg class="wxicon" viewBox="0 0 64 64" aria-hidden="true">
 ${cloud?`<g transform="translate(17 -1) scale(.77)">${disc}</g>`:disc}
 ${cloud?`<g class="puff"><path d="M16 49a12.5 12.5 0 0 1-1.7-25 16.6 16.6 0 0 1 32.4 4A10.6 10.6 0 0 1 48 49Z" fill="url(#${rain?'rainy':'cloudy'})"/><path d="M8 33q3-7 10-6 4-12 15-12" fill="none" stroke="white" stroke-linecap="round" opacity=".65" stroke-width="2"/></g>`:''}
 ${rain?`<g stroke="#4abaff" stroke-width="4" stroke-linecap="round" class="drops"><path d="M19 51l-3 7m28-7-3 7"/>${storm?'':'<path d="M32 53l-3 7"/>'}</g>`:''}
 ${storm?'<path fill="#ffbc3a" d="M32 40h9l-9 10h6L24 64l4-12h-6Z"/>':''}
 </svg>`
}
function skyArt(cur){
 return `<svg aria-hidden="true" class="city-sky" viewBox="0 0 620 210" preserveAspectRatio="none">
 <defs>
 <linearGradient id="sunny" x2=".25" y2="1"><stop stop-color="#fff690"/><stop offset="1" stop-color="#ff9d19"/></linearGradient>
 <linearGradient id="moonlight" x2=".3" y2="1"><stop stop-color="#fffac5"/><stop offset="1" stop-color="#ffcd72"/></linearGradient>
 <linearGradient id="cloudy" x2=".25" y2="1"><stop stop-color="#fff"/><stop offset=".55" stop-color="#f4f9ff"/><stop offset="1" stop-color="#adcbf8"/></linearGradient>
 <linearGradient id="rainy" x2=".1" y2="1"><stop stop-color="#e1edff"/><stop offset="1" stop-color="#789ce1"/></linearGradient>
 <linearGradient id="cityfade"><stop stop-color="white" stop-opacity="0"/><stop offset=".68" stop-color="white"/></linearGradient>
 <mask id="citymask"><path d="M0 0h620v210H0Z" fill="url(#cityfade)"/></mask>
 </defs>
 <g mask="url(#citymask)">
 ${cur.day?'':Array.from({length:65},(_,i)=>`<circle cx="${(i*83)%620}" cy="${(i*41)%147}" r="${i%4*.3+.5}" opacity="${.22+i%6*.1}" fill="white"/>`).join('')}
 <g fill="white" opacity=".19" class="clouds"><path d="M101 68h114q-7-9-22-8-13-21-31-11-27-6-38 11-15-1-23 8M457 103h173V78q-19-25-53-3-22-9-31 12-26-4-35 10Z"/></g>
 <path d="M0 210L0 170Q106 106 212 148T454 163Q558 130 620 129V210Z" fill="#788ada" opacity=".7"/>
 <g fill="#2d3986" opacity=".48">${Array.from({length:31},(_,i)=>{
  const h=14+(i*53%49),x=20*i
  return `<rect x="${x}" y="${210-h}" width="21" height="${h}" rx="2"/><path d="M${x+4} ${212-h}v-6h9v6Z"/>`
 }).join('')}</g>
 <path d="M105 210v-19H168v-24h24v23h23v-14h19v-9h32v23h18v-35h14v-27h3v27h8v36h23v-22h38v18h19v-26h19v-16h3v16h14v26h31v-17h26v12h18v-26h22v25h15v-58h5v-8h4v-12h4V78h3v30h7v10h5v69h24v-30h31v53Z" fill="#202b72" opacity=".7"/>
 ${Array.from({length:44},(_,i)=>`<rect fill="${cur.day?'#abeaff':'#ffe399'}" opacity=".62" x="${(i*79)%620}" y="${194+(i*31)%14}" width="4" height="2"/>`).join('')}
 </g></svg><div class="big-weather">${skyIcon(cur.code,cur.day)}</div>`
}
function weatherPage(){
 return `<div class="heading first weather-options"><label class="select place">${icon('pin',17)}<select id="city" aria-label="Thành phố">${Object.entries(cities).map(([key,name])=>`<option value="${key}" ${state.city===key?'selected':''}>${name}</option>`).join('')}</select>${icon('down',16)}</label>
 <div class="flex"><span>Trực tuyến</span>${switcher('online','Dữ liệu trực tuyến')}<button data-action="refresh" aria-label="Cập nhật thời tiết" title="Cập nhật thời tiết" class="iconbtn">${icon('refresh',17)}</button></div></div>
 <div id="prediction"></div>`
}
async function fetchWeather(force=false){
 const id=++requestId, key=state.city+Number(state.online)
 selectedDay=-1;rainWeek=false
 const cached=weatherCache.get(key)
 if(!force&&cached&&cached.until>Date.now()){showWeather(cached.data);return}
 $('#prediction').innerHTML=`<div class="panel pending" role="status">${icon('weather',34)}${state.online?'Đang lấy dự báo từ Open-Meteo…':'Đang tạo dữ liệu mô phỏng…'}</div>`
 try{
  const res=await fetch('/api/forecast?city='+state.city+'&online='+Number(state.online))
  if(!res.ok)throw Error()
  const data=await res.json()
  if(id!==requestId||page!=='weather')return
  if(data.source!=='fallback')weatherCache.set(key,{data,until:Math.min(Date.now()+600000,Date.parse(data.time)+3600000)})
  showWeather(data)
 }catch{
  if(id===requestId&&page==='weather')$('#prediction').innerHTML='<p>Không nhận được dữ liệu. Hãy kiểm tra máy chủ Python. <button class="ghost" data-action="refresh">Thử lại</button></p>'
 }
}
function showWeather(data){
 outlook=data
 const cur=data.hours[data.index], today=data.days[0]
 const attribution=data.source==='online'?'<a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a>':data.source==='fallback'?'Không tải được Open-Meteo · Đang mô phỏng':'Dữ liệu mô phỏng'
 const low=Math.min(...data.days.map(d=>d.low)),high=Math.max(...data.days.map(d=>d.high))
 const percent=n=>(n-low)/Math.max(1,high-low)*100
 $('#prediction').innerHTML=`
 <section class="weather-hero ${cur.day?'daytime':'evening'}">
 ${skyArt(cur)}
 <div class="conditions">
 <div class="datestamp">${dateVN(cur.time)} · ${timeVN(cur.time)} (GMT+7) <span>·</span> ${attribution}</div>
 <div class="current"><b>${dec(cur.temp)}<sup>°C</sup></b><div>${skyName(cur.code,cur.day)}<small>Cảm giác như ${dec(data.feels)}°</small></div></div>
 <div class="facts"><span>${icon('hum',17)} Độ ẩm <b>${data.humidity}%</b></span><span>${icon('wind',18)} Gió <b>${dec(data.wind)} km/h</b></span><span>${icon('temp',17)} <b>${Math.round(today.low)}° – ${Math.round(today.high)}°</b></span></div></div></section>
 <div class="weather-grid">
 <div class="wx-left">
 <section class="panel by-hour"><div class="line"><h3>${icon('time',18)}Theo giờ</h3>
 <div class="flex"><button id="resetHours" data-day="-1">24 giờ tới</button>
 <button data-skip="-1" class="arrow" aria-label="Giờ trước">${icon('left',15)}</button>
 <button data-skip="1" class="arrow" aria-label="Giờ sau">${icon('right',15)}</button></div></div>
 <div id="hourly"></div></section>
 <section class="panel rain-panel"><div class="line"><h3>${icon('rain')}Khả năng mưa</h3>
 <div class="segments"><button data-week="0">Theo giờ</button><button data-week="1">7 ngày</button></div></div>
 <div id="rainPlot"></div></section></div>
 <section class="panel by-day"><h3>${icon('calendar',18)}Dự báo 7 ngày</h3>
 <p>Chọn ngày để xem từng giờ</p>
 <div class="day-list">${data.days.map((day,i)=>`<button data-day="${i}" title="${skyName(day.code)} · Khả năng mưa cao nhất ${prob(day.rain)}">
 <span>${dayTitle(day,i)}<small>${dateVN(day.date)}</small></span>
 ${skyIcon(day.code)}<span class="chance">${icon('hum',12)}${prob(day.rain)}</span>
 <span class="limits">${Math.round(day.low)}°<i><em style="left:${percent(day.low)}%;right:${100-percent(day.high)}%"></em></i><b>${Math.round(day.high)}°</b></span></button>`).join('')}</div></section>
 </div>
 <p class="wx-note">${data.source==='online'?'Nguồn dự báo theo giờ, theo ngày và khả năng mưa · <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a>.':'Toàn bộ thời tiết trên trang là dữ liệu mô phỏng.'} Xác suất mưa theo giờ ứng với một giờ kết thúc tại mốc hiển thị. Giá trị theo ngày là mức cao nhất trong ngày.</p>`
 $('#hourly').onscroll=hourButtons
 displayHours()
}
function hoursToShow(){
 const start=selectedDay<0?outlook.index+1:selectedDay*24
 return outlook.hours.slice(start,start+24)
}
function hourButtons(){
 const el=$('#hourly')
 if(!el)return
 $('[data-skip="-1"]').disabled=el.scrollLeft<=2
 $('[data-skip="1"]').disabled=el.scrollLeft+el.clientWidth>=el.scrollWidth-2
}
function displayHours(){
 const reset=$('#resetHours')
 reset.textContent=selectedDay<0?'24 giờ tới':dateVN(outlook.days[selectedDay].date)+' · Đặt lại'
 reset.disabled=selectedDay<0
 document.querySelectorAll('.day-list button').forEach((b,i)=>b.setAttribute('aria-pressed',selectedDay===i))
 const list=$('#hourly')
 list.innerHTML=hoursToShow().map(h=>`<div title="${dateVN(h.time)} · ${skyName(h.code,h.day)}">
 <span>${timeVN(h.time)}</span>${skyIcon(h.code,h.day)}<b>${Math.round(h.temp)}°</b>
 <span class="chance">${icon('hum',12)}${prob(h.rain)}</span></div>`).join('')
 list.scrollLeft=0
 hourButtons();rainChart()
}
function rainChart(){
 const rows=rainWeek?outlook.days:hoursToShow()
 const label=r=>rainWeek?dateVN(r.date):timeVN(r.time)
 const valid=rows.filter(d=>d.rain!=null)
 const max=valid.length?Math.max(...valid.map(r=>r.rain)):null
 const peak=rows.find(r=>r.rain===max)
 const hint=!valid.length?'Chưa có dữ liệu':max===0?'Xác suất mưa 0% ở các mốc có dữ liệu':`Cao nhất <b>${max}%</b> · ${rainWeek?'ngày '+label(peak):label(peak)+' ngày '+dateVN(peak.time)}`
 document.querySelectorAll('[data-week]').forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.week)===Number(rainWeek)))
 $('#rainPlot').innerHTML=`<p>${hint}</p><div class="bars ${rainWeek?'weekly':''}">
 ${[0,25,50,75,100].map(v=>`<div class="guide" style="bottom:${v}%"><span>${v}%</span></div>`).join('')}
 ${rows.map((r,i)=>`<div tabindex="0" role="img" aria-label="${label(r)} · ${prob(r.rain)}" class="bar ${r.rain===max?'peak':''}" style="--v:${r.rain??0}%">
 <i></i><strong>${label(r)} · ${prob(r.rain)}</strong><small>${rainWeek?label(r):i%3?'':label(r).slice(0,2)+'h'}</small></div>`).join('')}</div>`
}
document.addEventListener('click',e=>{
 const btn=e.target.closest('button')
 if(!btn||!outlook||!document.querySelector('#hourly'))return
 const {day,week,skip}=btn.dataset
 if(day!==undefined){
  selectedDay=+day;rainWeek=false;displayHours()
  if(matchMedia('(max-width:900px)').matches)document.querySelector('.by-hour').scrollIntoView({behavior:'smooth'})
 }
 if(week!==undefined){rainWeek=week==='1';rainChart()}
 if(skip){
  const list=document.querySelector('#hourly')
  list.scrollBy({left:+skip*(list.clientWidth+8),behavior:'smooth'})
 }
})
window.addEventListener('resize',hourButtons)
