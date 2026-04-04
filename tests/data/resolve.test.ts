import { describe, it, expect, vi, beforeEach } from 'vitest'
import fs from 'node:fs'
import { resolveDataPath, isDemo } from '@/data/resolve'

vi.mock('node:fs')

describe('resolveDataPath', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('returns personal data path when file exists', () => {
    vi.spyOn(fs, 'existsSync').mockImplementation((path) =>
      String(path).includes('data/generated/'),
    )

    const result = resolveDataPath('cc_transactions.csv')
    expect(result).toContain('data/generated/cc_transactions.csv')
  })

  it('falls back to sample data when personal data is missing', () => {
    vi.spyOn(fs, 'existsSync').mockReturnValue(false)

    const result = resolveDataPath('cc_transactions.csv')
    expect(result).toContain('data-sample/generated/cc_transactions.csv')
  })
})

describe('isDemo', () => {
  it('returns false when personal data exists', () => {
    vi.spyOn(fs, 'existsSync').mockReturnValue(true)

    expect(isDemo()).toBe(false)
  })

  it('returns true when personal data is missing', () => {
    vi.spyOn(fs, 'existsSync').mockReturnValue(false)

    expect(isDemo()).toBe(true)
  })
})
