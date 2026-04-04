import fs from 'node:fs'
import path from 'node:path'

const PROJECT_ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../')
const DATA_DIR = path.join(PROJECT_ROOT, 'data', 'generated')
const SAMPLE_DIR = path.join(PROJECT_ROOT, 'data-sample', 'generated')

export function resolveDataPath(filename: string): string {
  const personalPath = path.join(DATA_DIR, filename)
  if (fs.existsSync(personalPath)) {
    return personalPath
  }
  return path.join(SAMPLE_DIR, filename)
}

export function isDemo(): boolean {
  return !fs.existsSync(path.join(DATA_DIR, 'cc_transactions.csv'))
}
