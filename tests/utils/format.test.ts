import { describe, it, expect } from 'vitest'
import { fmt, fmt2, fmtK } from '@/utils/format'

describe('fmt', () => {
  it('formats whole dollar amounts with commas', () => {
    expect(fmt(1234)).toBe('$1,234')
  })

  it('rounds to nearest dollar', () => {
    expect(fmt(1234.56)).toBe('$1,235')
  })

  it('formats zero', () => {
    expect(fmt(0)).toBe('$0')
  })
})

describe('fmt2', () => {
  it('formats with two decimal places', () => {
    expect(fmt2(1234.5)).toBe('$1,234.50')
  })

  it('formats exact cents', () => {
    expect(fmt2(42.99)).toBe('$42.99')
  })
})

describe('fmtK', () => {
  it('formats thousands as k', () => {
    expect(fmtK(1500)).toBe('$1.5k')
  })

  it('formats values under 1000 as whole dollars', () => {
    expect(fmtK(750)).toBe('$750')
  })

  it('formats exact thousands', () => {
    expect(fmtK(2000)).toBe('$2.0k')
  })
})
