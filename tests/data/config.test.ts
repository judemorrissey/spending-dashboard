import { describe, it, expect } from 'vitest'
import {
  DEFAULT_EXCLUDED_CATEGORIES,
  isExcludedCategory,
  normalizeCategory,
} from '@/data/config'

describe('normalizeCategory', () => {
  it('converts regular dash to en-dash', () => {
    expect(normalizeCategory('Electronics - Gadgets')).toBe('Electronics \u2013 Gadgets')
  })

  it('preserves existing en-dashes', () => {
    expect(normalizeCategory('Electronics \u2013 Gadgets')).toBe('Electronics \u2013 Gadgets')
  })

  it('handles categories without dashes', () => {
    expect(normalizeCategory('Groceries')).toBe('Groceries')
  })
})

describe('isExcludedCategory', () => {
  it('excludes Gift Cards by default', () => {
    expect(isExcludedCategory('Gift Cards')).toBe(true)
  })

  it('does not exclude regular categories', () => {
    expect(isExcludedCategory('Groceries')).toBe(false)
  })
})

describe('DEFAULT_EXCLUDED_CATEGORIES', () => {
  it('contains Gift Cards', () => {
    expect(DEFAULT_EXCLUDED_CATEGORIES).toContain('Gift Cards')
  })
})
