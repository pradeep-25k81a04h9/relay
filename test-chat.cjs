const fs=require('fs'),vm=require('vm'),assert=require('assert')
const controls={},calls=[]
function element(){
 return {value:'',children:[],classList:{add(){}},setAttribute(){},showModal(){this.open=true},
   append(x){this.children.push(x)},replaceChildren(){this.children=[]},focus(){},
   scrollIntoView(){},querySelectorAll(){return []}}
}
const el=s=>controls[s]??=element()
const ctx=vm.createContext({document:{addEventListener(){},createElement:element,querySelector:el,querySelectorAll:()=>[]},
 location:{protocol:'file:'},localStorage:{getItem:()=>null,setItem(){}},clearTimeout,setTimeout,console,
 fetch:async(url,opts)=>{
  assert.equal(url,'/chat')
  calls.push(JSON.parse(opts.body))
  return {ok:true,json:async()=>({answer:'<script>untrusted</script>'})}
 }})
ctx.window=ctx
const run=code=>vm.runInContext(code,ctx)
for(const block of fs.readFileSync('Relay.html','utf8').split('<script>').slice(1))run(block.split('</script>')[0])
async function ask(text='Why?'){
 el('#question').value=text
 await run('sendChat({preventDefault(){}})')
}
;(async()=>{
 run('askRelay()')
 assert(el('#sendChat').disabled)
 run('chatReady=true;askRelay()')
 await ask('xai-fake')
 assert.equal(calls.length,0)
 await ask()
 assert.equal(el('#turns').children.at(-1).textContent,'<script>untrusted</script>')
 assert.equal(calls[0].context,'')
 await ask()
 assert.equal(calls[1].history.length,1)
 el('#shareCase').checked=true
 run('clearChat()')
 await ask()
 assert.equal(calls[2].history.length,0)
 assert(calls[2].context.includes('PostgreSQL'))
 assert(!calls[2].context.includes('"note"'))
 run('askRelay(data[1].id)')
 assert(!el('#shareCase').checked)
 console.log('Chat interaction checks passed')
})()
