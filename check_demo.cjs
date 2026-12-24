const fs=require('fs'),assert=require('assert')
const html=fs.readFileSync(__dirname+'/docs/index.html','utf8')
const els={}
global.document={getElementById:k=>els[k]??={replaceChildren(...a){this.value=a[0]?.value||''}},querySelector:()=>({})}
global.Option=class {constructor(value){this.value=value}}
eval(html.split('<script>')[1].split('</script>')[0]+`
assert.equal(data.length,96)
let light=false
document.documentElement={classList:{toggle:(key,v)=>{light=v},contains:()=>light}}
els.theme.onclick()
assert(light)
assert.equal(els.theme.textContent,'Dark mode')
els.theme.onclick()
assert(!light)
for(let id of ['C01','C02','C03','C04'])for(let l of ['squat','bench press']){
 render(id,l)
 assert(!els.forecast.innerHTML.includes('NaN'))
 assert(els.historyRows.innerHTML.length>0)
 assert(els.results.innerHTML.includes('Six-week trend'))
}
render("C01","squat")
console.log(els.forecast.innerHTML)
`)
