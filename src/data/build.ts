import type {
  Transaction,
  DashboardData,
  AnnualData,
  CategoryData,
  TopMerchant,
  LargeTransaction,
} from './types'

function round2(v: number): number {
  return Math.round(v * 100) / 100
}

export function buildDashboardData(
  transactions: Transaction[],
  topMerchants: TopMerchant[],
  largeTxns: LargeTransaction[],
): DashboardData {
  const yearSet = new Set(transactions.map((t) => t.stmtYear))
  const years = [...yearSet].sort()

  const allCats = new Set<string>()
  const byYear: Record<number, { total: number; count: number; months: Record<number, number> }> = {}
  const byCatYear: Record<string, Record<number, number>> = {}

  years.forEach((y) => {
    byYear[y] = { total: 0, count: 0, months: {} }
  })

  transactions.forEach((t) => {
    allCats.add(t.category)
  })

  allCats.forEach((c) => {
    byCatYear[c] = {}
    years.forEach((y) => {
      byCatYear[c][y] = 0
    })
  })

  transactions.forEach((t) => {
    byYear[t.stmtYear].total += t.amount
    byYear[t.stmtYear].count += 1
    byYear[t.stmtYear].months[t.stmtMonth] =
      (byYear[t.stmtYear].months[t.stmtMonth] || 0) + t.amount
    byCatYear[t.category][t.stmtYear] += t.amount
  })

  const catTotals: Record<string, number> = {}
  allCats.forEach((c) => {
    catTotals[c] = Object.values(byCatYear[c]).reduce((a, b) => a + b, 0)
  })

  const catsOrdered = [...allCats].sort((a, b) => catTotals[b] - catTotals[a])
  const grandTotal = Object.values(byYear).reduce((a, b) => a + b.total, 0)
  const totalTxns = Object.values(byYear).reduce((a, b) => a + b.count, 0)

  const annual: Record<string, AnnualData> = {}
  years.forEach((y) => {
    annual[String(y)] = {
      total: round2(byYear[y].total),
      count: byYear[y].count,
      months: Object.fromEntries(
        Object.entries(byYear[y].months).map(([m, v]) => [Number(m), round2(v)]),
      ),
    }
  })

  const categories: CategoryData[] = catsOrdered.map((cat) => ({
    name: cat,
    total: round2(catTotals[cat]),
    count: transactions.filter((t) => t.category === cat).length,
    byYear: Object.fromEntries(
      years.map((y) => [String(y), round2(byCatYear[cat][y] || 0)]),
    ),
  }))

  const monthCount = new Set(
    transactions.map((t) => `${t.stmtYear}-${t.stmtMonth}`),
  ).size

  const lastYear = years[years.length - 1]
  const lastMonth = Math.max(
    ...transactions.filter((t) => t.stmtYear === lastYear).map((t) => t.stmtMonth),
  )

  const monthlyTotals: Record<string, number> = {}
  transactions.forEach((t) => {
    const key = `${t.stmtYear}-${t.stmtMonth}`
    monthlyTotals[key] = (monthlyTotals[key] || 0) + t.amount
  })
  const monthlyMax = Math.max(...Object.values(monthlyTotals))

  return {
    grandTotal: round2(grandTotal),
    totalTxns,
    years,
    annual,
    categories,
    topMerchants: topMerchants,
    largeTxns: largeTxns,
    monthlyMax: round2(monthlyMax),
    monthCount,
    isPartialYear: (year: number) => {
      if (year !== lastYear) return false
      return lastMonth < 12
    },
  }
}
