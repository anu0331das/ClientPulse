const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs')
const html=fs.readFileSync('../docs/index.html','utf8'),elements={}
for(const m of html.matchAll(/id="(\w+)"([^>]*)/g))elements[m[1]]={value:m[2].match(/value="([\d.]+)"/)?.[1]||'0',setAttribute(k,v){this[k]=v}}
const ctx={document:{getElementById:id=>elements[id]},setTimeout}
vm.createContext(ctx)
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
assert.match(elements.output.innerHTML,/Estimated lean mass/)
assert.match(elements.headline.textContent,/13.3%/)
elements.lm.onclick()
assert.match(elements.headline.textContent,/49.1%/)
elements.bf.onclick()
assert.match(elements.chart.innerHTML,/2.66/)
elements.age.value=70
elements.form.onsubmit({preventDefault(){}})
assert.match(elements.message.textContent,/outside/)
console.log('Both outcomes, default input and age checks passed.')
if(process.argv[2]){
 const rows=JSON.parse(fs.readFileSync(0,'utf8'))
 const infer=vm.runInContext('(x,t)=>infer(data.export[t],x)',ctx)
 for(const t of ['bodyfat','lean']){
 const max=Math.max(...rows.map(r=>Math.abs(infer(r.x,t)-r[t])))
 console.log(t,rows.length,'predictions checked; max absolute difference',max)
 assert(max<0.0001)
 }
}
