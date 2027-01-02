// Move the same chat element between the dashboard, corner and expanded view.
function say(v,m=''){let d=document.createElement('div');d.className='bubble '+m;d.textContent=v;feed.append(d);feed.scrollTop=feed.scrollHeight}



let slot=null,flight=null,frame=0,compact=false
const reduced=window.matchMedia('(prefers-reduced-motion: reduce)')
function stopFlight(){
 cancelAnimationFrame(frame)
 if(!flight)return
 park.append(panel);panel.style.opacity=''
 flight.remove();flight=null;launcher.classList.remove('moving')
}
function moveChat(toButton){
 const origin=flight||panel
 const from=origin.getBoundingClientRect()
 const startAlpha=flight?Number(panel.style.opacity):1
 const fromMini=panel.parentElement===mini
 const scroll=feed.scrollTop
 stopFlight()
 compact=toButton
 mini.hidden=true;launcher.hidden=false
 expandBtn.textContent='Expand ↗'
 const rect=slot.getBoundingClientRect()
 const width=rect.width,height=rect.height
 const finish=()=>{
  stopFlight()
  launcher.hidden=!toButton
  if(toButton)park.append(panel)
  else{slot.append(panel);feed.scrollTop=feed.scrollHeight}
 }
 if(reduced.matches||!width||!height){finish();return}
 launcher.classList.add('moving')
 const pill=launcher.getBoundingClientRect()
 const start=(!toButton&&!fromMini&&startAlpha===1&&!from.width)?pill:from
 const alpha=start===pill?0:startAlpha
 flight=document.createElement('div');flight.id='flight';flight.inert=true
 flight.style.width=width+'px';flight.style.height=height+'px'
 const stamp=document.createElement('div');stamp.className='stamp';stamp.innerHTML=launcher.innerHTML
 document.body.append(flight);flight.append(panel,stamp);feed.scrollTop=scroll||feed.scrollHeight
 const distance=Math.hypot(start.left-(toButton?pill:rect).left,start.top-(toButton?pill:rect).top)
 const duration=Math.min(185,Math.max(85,85+distance*.18))
 const begin=performance.now()
 function draw(now){
  const t=Math.min(1,Math.max(0,(now-begin)/duration))
  if(t===1||reduced.matches){finish();return}
  const end=toButton?pill:slot.getBoundingClientRect()
  const p=t*(1.35+t*(.30-.65*t)),mix=(x,y)=>x+(y-x)*p
  const x=mix(start.left,end.left)
  const y=mix(start.top,end.top)
  const sx=mix(start.width,end.width)/width,sy=mix(start.height,end.height)/height
  const opacity=Math.min(1,Math.max(0,alpha+(Number(!toButton)-alpha)*p+(toButton?-1:1)*Math.sin(Math.PI*p)*.19))
  flight.style.transform='translate3d('+x+'px,'+y+'px,0) scale('+sx+','+sy+')'
  flight.style.borderRadius=(mix(28-8*alpha,toButton?28:20)/sx)+'px / '+(mix(28-8*alpha,toButton?28:20)/sy)+'px'
  panel.style.opacity=opacity
  stamp.style.opacity=1-opacity
  stamp.style.transform='scale('+1/sx+','+1/sy+')'
  frame=requestAnimationFrame(draw)
 }
 draw(begin)
}
function clearDock(){
 stopFlight();compact=false;slot=null;mini.hidden=true;park.append(panel)
 expandBtn.textContent='Expand ↗'
}
function placeChat(){
 if(wide.open)return
 if(!slot){launcher.hidden=!mini.hidden;return}
 const bottom=slot.getBoundingClientRect().bottom
 if(!compact&&bottom<=108)moveChat(true)
 else if(compact&&bottom>=126)moveChat(false)
 else if(!flight)launcher.hidden=!compact||!mini.hidden
}
const observer=new IntersectionObserver(placeChat,{threshold:[0,.3,.35,1]})
window.addEventListener('scroll',placeChat,{passive:true})
window.addEventListener('resize',placeChat)
function openChat(){
 if (slot && !compact && !flight) {
  slot.scrollIntoView({block:'center'})
  chat.elements[0].focus({preventScroll:true})
  return
 }
 if(flight)return
 if(!feed.children.length)say(hello())
 mini.hidden=false;launcher.hidden=true;mini.append(panel)
 expandBtn.textContent='Minimise −'
 feed.scrollTop=feed.scrollHeight;chat.elements[0].focus({preventScroll:true})
}
function minimise(){
 mini.hidden=true;park.append(panel);placeChat()
 if(!launcher.hidden)launcher.focus({preventScroll:true})
}
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&!mini.hidden&&!intro.open&&!access.open){e.preventDefault();minimise()}
})
function toggleChat(){
 if(!mini.hidden){minimise();return}
 if(wide.open){wide.close();return}
 wide.append(panel);expandBtn.textContent='Collapse ↙';wide.showModal();feed.scrollTop=feed.scrollHeight;chat.elements[0].focus()
}
wide.onclose=()=>{(slot||park).append(panel);expandBtn.textContent='Expand ↗';feed.scrollTop=feed.scrollHeight;placeChat()}

// Keep API requests same-origin. The server owns the HttpOnly session cookie.
const composer = chat.querySelector('input')
const controls = panel.querySelectorAll('.chips button, #chat button')
let busy = false

function setBusy(value) {
  busy = value
  controls.forEach(button => {button.disabled = value})
  feed.setAttribute('aria-busy', String(value))
}

async function requestChat(method, message) {
  const options = {method, cache:'no-store', signal:AbortSignal.timeout(60000)}
  if (message !== undefined) {
    options.headers = {'Content-Type':'application/json'}
    options.body = JSON.stringify({message})
  }
  const url = method === 'POST' ? '/api/chat' : '/api/chat/history'
  const result = await fetch(url, options)
  if (!result.ok) throw new Error('Chat request failed')
  return result.json()
}

async function restore(method = 'GET') {
  if (busy) return
  setBusy(true)
  try {
    const {turns} = await requestChat(method)
    feed.replaceChildren()
    say(hello())
    for (const [question, answer] of turns) {
      say(question, 'me')
      say(answer)
    }
    if (method === 'DELETE') chat.reset()
    mode.textContent = 'Nectarine assistant'
  } catch {
    mode.textContent = 'History unavailable'
    say('Could not load or reset this chat. Check your connection and retry.', 'problem')
  } finally {
    setBusy(false)
  }
}

async function ask(text) {
  const message = text.trim()
  if (!message || busy) return
  setBusy(true)
  say(message, 'me')
  say('Eureka is typing…', 'waiting')
  const pending = feed.lastElementChild
  try {
    const answer = await requestChat('POST', message)
    // Render all generated content as plain text, including code snippets.
    pending.textContent = answer.response
    pending.className = 'bubble'
    mode.textContent = 'Nectarine assistant'
  } catch {
    pending.className = 'bubble problem'
    pending.textContent = 'Eureka could not reply. Check the server or quota and try again.'
    if (!composer.value) composer.value = message
  } finally {
    setBusy(false)
    feed.scrollTop = feed.scrollHeight
  }
}

chat.onsubmit = event => {
  event.preventDefault()
  if (busy || !composer.value.trim()) return
  const text = composer.value
  chat.reset()
  ask(text)
  composer.focus()
}
document.getElementById('clearChat').onclick = () => restore('DELETE')
dash()
restore()
