import fs from 'node:fs'
import type { AmazonData, AmazonOrder } from './types'
import { resolveDataPath } from './resolve'

type RawMonthly = { stmt: string; total: number; txns: number; cats: Record<string, number> }

type RawAmazonJSON = {
  all_monthly: RawMonthly[]
  chase_monthly: RawMonthly[]
  // sample data schema
  top20?: { p: string; cat: string; amt: number; qty: number }[]
  grand_total?: number
  orders?: { id: string; date: string; p: string; cat: string; qty: number; amt: number; card: string }[]
  // personal data schema
  top20_products?: { name: string; total: number; count: number; cat: string }[]
  grand_total_all_cards?: number
  total_orders?: number
}

export function parseAmazonData(json: string): AmazonData {
  const raw: RawAmazonJSON = JSON.parse(json)

  const grandTotal = raw.grand_total ?? raw.grand_total_all_cards ?? 0

  const top20 = raw.top20
    ? raw.top20
    : (raw.top20_products ?? []).map((p) => ({ p: p.name, cat: p.cat, amt: p.total, qty: p.count }))

  const orders = (raw.orders ?? []).map((o): AmazonOrder => ({
    id: o.id,
    date: o.date,
    product: o.p,
    category: o.cat,
    qty: o.qty,
    amount: o.amt,
    card: o.card,
  }))

  return {
    allMonthly: raw.all_monthly,
    chaseMonthly: raw.chase_monthly,
    top20,
    grandTotal,
    orders,
  }
}

export function loadAmazonData(): AmazonData {
  const filePath = resolveDataPath('amazon_dashboard_data_v3.json')
  const json = fs.readFileSync(filePath, 'utf-8')
  return parseAmazonData(json)
}
