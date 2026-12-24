const html=require("fs").readFileSync("demo/index.html","utf8");
const assert=require('node:assert/strict')
class Element{constructor(){this.children=[];this.classList={toggle(){}}}setAttribute(k,v){this[k]=v}replaceChildren(){this.children=[]}append(b){this.children.push(b)}}
const map={};const id=k=>map[k]??=new Element;
const ctx={document:{getElementById:id,querySelectorAll:()=>[],createElement:()=>new Element},matchMedia:()=>({matches:false}),requestAnimationFrame:f=>ctx.frame=f};
require("vm").runInNewContext(html.split("<script>")[1].split("</script>")[0],ctx)
const go=id('go'),m=id('mass'),period=t=>assert.equal(id('period').textContent,t+'.00 秒')
function answer(i){assert.ok(go.disabled);id('answers').children[i].onclick();assert.ok(!go.disabled);go.onclick()}
ctx.frame(10);ctx.frame(40);id('play').onclick();ctx.frame(70);id('play').onclick()
for(let reason=0;reason<4;reason++)for(let rev=0;rev<3;rev++)for(const [pred,exam,repair] of [[1,2,null],[0,0,0],[2,1,2]]){
period(2);assert.ok(m.disabled);answer(pred);period(2);answer(reason);period(4);assert.ok(!m.disabled);assert.ok(go.disabled)
m.value=9;m.oninput();period(6);assert.ok(!go.disabled);go.onclick();answer(rev);go.onclick();period(10);assert.ok(m.disabled);answer(exam)
if(repair!==null){period(3);answer(repair);period(12);assert.ok(id('desc').textContent.includes('獨立驗收 0/1 · 修復練習 '+Number(repair===0)+'/1'))}
else{period(5);assert.ok(id('desc').textContent.endsWith('獨立驗收 1/1'))}
go.onclick()
}
answer(1);id('reset').onclick();period(2);assert.ok(go.disabled);console.log('36 demo routes + reset OK')
