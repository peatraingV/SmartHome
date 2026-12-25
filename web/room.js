// Room model and controller, independent of the DOM. Times are in minutes.
const cases={
 normal:['Bình thường',26.4,62,29.5,'weather'],
 hot:['Phòng nóng',32,61,35,'sun'],
 wet:['Độ ẩm cao',26.5,82,28,'hum'],
 cool:['Trời mát',23.5,55,24,'wind']
}
function thermal(room,plan){
 const ambient=room.ambient
 const limit={cool:plan.target+.6,dry:Math.max(25,plan.target+1),sleep:plan.target+1.5}
 const base=plan.ac?Math.min(ambient,limit[plan.mode]):ambient
 const equilibrium=base+.004*room.light-.05*(plan.fan?plan.speed:0)+.008*(room.hum-60)+.07*(ambient-base)
 const tau=plan.ac?{cool:12,dry:19,sleep:23}[plan.mode]:25
 return [room.temp,equilibrium,tau]
}
function trajectory(room,plan){
 const x=thermal(room,plan), total=Array(6).fill(0)
 for(let node of roomForest.trees){
   while(node.length===4)node=node[x[node[0]]<=node[1]?2:3]
   for(let j=0;j<6;j++)total[j]+=node[j]
 }
 return [room.temp,...total.map(s=>Math.round(10*s/roomForest.trees.length)/10)]
}
function matchHabit(room,habits){
 let best=null,limit=1
 for(const h of habits){
  const delta=Math.abs(room.hour-h.room.hour)
  const distance=((room.temp-h.room.temp)/2)**2+((room.hum-h.room.hum)/9)**2+
                 (Math.min(delta,24-delta)/3)**2+((room.goal-h.room.goal)/1.5)**2+
                 ((room.ambient-h.room.ambient)/3)**2
  if(distance<limit){best=h.plan;limit=distance}
 }
 return best
}
function recommendation(room,habits=[]){
 const bare=trajectory(room,{fan:false,ac:false})
 const future=bare[6],gap=future-room.goal
 const saved=matchHabit(room,habits)
 let plan,why
 if(saved){
  plan={...saved}
  why='Dùng lựa chọn bạn đã lưu trong điều kiện nhiệt độ, độ ẩm và khung giờ tương tự.'
 }else{
  const hot=room.temp>room.goal+2 || gap>2
  const dry=room.hum>=70 && !hot && room.temp>room.goal-1.5
  const stress=Math.max(gap,room.temp-room.goal)
  const level=stress>5?5:stress>3?4:stress>1.5?3:stress>.7?2:stress>0?1:0
  const fan=dry?1:level
  const sleep=(room.hour>=22||room.hour<6)&&room.temp<room.goal+2
  const mode=dry?'dry':sleep?'sleep':'cool'
  let target=room.goal
  if(hot){
   // Choose the set point with the smallest predicted comfort error.
   let error=Infinity
   for(let i=Math.max(16,room.goal-4);i<=room.goal;i++){
     const after=trajectory(room,{fan:fan>0,speed:fan,ac:true,mode,target:i})[6]
     const cost=Math.abs(after-room.goal)+.035*(room.goal-i)
     if(cost<error){target=i;error=cost}
   }
  }
  plan={fan:fan>0,speed:fan||1,ac:hot||dry,mode,target}
  why=dry?'Độ ẩm ở mức '+room.hum+'%. Ưu tiên hút ẩm với quạt nhẹ.':
    hot?(gap>2?'Nếu không làm mát, phòng có thể vượt mục tiêu '+gap.toFixed(1).replace('.',',')+'°C sau 30 phút.':'Phòng hiện cao hơn mục tiêu trên 2°C.')+
      (sleep?' Dùng chế độ ngủ vào ban đêm.':' Chọn mức cài đặt dự kiến gần mục tiêu nhất.'):
    fan?'Chênh lệch nhiệt độ nhỏ. Dùng quạt để tạo gió, chưa cần máy lạnh.':
    'Nhiệt độ hiện tại và dự báo đều nằm ở hoặc dưới mục tiêu. Tắt quạt và máy lạnh.'
 }
 return {bare,plan,why,after:trajectory(room,plan),personal:!!saved}
}
