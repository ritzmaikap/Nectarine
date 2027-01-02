// Account details stay in memory. The browser handles the HttpOnly cookie.
const accountDialog = document.getElementById('access')
const channel = 'BroadcastChannel' in window ? new BroadcastChannel('nectarine-auth') : null
if (channel) channel.onmessage = () => location.reload()
let account = null

async function accountRequest(action, body) {
  const options = {cache: 'no-store', credentials: 'same-origin'}
  if (body) {
    options.method = 'POST'
    options.headers = {'Content-Type':'application/json'}
    options.body = JSON.stringify(body)
  }
  const response = await fetch('/api/auth/' + action, options)
  const result = await response.json()
  if (!response.ok) throw new Error(result.detail || 'Please try again.')
  return result.user
}

function accountChanged() {
  channel?.postMessage('changed')
  // A full reload drops old DOM nodes and any reply still in flight.
  location.reload()
}

function renderAccount() {
  actions.replaceChildren()
  function button(label, callback, style='dark') {
    const b = document.createElement('button')
    b.textContent = label
    b.className = style
    b.onclick = callback
    actions.append(b)
  }
  if (!account) {
    button('Sign in', () => openAccount(false), 'link')
    button('Join free', () => openAccount(true))
    return
  }
  button('Sign out', async () => {
    try {
      await accountRequest('logout', {})
      accountChanged()
    } catch {
      alert('Sign-out could not be confirmed. Check your connection and try again.')
    }
  })
}

function openAccount(join) {
  if (!mini.hidden) minimise()
  accountDialog.setAttribute('aria-labelledby','account-title')
  accountDialog.innerHTML = `
    <div class="row"><h2 id="account-title">${join?'Join Nectarine':'Welcome back'}</h2>
    <button type="button" id="dismiss" aria-label="Close">×</button></div>
    <form method="post">
      ${join ? `<div class="pair">
        <div><label for="first">First name</label><input id="first" name="first_name" autocomplete="given-name" required maxlength="80"></div>
        <div><label for="last">Last name</label><input id="last" name="last_name" autocomplete="family-name" required maxlength="80"></div>
      </div>
      <label for="preferred">Preferred name (optional)</label>
      <input id="preferred" name="preferred_name" autocomplete="nickname" maxlength="80">` : ''}
      <label for="mail">Email address</label>
      <input id="mail" name="email" autocomplete="username" type="email" required maxlength="254">
      <label for="secret">Password ${join?'· 8–128 characters':''}</label>
      <div class="pwd"><input id="secret" name="password" type="password"
        autocomplete="${join?'new-password':'current-password'}" minlength="8" maxlength="128" required>
        <button type="button" id="reveal" aria-label="Show password" aria-pressed="false">
          <svg width="22" style="width:22px" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
          <path d="M2 12Q12 -3 22 12Q12 27 2 12Z"/><circle cx="12" cy="12" r="3"/></svg>
        </button>
      </div>
      <small>Signing in or creating an account starts a new chat.</small>
      <div role="alert" id="error"></div>
      <button class="primary" type="submit">${join?'Create account':'Sign in'} →</button>
    </form>
    <button class="link" id="switchMode">${join?'Already registered? Sign in':'New to Nectarine? Sign up'}</button>`
  const find = selector => accountDialog.querySelector(selector)
  find('#dismiss').onclick = () => accountDialog.close()
  find('#switchMode').onclick = () => openAccount(!join)
  find('#reveal').onclick = event => {
    const field = find('#secret')
    const visible = field.type === 'password'
    field.type = visible ? 'text' : 'password'
    event.currentTarget.setAttribute('aria-pressed', String(visible))
    event.currentTarget.setAttribute('aria-label', visible?'Hide password':'Show password')
  }
  find('form').onsubmit = async event => {
    event.preventDefault()
    const values = Object.fromEntries(new FormData(event.currentTarget))
    const submit = find('.primary')
    submit.disabled = true
    find('#error').textContent = ''
    try {
      await accountRequest(join?'register':'login', values)
      accountChanged()
    } catch (error) {
      if (submit.isConnected) find('#error').textContent = error.message
      submit.disabled = false
    }
  }
  if (!accountDialog.open) accountDialog.showModal()
  find('input').focus()
}
accountDialog.onclose = () => accountDialog.replaceChildren()

async function boot() {
  try {
    account = await accountRequest('me')
    await loadLearner()
    dash()
    await restore()
    if (account && learner && !learner.plan) beginProfile()
  } catch {
    main.textContent = 'Nectarine could not load. Check the FastAPI server and refresh.'
  }
}
window.addEventListener('pageshow', event => { if (event.persisted) location.reload() })
document.addEventListener('visibilitychange', async () => {
  if (document.hidden) return
  try {
    const active = await accountRequest('me')
    if (active?.email !== account?.email) location.reload()
  } catch { /* Keep the current view during a brief disconnection. */ }
})
