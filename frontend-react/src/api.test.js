import { describe, expect, it } from 'vitest'
import { decisionTone } from './api.js'

describe('decisionTone', () => {
  it('maps decisions to colours', () => {
    expect(decisionTone('HOLD - sanctions')).toBe('bad')
    expect(decisionTone('ESCALATE - high risk')).toBe('warn')
    expect(decisionTone('APPROVE ROUTE - send to manager')).toBe('good')
  })
})
