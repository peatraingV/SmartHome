// Màu sắc minh họa trên màn hình. Không dùng để hiệu chuẩn đèn thật.
const lampModes={
 read:{label:'Đọc sách', icon:'book', value:75, shade:'Vàng ấm'},
 work:{label:'Làm việc', icon:'work', value:100, shade:'Trắng mát'},
 sleep:{label:'Ngủ', icon:'moon', value:10, shade:'Hổ phách'}
}
icons.book='<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>'
icons.work='<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8m-4-4v4"/>'
function lampPicker(){
 return `<label class="mode lampMode"><span id="lampSymbol"></span>
 <select id="lampMode" aria-label="Chế độ đèn">
 ${Object.entries(lampModes).map(([key,m])=>`<option value="${key}">${m.label}</option>`).join('')}
 <option value="custom" disabled>Tùy chỉnh</option>
 </select>${icon('down',14)}</label>`
}
function lampButtons(){
 return `<div class="lightPresets" role="group" aria-label="Chế độ đèn">${Object.entries(lampModes).map(([key,m])=>`<button data-light="${key}" title="${m.shade} · ${m.value}%">${icon(m.icon,19)}<span>${m.label}</span><small>${m.value}%</small></button>`).join('')}</div>`
}
function setLampMode(key){
 if(!state.lamp||!Object.hasOwn(lampModes,key))return
 const m=lampModes[key]
 state.lampMode=key
 state.brightness=m.value
 changed('Đèn · '+m.label+' · '+m.shade+' · '+m.value+'%','lamp')
}
function renderLampMode(value){
 const mode=lampModes[state.lampMode]
 const selected=value===mode.value?state.lampMode:'custom'
 document.body.dataset.lighting=state.lampMode
 document.body.style.setProperty('--lampBrightness',String(value/100))
 const picker=$('#lampMode')
 if(picker){
  picker.disabled=!state.lamp
  if(picker.value!==selected)picker.value=selected
  $('#lampSymbol').innerHTML=icon(mode.icon,16)
 }
 for(const b of document.querySelectorAll('[data-light]')){
  b.disabled=!state.lamp
  b.setAttribute('aria-pressed',b.dataset.light===selected)
 }
 const tone=$('#lampTone')
 if(tone)tone.textContent=mode.shade+(selected==='custom'?' · Tùy chỉnh':'')
}
