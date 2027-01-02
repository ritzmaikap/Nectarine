// Keep the five questions separate from the open-ended Eureka conversation.
const questions = [
  ['hobby', 'What do you enjoy doing outside work or study?', 'Photography, cricket, reading…'],
  ['strength', 'What do people often rely on you for?', 'Listening, solving problems, teamwork…'],
  ['area', 'Which field would you like to explore first?', 'Choose a field'],
  ['skills', 'Which tools do you use, and what have you built with them?', 'Python, SQL, or just starting out'],
  ['goal', 'What brought you to Nectarine? What would you like to achieve?', 'I want to build my first data pipeline…']
]
let learner = null
const wizard = document.getElementById('intro')
let saving = false

async function profileRequest(data) {
  const options = {cache:'no-store'}
  if (data) Object.assign(options, {
    method:'PUT', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)
  })
  const result = await fetch('/api/profile', options)
  if (result.status === 401) {
    location.reload()
    throw new Error('Session expired.')
  }
  if (!result.ok) throw new Error('Could not save this step. Check your connection and try again.')
  return result.json()
}

async function loadLearner() {
  if (!account) return
  try { learner = await profileRequest() }
  catch { learner = null }
}

function showExercise() {
  dash(1)
  const index = catalogue.indexOf(learner.plan.module)
  const lesson = document.querySelectorAll('.catalog details')[index]
  if (lesson) {
    lesson.open = true
    lesson.scrollIntoView({block:'center'})
  }
}

function drawLearner() {
  if (!account) return
  const heading = document.querySelector('.greet')
  const cards = document.querySelectorAll('.grid .card')
  const plan = learner?.plan
  const edit = document.createElement('button')
  edit.textContent = !learner ? 'Reload profile' : plan ? 'Edit profile' : 'Finish setup'
  edit.onclick = () => learner ? beginProfile() : location.reload()
  heading?.append(edit)
  if (!plan || cards.length !== 2) return

  // Untrusted responses are inserted as plain text, never as HTML.
  function fill(card, label, title, text, button, action) {
    card.querySelector('.tag').textContent = label
    card.querySelector('h2').textContent = title
    card.querySelector('p').textContent = text
    const link = card.querySelector('button')
    link.textContent = button
    link.onclick = action
  }
  // The server supplies the same saved cards on every sign-in.
  fill(cards[0], 'Your strengths', 'What sets you apart', plan.strengths,
    'Review my answers →', () => beginProfile())
  fill(cards[1], 'Your suggested path', plan.role, plan.guidance,
    'Explore ' + plan.module + ' →', showExercise)
}

function beginProfile() {
  if (!account || !learner || wizard.open) return
  if (!mini.hidden) minimise()
  const editing = Boolean(learner.plan)
  const draft = {...learner.answers}
  let step = editing ? 0 : questions.findIndex(([key]) => !draft[key])
  if (step < 0) step = 4
  wizard.setAttribute('aria-label', 'Personalise Nectarine')
  wizard.innerHTML = `
    <div class="identity"><span class="signal">${icon}</span>
      <div><strong>Meet Eureka</strong><small id="stepNumber"></small></div>
      <button id="later">${editing ? 'Cancel' : 'Later'}</button>
    </div>
    <progress max="5" aria-label="Profile progress"></progress>
    <div id="history" role="log"></div>
    <small id="notice">When you finish, Eureka uses Google Gemini to analyse your five answers and personalise future chat. Avoid sensitive details. Google may use free-tier data to improve its products.</small>
    <div id="profileError" role="alert"></div>
    <form id="answerForm"></form>
    <div class="row"><button class="link" id="backStep">← Back</button>
      <small>${editing ? 'Changing your answers updates both cards and starts a new chat.' : 'Answers saved as you go.'}</small></div>`
  const find = s => wizard.querySelector(s)
  const log = find('#history')
  const form = find('form')
  find('#later').onclick = () => {if (!saving) wizard.close()}
  wizard.oncancel = e => {if (saving) e.preventDefault()}
  find('#backStep').onclick = () => {if (!saving && step) {step--; show()}}
  function bubble(text, mine=false) {
    const line = document.createElement('div')
    line.className = mine ? 'bubble me' : 'bubble'
    line.textContent = text
    log.append(line)
  }
  function show() {
    const [key, question, hint] = questions[step]
    const final = step === 4
    log.replaceChildren()
    bubble('Hi ' + (account.preferred_name || account.first_name) + '! Let’s find a next step that fits you. I’ll ask five short questions, starting with something you enjoy.')
    for (const [field, label] of questions.slice(0,step)) {
      bubble(label)
      bubble(draft[field], true)
    }
    bubble(question)
    find('#profileError').textContent = ''
    find('#stepNumber').textContent = 'Your profile · '+(step+1)+' of 5'
    find('progress').value = step + 1
    find('#backStep').disabled = step === 0
    const input = document.createElement(key === 'area' ? 'select' : 'input')
    if (key === 'area') {
      input.add(new Option(hint, ''))
      for (const name of Object.keys(tracks)) input.add(new Option(name, name))
    } else {
      input.maxLength = 220
      input.placeholder = hint
    }
    input.required = true
    input.setAttribute('aria-label', question)
    input.value = draft[key] || ''
    const send = document.createElement('button')
    send.className = 'primary'
    send.textContent = final ? 'Get my plan' : 'Send ↑'
    form.replaceChildren(input, send)
    input.focus()
    log.scrollTop = log.scrollHeight
    form.onsubmit = async event => {
      event.preventDefault()
      if (saving || !input.value.trim()) return
      draft[key] = input.value.trim()
      saving = true
      input.disabled = send.disabled = true
      send.textContent = final ? 'Thinking…' : 'Saving…'
      try {
        // Existing profiles remain intact until all edits are confirmed.
        if (!editing || final) {
          learner = await profileRequest({...draft, finish:final})
        }
        if (final) {
          wizard.close()
          if (editing) {location.reload();return}
          dash()
        } else {
          step++
          show()
        }
      } catch (error) {
        find('#profileError').textContent = error.message
        send.textContent = 'Retry'
      } finally {
        saving = false
        input.disabled = send.disabled = false
      }
    }
  }
  wizard.showModal()
  show()
}
