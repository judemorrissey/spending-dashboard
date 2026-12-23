import { describe, it, expect } from 'vitest'
import { parseAmazonData } from '@/data/amazon'

const SAMPLE_JSON = JSON.stringify({
  all_monthly: [
    { stmt: '2024-07', total: 135.66, txns: 2, cats: { 'Electronics \u2013 Gadgets': 89.99, 'Home \u2013 Kitchen': 45.67 } },
  ],
  chase_monthly: [
    { stmt: '2024-07', total: 135.66, txns: 2, cats: { 'Electronics \u2013 Gadgets': 89.99, 'Home \u2013 Kitchen': 45.67 } },
  ],
  top20: [
    { p: 'Demo Speaker', cat: 'Electronics \u2013 Gadgets', amt: 89.99, qty: 1 },
  ],
  grand_total: 135.66,
  orders: [
    { id: '111-0000001-0000001', date: '2024-07-10', p: 'Demo Speaker', cat: 'Electronics \u2013 Gadgets', qty: 1, amt: 89.99, card: 'x0000' },
  ],
})

describe('parseAmazonData', () => {
  it('parses all_monthly', () => {
    const data = parseAmazonData(SAMPLE_JSON)
    expect(data.allMonthly).toHaveLength(1)
    expect(data.allMonthly[0].stmt).toBe('2024-07')
    expect(data.allMonthly[0].total).toBe(135.66)
  })

  it('parses chase_monthly', () => {
    const data = parseAmazonData(SAMPLE_JSON)
    expect(data.chaseMonthly).toHaveLength(1)
  })

  it('parses top20', () => {
    const data = parseAmazonData(SAMPLE_JSON)
    expect(data.top20).toHaveLength(1)
    expect(data.top20[0].p).toBe('Demo Speaker')
  })

  it('parses grand_total', () => {
    const data = parseAmazonData(SAMPLE_JSON)
    expect(data.grandTotal).toBe(135.66)
  })

  it('parses orders into AmazonOrder shape', () => {
    const data = parseAmazonData(SAMPLE_JSON)
    expect(data.orders).toHaveLength(1)
    const order = data.orders[0]
    expect(order.id).toBe('111-0000001-0000001')
    expect(order.product).toBe('Demo Speaker')
    expect(order.category).toBe('Electronics \u2013 Gadgets')
    expect(order.amount).toBe(89.99)
  })
})
