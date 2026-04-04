import fs from 'node:fs'
import type { AmazonData, AmazonOrder } from './types'
import { resolveDataPath } from './resolve'

type RawAmazonJSON = {
  all_monthly: { stmt: string; total: number; txns: number; cats: Record<string, number> }[]
  chase_monthly: { stmt: string; total: number; txns: number; cats: Record<string, number> }[]
  top20: { p: string; cat: string; amt: number; qty: number }[]
  grand_total: number
  orders: { id: string; date: string; p: string; cat: string; qty: number; amt: number; card: string }[]
}

export function parseAmazonData(json: string): AmazonData {
  const raw: RawAmazonJSON = JSON.parse(json)

  return {
    allMonthly: raw.all_monthly,
    chaseMonthly: raw.chase_monthly,
    top20: raw.top20,
    grandTotal: raw.grand_total,
    orders: raw.orders.map((o): AmazonOrder => ({
      id: o.id,
      date: o.date,
      product: o.p,
      category: o.cat,
      qty: o.qty,
      amount: o.amt,
      card: o.card,
    })),
  }
}

export function loadAmazonData(): AmazonData {
  const filePath = resolveDataPath('amazon_dashboard_data_v3.json')
  const json = fs.readFileSync(filePath, 'utf-8')
  return parseAmazonData(json)
}
