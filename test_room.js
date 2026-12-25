// Run manually with Node.js, no npm packages required.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const source=['room-model','room'].map(f=>fs.readFileSync(__dirname+'/web/'+f+'.js','utf8')).join('\n')
const {recommendation,cases}=vm.runInNewContext(source+'\n;({recommendation,cases})')
function inputs(id,goal=26,hour=13){
 const [,temp,hum,ambient]=cases[id]
 return {temp,hum,ambient,hour,goal,light:75}
}
const hot=recommendation(inputs('hot'))
assert.equal(hot.plan.speed,5)
assert.equal(hot.plan.ac,true)
assert.equal(hot.plan.target,24)
assert.ok(hot.after[6]<hot.bare[6])
const cool=recommendation(inputs('cool'))
assert.ok(!cool.plan.fan&&!cool.plan.ac)
assert.equal(recommendation(inputs('wet')).plan.mode,'dry')
assert.equal(recommendation(inputs('normal',26,23)).plan.mode,'sleep')
const memory=[{room:inputs('hot',26,23.7),plan:{...hot.plan,speed:2}}]
assert.equal(recommendation(inputs('hot',26,0.3),memory).plan.speed,2)
assert.equal(recommendation(inputs('hot',26,12),memory).personal,false)
assert.equal(recommendation(inputs('cool',26,0),memory).personal,false)
let count=0
for(const id in cases)for(let goal=22;goal<=30;goal++)for(let hour=0;hour<24;hour++){
 const result=recommendation(inputs(id,goal,hour))
 assert.ok(result.after.length===7&&result.bare.length===7)
 assert.ok([...result.bare,...result.after].every(Number.isFinite))
 assert.ok(result.plan.target>=16&&result.plan.target<=30)
 assert.ok(result.plan.speed>=1&&result.plan.speed<=5)
 count++
}
console.log('OK: hot, cool, dry, sleep, habits and '+count+' combinations.')
