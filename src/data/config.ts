export const DEFAULT_EXCLUDED_CATEGORIES = ['Gift Cards']

export function normalizeCategory(cat: string): string {
  return cat.replace(/ - /g, ' \u2013 ')
}

export function isExcludedCategory(
  cat: string,
  excluded: string[] = DEFAULT_EXCLUDED_CATEGORIES,
): boolean {
  return excluded.includes(cat)
}
