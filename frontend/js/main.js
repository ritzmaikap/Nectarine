// Guest dashboard and the approved lesson catalogue.
const main=document.querySelector('main'),esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
// Identity is loaded by auth.js before rendering.
const icon='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="M20 15a4 4 0 0 1-4 4h-5l-6 3v-4a4 4 0 0 1-3-4V7a4 4 0 0 1 4-4h11a4 4 0 0 1 4 4v7z"/><path stroke-width="2.4" d="M6 11h2m3 0h2m3 0h2"/></svg>'
chatIcon.innerHTML=icon;launcher.innerHTML=icon+'<span>Chat with Eureka</span>'
const hello=()=> 'Hi, I’m Eureka! '+'Unsure where to start? Ask me about careers, how to use Nectarine or a topic you’re curious about.'
const tracks={'Data engineering':['Data engineer','Python','SQL','ETL'],'Web development':['Web developer','HTML','CSS','JavaScript'],'Machine learning':['ML engineer','Python','Statistics','Regression'],'Cloud engineering':['Cloud engineer','Linux','Networking','AWS']}
const tasks=['Write a function that removes duplicates from a list.','Group orders by customer and sum their totals.','Read a CSV, clean empty rows and save the result.','Build a page with a heading, labels and a form.','Use a media query to stack two columns on mobile.','Add a click handler that updates a heading.','Compare the mean and median of 1, 2 and 15.','Plot study hours against scores and fit a line.','List hidden files in your home directory.','Trace the steps from a domain name to an IP address.','Sketch a private S3 bucket and its access policy.']

const catalogue=[...new Set(Object.values(tracks).flatMap(t=>t.slice(1)))]
const wave=Array.from({length:46},(_,i)=>'<path d="M-10 '+(270+i*3)+' C160 '+(340-i*4)+' 260 '+(-160+i*8)+' 430 '+(85+i*3)+' S640 '+(190-i*6)+' 720 '+(-70+i*4)+'" />').join('')
function dash(j=0){
const list=catalogue
tabs.innerHTML=['Overview','Modules','Career guidance','My journey'].map((v,k)=>'<button class="'+(k==j?'on':'')+'" onclick="dash('+k+')">'+v+'</button>').join('')
renderAccount()
clearDock();launcher.hidden=j===0
let banner=`<div class=banner><svg viewBox="0 0 700 300" preserveAspectRatio="none" fill="none" stroke="#ffa16c" stroke-width="1.1" aria-hidden=true>${wave}</svg><div><b class=tag>Your learning assistant</b><h1>Let’s talk about <br>your <em>next step.</em></h1><p>From a first coding exercise to a change of career, start with a question.</p></div>
<div id=dock></div></div>`
const about='<h2>What makes you, you?</h2><p>Choose a topic you enjoy and try a short exercise. Ask Eureka how your interests could translate into technical skills.</p><button class=link onclick="dash(1)">Explore modules →</button>'
const suggested='<h2>Which path fits you?</h2><p>Compare roles, explore the skills each one needs and try a project before you decide.</p><button class=link onclick="dash(2)">Compare careers →</button>'
let cards='<div class=grid><div class=card><b class=tag>Your strengths</b>'+about+'</div><div class=card><b class=tag>Your next move</b>'+suggested+'</div></div>'
let modules='<div class=catalog><div class=row><h2>'+(j?'Learning modules':'Explore modules')+'</h2>'+(j?'<button onclick="openChat()">Ask Eureka ↗</button>':'<button class=link onclick="dash(1)">View all '+list.length+' →</button>')+'</div><p>Choose a topic to reveal a practice exercise.</p>'+list.slice(0,j?list.length:7).map((v,i)=>'<details><summary><span>'+String(i+1).padStart(2,'0')+'</span>'+v+'</summary><p>'+tasks[catalogue.indexOf(v)]+'</p></details>').join('')+'</div>'
let guide='<h1>Career guidance</h1><p>Choose a role to see a learning sequence and a portfolio idea.</p>'+Object.values(tracks).map(([r,...l],i)=>'<details><summary>'+r+'</summary><p>'+l.join(' → ')+'</p><p>'+['Build a pipeline that turns a sales CSV into a daily report.','Build a responsive course catalogue with a search filter.','Predict bike hire demand using weather data.','Design a private cloud backup for course materials.'][i]+'</p><button onclick="dash(1)">Browse modules →</button></details>').join('')+'<button class=primary onclick="openChat()">Ask Eureka ↗</button>'
const greeting = account ? '<div class="greet"><h2>Hi, ' + esc(account.preferred_name || account.first_name) + '!</h2></div>' : ''
main.innerHTML=greeting+[banner+cards+modules,modules,guide,'<h1>My journey</h1><p>Progress tracking is coming soon. For now, pick one exercise and save your work on your computer.</p><button class=dark onclick="dash(1)">Choose an exercise →</button>'][j]+'<footer>Nectarine · Chat keeps six recent exchanges for 30 minutes of inactivity. Messages may go to Google. Avoid sensitive information.</footer>'
drawLearner()
if(!j){slot=document.getElementById('dock');slot.append(panel);observer.observe(slot);if(!feed.children.length)say(hello());feed.scrollTop=feed.scrollHeight}window.scrollTo(0,0)}

