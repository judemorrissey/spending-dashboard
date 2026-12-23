import { describe, it, expect } from 'vitest'
import { buildDashboardData } from '@/data/build'
import type { Transaction, TopMerchant, LargeTransaction } from '@/data/types'

const TRANSACTIONS: Transaction[] = [
  { date: '2024/07/05', stmtYear: 2024, stmtMonth: 7, category: 'Groceries', desc: 'STORE A', amount: 42.87, source: 'chase' },
  { date: '2024/07/10', stmtYear: 2024, stmtMonth: 7, category: 'Amazon', desc: 'AMZN', amount: 89.99, orderId: '111-0000001', source: 'chase' },
  { date: '2024/08/02', stmtYear: 2024, stmtMonth: 8, category: 'Groceries', desc: 'STORE A', amount: 51.34, source: 'chase' },
  { date: '2025/01/03', stmtYear: 2025, stmtMonth: 1, category: 'Groceries', desc: 'STORE A', amount: 48.67, source: 'chase' },
  { date: '2025/01/10', stmtYear: 2025, stmtMonth: 1, category: 'Amazon', desc: 'AMZN', amount: 94.23, orderId: '111-0000002', source: 'chase' },
]

const TOP_MERCHANTS: TopMerchant[] = [
  { name: 'STORE A', total: 142.88, count: 3, cat: 'Groceries' },
]

const LARGE_TXNS: LargeTransaction[] = []

describe('buildDashboardData', () => {
  const data = buildDashboardData(TRANSACTIONS, TOP_MERCHANTS, LARGE_TXNS)

  it('calculates grand total', () => {
    expect(data.grandTotal).toBeCloseTo(327.10, 2)
  })

  it('counts total transactions', () => {
    expect(data.totalTxns).toBe(5)
  })

  it('identifies years', () => {
    expect(data.years).toEqual([2024, 2025])
  })

  it('computes annual totals', () => {
    expect(data.annual['2024'].total).toBeCloseTo(184.20, 2)
    expect(data.annual['2025'].total).toBeCloseTo(142.90, 2)
  })

  it('computes annual transaction counts', () => {
    expect(data.annual['2024'].count).toBe(3)
    expect(data.annual['2025'].count).toBe(2)
  })

  it('computes monthly breakdown within a year', () => {
    expect(data.annual['2024'].months[7]).toBeCloseTo(132.86, 2)
    expect(data.annual['2024'].months[8]).toBeCloseTo(51.34, 2)
  })

  it('orders categories by total descending', () => {
    expect(data.categories[0].name).toBe('Amazon')
    expect(data.categories[1].name).toBe('Groceries')
  })

  it('computes category totals', () => {
    const amazon = data.categories.find((c) => c.name === 'Amazon')!
    expect(amazon.total).toBeCloseTo(184.22, 2)
  })

  it('computes category by-year breakdown', () => {
    const groceries = data.categories.find((c) => c.name === 'Groceries')!
    expect(groceries.byYear['2024']).toBeCloseTo(94.21, 2)
    expect(groceries.byYear['2025']).toBeCloseTo(48.67, 2)
  })

  it('computes month count from distinct stmt periods', () => {
    expect(data.monthCount).toBe(3)
  })

  it('computes monthly max', () => {
    expect(data.monthlyMax).toBeCloseTo(142.90, 2)
  })

  it('detects partial year', () => {
    expect(data.isPartialYear(2025)).toBe(true)
    expect(data.isPartialYear(2024)).toBe(false)
  })

  it('passes through top merchants', () => {
    expect(data.topMerchants).toBe(TOP_MERCHANTS)
  })

  it('passes through large transactions', () => {
    expect(data.largeTxns).toBe(LARGE_TXNS)
  })
})
