import fs from 'node:fs'
import type { Transaction } from './types'
import { resolveDataPath } from './resolve'

export function parseStatements(csv: string): Transaction[] {
  const lines = csv.trim().split('\n')
  const headers = lines[0].split(',')

  return lines.slice(1).map((line) => {
    const values = line.split(',')
    const row: Record<string, string> = {}
    headers.forEach((h, i) => (row[h] = values[i]))

    return {
      date: row.date,
      stmtYear: parseInt(row.stmt_year, 10),
      stmtMonth: parseInt(row.stmt_month, 10),
      category: row.category,
      desc: row.desc,
      amount: parseFloat(row.amount),
      orderId: row.order_id || undefined,
      source: 'chase' as const,
    }
  })
}

export function loadStatements(): Transaction[] {
  const filePath = resolveDataPath('cc_transactions.csv')
  const csv = fs.readFileSync(filePath, 'utf-8')
  return parseStatements(csv)
}
