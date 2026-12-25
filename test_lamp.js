// Chạy bằng Node.js 18+ mà không cần trình duyệt hoặc gói npm.
const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const state = {lamp:true, auto:true, timers:{lamp:456}}
const events = []
const controls={'#lampMode':{}, '#lampSymbol':{}, '#lampTone':{}}
const buttons=['read','work','sleep'].map(light=>({
  dataset:{light}, setAttribute(name,value){this[name]=value}
}))
const document={
  body:{dataset:{},style:{setProperty(k,v){this[k]=v}}},
  querySelectorAll:()=>buttons
}
const source=fs.readFileSync(__dirname+'/web/lamp.js','utf8')
const {setLampMode,renderLampMode,lampPicker,lampButtons}=vm.runInNewContext(
  source+'\n;({setLampMode,renderLampMode,lampPicker,lampButtons})',
  {state,icons:{},icon:name=>name,changed:(...args)=>events.push(args),document,$:key=>controls[key]}
)
for(const [key,label,brightness,color] of [
  ['read','Đọc sách',75,'Vàng ấm'],['work','Làm việc',100,'Trắng mát'],['sleep','Ngủ',10,'Hổ phách']
]){
  assert.ok(lampPicker().includes(label)&&lampButtons().includes(label))
  setLampMode(key)
  assert.equal(state.lampMode,key)
  assert.equal(state.brightness,brightness)
  assert.deepEqual(events.at(-1),['Đèn · '+label+' · '+color+' · '+brightness+'%','lamp'])
  renderLampMode(brightness)
  assert.equal(controls['#lampMode'].value,key)
  assert.equal(controls['#lampTone'].textContent,color)
  assert.equal(document.body.dataset.lighting,key)
  assert.equal(buttons.filter(b=>b['aria-pressed']).length,1)
  renderLampMode(20)
  assert.equal(controls['#lampMode'].value,'custom')
  assert.equal(controls['#lampTone'].textContent,color+' · Tùy chỉnh')
  assert.ok(buttons.every(b=>!b['aria-pressed']))
  assert.equal(state.auto,true)
  assert.equal(state.timers.lamp,456)
}
setLampMode('custom')
state.lamp=false
setLampMode('work')
renderLampMode(state.brightness)
assert.equal(state.brightness,10)
assert.equal(state.lampMode,'sleep')
assert.equal(events.length,3)
assert.ok(buttons.every(b=>b.disabled)&&controls['#lampMode'].disabled)
state.lamp=true
renderLampMode(state.brightness)
assert.ok(buttons.every(b=>!b.disabled)&&!controls['#lampMode'].disabled)
assert.equal(controls['#lampMode'].value,'sleep')
console.log('OK: lamp presets, custom brightness, timer, AI Auto, off and on.')
