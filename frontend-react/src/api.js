export async function postJson(path, body) {
  const res = await fetch(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(data.detail ? JSON.stringify(data.detail) : `HTTP ${res.status}`)
  return data
}

export function decisionTone(decision = '') {
  if (decision.startsWith('HOLD')) return 'bad'
  if (decision.startsWith('ESCALATE') || decision.startsWith('MANUAL')) return 'warn'
  return 'good'
}
