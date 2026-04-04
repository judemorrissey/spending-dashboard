import { describe, it, expect } from 'vitest'
import { parseStatements } from '@/data/statements'

const SAMPLE_CSV = `date,stmt_year,stmt_month,category,desc,amount,order_id
2024/07/05,2024,7,Groceries,GREENLEAF MARKET ANYTOWN CA,42.87,
2024/07/10,2024,7,Amazon,AMZN Mktp US*DEMO12345 Amzn.com/bill WA,89.99,111-0000001-0000001
2024/08/02,2024,8,Groceries,GREENLEAF MARKET ANYTOWN CA,51.34,`

describe('parseStatements', () => {
  it('parses CSV into Transaction array', () => {
    const txns = parseStatements(SAMPLE_CSV)
    expect(txns).toHaveLength(3)
  })

  it('maps fields correctly', () => {
    const txns = parseStatements(SAMPLE_CSV)
    const first = txns[0]
    expect(first.date).toBe('2024/07/05')
    expect(first.stmtYear).toBe(2024)
    expect(first.stmtMonth).toBe(7)
    expect(first.category).toBe('Groceries')
    expect(first.desc).toBe('GREENLEAF MARKET ANYTOWN CA')
    expect(first.amount).toBe(42.87)
    expect(first.orderId).toBeUndefined()
    expect(first.source).toBe('chase')
  })

  it('parses order_id when present', () => {
    const txns = parseStatements(SAMPLE_CSV)
    expect(txns[1].orderId).toBe('111-0000001-0000001')
  })

  it('handles amounts as numbers', () => {
    const txns = parseStatements(SAMPLE_CSV)
    expect(typeof txns[0].amount).toBe('number')
  })
})
