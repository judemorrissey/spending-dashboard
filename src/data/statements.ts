import fs from 'node:fs'
import type { Transaction } from './types'
import { resolveDataPath } from './resolve'

function splitCsvLine(line: string): string[] {
  const values: string[] = []
  let value = ''
  let inQuotes = false

  for (let i = 0; i < line.length; i++) {
    const char = line[i]
    const isEscapedQuote = inQuotes && char === '"' && line[i + 1] === '"'

    if (isEscapedQuote) {
      value += '"'
      i++
    } else if (char === '"') {
      inQuotes = !inQuotes
    } else if (char === ',' && !inQuotes) {
      values.push(value)
      value = ''
    } else {
      value += char
    }
  }

  values.push(value)
  return values
}

export function parseStatements(csv: string): Transaction[] {
  const lines = csv.trim().split(/\r?\n/)
  const headers = splitCsvLine(lines[0])

  return lines.slice(1).map((line) => {
    const values = splitCsvLine(line)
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
