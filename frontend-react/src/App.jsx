import { useState } from 'react'
import { decisionTone, postJson } from './api.js'

function Procurement() {
  const [form, setForm] = useState({ vendor: 'Kingston Data Labs', amount: 120000, category: 'data', description: '' })
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setBusy(true); setError(''); setResult(null)
    try { setResult(await postJson('/api/procurement/triage', { ...form, amount: Number(form.amount) })) }
    catch (err) { setError(err.message) }
    finally { setBusy(false) }
  }
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  return (
    <section>
      <h2>Purchase request triage agent</h2>
      <form onSubmit={submit} className="grid">
        <label>Vendor<input value={form.vendor} onChange={set('vendor')} required /></label>
        <label>Amount (CAD)<input type="number" min="1" value={form.amount} onChange={set('amount')} required /></label>
        <label>Category
          <select value={form.category} onChange={set('category')}>
            {['goods', 'services', 'saas', 'data'].map((c) => <option key={c}>{c}</option>)}
          </select>
        </label>
        <label className="wide">Description<textarea value={form.description} onChange={set('description')} /></label>
        <button disabled={busy}>{busy ? 'Running agent…' : 'Run triage'}</button>
      </form>
      {error && <p className="error">{error}</p>}
      {result && (
        <div className="card">
          <p className={`decision ${decisionTone(result.decision)}`}>{result.decision}</p>
          <p>{result.summary}{result.degraded && ' (fallback mode)'}</p>
          <h3>Agent trace</h3>
          <ol>{result.trace.filter((t) => t.step === 'tool').map((t) => (
            <li key={t.tool}><b>{t.tool}</b>: <code>{JSON.stringify(t.output)}</code></li>
          ))}</ol>
        </div>
      )}
    </section>
  )
}

function HrCopilot() {
  const [question, setQuestion] = useState('How many vacation days do new employees get?')
  const [answer, setAnswer] = useState(null)
  const [error, setError] = useState('')

  async function ask(e) {
    e.preventDefault()
    setError(''); setAnswer(null)
    try { setAnswer(await postJson('/api/hr/ask', { question })) }
    catch (err) { setError(err.message) }
  }

  return (
    <section>
      <h2>HR policy copilot</h2>
      <form onSubmit={ask} className="row">
        <input value={question} onChange={(e) => setQuestion(e.target.value)} />
        <button>Ask</button>
      </form>
      {error && <p className="error">{error}</p>}
      {answer && (
        <div className="card">
          <p>{answer.answer}</p>
          <p className="muted">Sources: {answer.citations.join(', ') || 'none'}</p>
          {answer.redacted.length > 0 && <p className="muted">Personal data removed before sending: {answer.redacted.join(', ')}</p>}
        </div>
      )}
    </section>
  )
}

export default function App() {
  const [tab, setTab] = useState('procurement')
  return (
    <main>
      <header>
        <h1>Ocho Rios AI Workbench</h1>
        <nav>
          <button className={tab === 'procurement' ? 'on' : ''} onClick={() => setTab('procurement')}>Procurement</button>
          <button className={tab === 'hr' ? 'on' : ''} onClick={() => setTab('hr')}>HR</button>
          <a href="/legal/">Legal (Angular)</a>
          <a href="/docs">API docs</a>
        </nav>
      </header>
      {tab === 'procurement' ? <Procurement /> : <HrCopilot />}
    </main>
  )
}
