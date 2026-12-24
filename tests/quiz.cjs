// 離線測驗頁：A2 鎖定、A7 信心必填、A9 提交後固定、B4 作答時間、B7 全形、B8 保存進度。
// 輕量假 DOM，不需安裝套件。
const assert=require('node:assert/strict')
const html=require('fs').readFileSync(require('path').join(__dirname,'../skills/ial-skill/assets/quiz.html'),'utf8')
class Element{
  constructor(tag){this.tag=tag;this.children=[]}
  append(x){this.children.push(x)}
  replaceChildren(){this.children=[]}
  setAttribute(k,v){this[k]=v}
}
const quiz={id:'q',domain:'英文',mode:'formal',items:[
  {concept:'a',prompt:'一',accept:['5'],why:'w'},
  {concept:'b',prompt:'二',accept:['is'],why:'w'},
  {concept:'a',prompt:'三',choices:['is','are'],key:1,why:'w'}]}
let app,saved,page
function open(storage,now='2026-01-05T17:30:00Z',lesson=quiz){
  app=new Element('main');saved=null;page={documentElement:{},getElementById:()=>app,createElement:t=>new Element(t)}
  class Clock extends Date{constructor(...a){a.length?super(...a):super(now)}}
  require('vm').runInNewContext(html.split('<script>')[1].split('</script>')[0].replace('/*DATA*/',()=>JSON.stringify(lesson)),{
    document:page,localStorage:storage,Date:Clock,
    Blob:class{constructor(x){saved=x[0]}},URL:{createObjectURL:()=>'blob:'}})
}
function memory(){const m={};return{getItem:k=>m[k]??null,setItem:(k,v)=>{m[k]=String(v)}}}
const all=(e=app)=>[e,...e.children.flatMap(x=>all(x))]
const text=()=>all().map(e=>{
  assert.ok(!('textContent' in e)||e.textContent!==undefined,'有一句介面文字沒定義')
  return e.textContent||''
}).join('\n')
const button=t=>{const b=all().find(e=>e.tag==='button'&&e.textContent.includes(t));assert.ok(b,'找不到按鈕 '+t);return b}
const click=t=>{const b=button(t);assert.ok(!b.disabled,t+' 不能按');b.onclick()}
const field=()=>all().find(e=>e.tag==='input')
const type=t=>{field().value=t;field().oninput()}
process.env.TZ='Asia/Taipei'

// A2：短答離開後鎖定。A7：沒選信心不能往下，「想不起來」除外。
let disk=memory();open(disk)
assert.ok(button('下一題').disabled)
type('xxx');assert.ok(button('下一題').disabled,'沒選信心不能往下')
click('確定');assert.ok(!button('下一題').disabled)
type('５');assert.ok(button('下一題').disabled,'改答案後要重選信心')
click('想不起來');assert.ok(!button('下一題').disabled)
type('５');click('不確定');click('下一題')
type('is');click('確定')
click('上一題')
assert.ok(field().disabled,'短答離開後要鎖定')
assert.equal(field().value,'５')
for(const t of ['想不起來','確定','不確定','猜的'])assert.ok(button(t).disabled,t+' 要鎖定')
click('下一題')

// B8：重新整理後答案、信心、題號與鎖定都還在。
type('is  ');click('猜的')
open(disk)
assert.equal(field().value,'is');assert.equal(button('猜的')['aria-pressed'],true)
click('上一題');assert.equal(field().value,'５');assert.ok(field().disabled,'重新整理不能解除鎖定')
click('下一題');type('was')
open(disk);assert.equal(field().value,'was','打字當下就要保存')
click('確定');click('下一題')
assert.ok(!field(),'第三題是選擇題')
click('A　is');assert.ok(button('提交').disabled,'選擇題也要選信心')
click('確定');click('B　are');assert.ok(button('提交').disabled)
click('不確定');text();click('提交並看解析');text()

// B4：當地日期與時差。B7：全形算對。
const first=saved
assert.deepEqual(JSON.parse(first),{id:'q',submitted_at:'2026-01-06T01:30:00+08:00',answers:[['５','low'],['was','high'],[1,'low']]})
assert.ok(text().includes('本輪答對 2 / 3 題'))

// 答錯的正解先收合，答對的直接顯示。
const cards=all().filter(e=>e.tag==='article'),folded=c=>c.children.find(e=>e.tag==='details')
assert.deepEqual(cards.map(c=>!!folded(c)),[false,true,false])
assert.ok(!cards[1].children.some(e=>e.textContent?.includes('正解：')),'正解只能在收合區內')
assert.ok(folded(cards[1]).children.some(e=>e.textContent==='正解：is'))

// A9：提交後重新整理仍是同一份，不能看完解析再重做。
open(disk,'2026-01-09T00:00:00Z')
assert.equal(saved,first);assert.ok(!all().some(e=>e.tag==='button'&&e.textContent.includes('下一題')))
open(disk,undefined,{...quiz,id:'other'});assert.equal(saved,null,'不同測驗互不影響')

// 無法保存或內容損壞時照樣能作答，並提醒使用者。
const broken=()=>{throw new Error('blocked')}
for(const storage of [undefined,{getItem:broken,setItem:broken},{getItem:()=>'{壞掉',setItem:()=>{}}]){
  process.env.TZ='America/St_Johns'
  open(storage)
  assert.equal(text().includes('無法保存進度'),!storage||storage.getItem===broken)
  click('想不起來');click('下一題');click('想不起來');click('下一題');click('想不起來');click('提交')
  assert.ok(!all().some(e=>e.tag==='details'),'想不起來直接看正解')
  assert.equal(JSON.parse(saved).submitted_at,'2026-01-05T14:00:00-03:30')
}

// 英文介面：每個畫面都不能混到中文，作答檔格式與中文版相同。沒寫 lang 時維持中文。
process.env.TZ='Asia/Taipei'
const english={id:'en',domain:'English',mode:'formal',lang:'en',items:[
  {concept:'a',prompt:'One',accept:['5'],why:'w'},
  {concept:'b',prompt:'Two',accept:['is'],why:'w'},
  {concept:'a',prompt:'Three',choices:['is','are'],key:1,why:'w'}]}
const allEnglish=()=>{
  const shown=[page.title,text(),...all().flatMap(e=>[e.placeholder,e['aria-label']])].join('\n')
  assert.doesNotMatch(shown,/[\u4e00-\u9fff，。：（）]/)
}
open(undefined,undefined,english);allEnglish()
assert.ok(text().includes('cannot save your progress'))
disk=memory();open(disk,undefined,english);allEnglish()
assert.equal(page.documentElement.lang,'en')
type('5');click('Not sure');click('Next');allEnglish()
click('Back');allEnglish();assert.ok(field().disabled);click('Next')
type('was');click('Sure');click('Next');allEnglish()
click("Can't recall");click('Submit');allEnglish()
assert.ok(text().includes('You got 1 of 3 right'))
assert.deepEqual(JSON.parse(saved).answers,[['5','low'],['was','high'],[-1,null]])
assert.deepEqual(all().filter(e=>e.tag==='article').map(c=>!!folded(c)),[false,true,false])
open(memory());assert.equal(page.documentElement.lang,'zh-Hant');assert.equal(page.title,'IAL SKILL · 自我驗收')
text()
console.log('quiz page OK（中文、English）')
