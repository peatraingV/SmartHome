const metrics={
 temp:['Nhiệt độ','°C','#f57a4e',1,'temp'],
 rpm:['Tốc độ quạt','RPM','#7361ee',3,'fan'],
 hum:['Độ ẩm','%','#299beb',2,'hum'],
 light:['Độ sáng','%','#eaa325',4,'lamp'],
 target:['Nhiệt độ cài đặt','°C','#409dcf',5,'ac']
}
const periods={5:'5 phút qua',60:'1 giờ qua',360:'6 giờ qua',1440:'24 giờ qua'}
const ranges={}
const dec=n=>n.toFixed(1).replace('.',',')
const fmt=(k,n)=> k==='target'&&!n?'Tắt':(k==='temp'?dec(n):n)+' '+metrics[k][1]
const hm=t=>new Date(t).toLocaleTimeString('vi-VN',{hour:'2-digit',minute:'2-digit'})
function chart(k){
 const [label,unit,color,idx,ic]=metrics[k]
 return `<section class="chart panel" data-chart="${k}" style="--ink:${color}">
 <div class="line"><h3><span class="badge">${icon(ic,19)}</span>${label}</h3>
 <label class="select"><select aria-label="Khoảng thời gian ${label}" data-range="${k}">${Object.entries(periods).map(([n,l])=>`<option value="${n}" ${n==(ranges[k]||60)?'selected':''}>${l}</option>`).join('')}</select>${icon('down',15)}</label></div>
 <div class="reading"></div><div class="plot"><canvas aria-label="Biểu đồ ${label}" role="img"></canvas><div class="tip"></div></div></section>`
}
function plot(el) {
 const k=el.dataset.chart, [,unit,color,col]=metrics[k], span=(ranges[k]||60)*60000
 const end=historyData.at(-1)[0], start=end-span
 const val=historyData.at(-1)[col]
 el.querySelector('.reading').innerHTML=k==='target'&&!val?'Tắt':`${k==='temp'?dec(val):val} <small>${unit}</small>`
 const rows=historyData.filter(r=>r[0]>=start), data=[]
 const canvas=el.querySelector('canvas'), w=canvas.clientWidth,h=canvas.clientHeight
 if(w<80)return
 // Giảm số điểm vẽ trên khung dài, vẫn giữ giá trị hiện tại.
 let last=-Infinity
 for(const r of rows){
  if(r[0]-last>=span/Math.max(90,w/3)||(k==='rpm'&&r[3]!==data.at(-1)?.[3]&&end-r[0]<300000)){data.push(r);last=r[0]}
 }
 if(data.at(-1)!==rows.at(-1))data.push(rows.at(-1))
 const dpr=window.devicePixelRatio||1
 canvas.width=w*dpr;canvas.height=h*dpr
 const ctx=canvas.getContext('2d')
 ctx.scale(dpr,dpr)
 const values=data.map(r=>r[col]), min=Math.min(...values), max=Math.max(...values)
 let step=[1,2,3,4,5,10,15,20,25,30,50,100,150,200,250,300,350,400,500].find(i=>Math.floor(min/i)*i+4*i>=max+.01)||500
 let low=Math.max(0,Math.floor((min+max)/2/step-2)*step)
 if(low+4*step<max)low+=step
 if(k==='light'){low=0;step=25}
 const left=k==='rpm'?38:30,right=w-21,top=9,base=h-26
 const X=t=>left+(right-left)*(t-start)/span,Y=v=>base-(v-low)*(base-top)/(4*step)
 ctx.font='11px Inter, sans-serif';ctx.fillStyle=state.dark?'#b3bad4':'#767c95';ctx.textAlign='right';ctx.textBaseline='middle'
 for(let i=0;i<=4;i++){
   const v=low+i*step
   ctx.fillText(v,left-9,Y(v))
   ctx.strokeStyle=state.dark?'#363c58':'#e7e9f2';ctx.setLineDash([4,4]);ctx.beginPath();ctx.moveTo(left,Y(v));ctx.lineTo(right,Y(v));ctx.stroke()
 }
 ctx.textAlign='center'
 const steps=w>425&&span!==300000?6:w>365?5:3
 for(let i=0;i<=steps;i++)ctx.fillText(hm(start+span*i/steps),left+(right-left)*i/steps,h-7)
 ctx.setLineDash([])
 const fill=ctx.createLinearGradient(0,top,0,base)
 fill.addColorStop(0,color+'49');fill.addColorStop(1,color+'03')
 ctx.strokeStyle=color;ctx.lineWidth=2.7;ctx.lineJoin='round';ctx.lineCap='round'
 ctx.beginPath()
 data.forEach(([t,...row],i)=>{
   const x=X(t),y=Y(row[col-1])
   if(!i)ctx.moveTo(x,y)
   else{
     const prev=data[i-1],px=X(prev[0]),py=Y(prev[col])
     if(k==='light'||k==='target'){ctx.lineTo(x,py);ctx.lineTo(x,y)}
     else ctx.bezierCurveTo(px+(x-px)*.42,py,x-(x-px)*.42,y,x,y)
   }
 })
 ctx.stroke();ctx.lineTo(right,base);ctx.lineTo(X(data[0][0]),base);ctx.closePath();ctx.fillStyle=fill;ctx.fill()
 const dot=(r,radius,paint,border)=>{
   ctx.beginPath();ctx.arc(X(r[0]),Y(r[col]),radius,0,Math.PI*2);ctx.fillStyle=paint;ctx.fill()
   if(border){ctx.lineWidth=2;ctx.strokeStyle='white';ctx.stroke()}
 }
 dot(data.at(-1),8,color+'25');dot(data.at(-1),4.8,color,true)
 const tip=el.querySelector('.tip')
 canvas.onpointermove=e=>{
   const x=e.clientX-canvas.getBoundingClientRect().left
   const r=data.reduce((a,b)=>Math.abs(x-X(a[0]))<Math.abs(x-X(b[0]))?a:b)
   tip.innerText=hm(r[0])+' · '+fmt(k,r[col])
   tip.style.cssText=`display:block;left:${Math.max(64,Math.min(w-64,X(r[0])))}px;top:${Y(r[col])-12}px`
 }
 canvas.onpointerleave=()=>tip.style.display='none'
}
function drawCharts(){document.querySelectorAll('[data-chart]').forEach(plot)}
