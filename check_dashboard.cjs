const fs=require('fs'),assert=require('assert')
const code=fs.readFileSync(__dirname+'/dashboard.html','utf8').split('<script>')[1].split('</script>')[0]
const els={}
global.document={getElementById:k=>els[k]??={replaceChildren(...a){this.value=a[0]?.value||''}}}
global.Option=class {constructor(value){this.value=value}}
eval(code.split('refresh().catch')[0]+`
data=JSON.parse(require('child_process').execFileSync('python3',[__dirname+'/demo_features.py']))
render('C03','squat')
assert(els.analysis.innerHTML.includes('Possible plateau'))
assert(els.chart.innerHTML.includes('stroke-dasharray'))
render('C01','squat')
assert(els.analysis.innerHTML.includes('Rising'))
assert(els.cards.innerHTML.includes('11/12'))
assert(els.forecast.innerHTML.includes('6 past'))
data.push({id:'C01',week:'2026-12-28',exercise:null,done:0,planned:3})
render()
assert(els.forecast.innerHTML.includes('No set'))
data=data.slice(-1);render()
assert(els.cards.innerHTML.includes('0/3'))
console.log('Dashboard checks passed')
`)
