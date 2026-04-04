export type Transaction = {
  date: string
  stmtYear: number
  stmtMonth: number
  category: string
  desc: string
  amount: number
  orderId?: string
  source: 'chase' | 'amazon'
}

export type AmazonOrder = {
  id: string
  date: string
  product: string
  category: string
  qty: number
  amount: number
  card: string
}

export type AmazonMonthly = {
  stmt: string
  total: number
  txns: number
  cats: Record<string, number>
}

export type AmazonTop20 = {
  p: string
  cat: string
  amt: number
  qty: number
}

export type AmazonData = {
  allMonthly: AmazonMonthly[]
  chaseMonthly: AmazonMonthly[]
  top20: AmazonTop20[]
  grandTotal: number
  orders: AmazonOrder[]
}

export type AnnualData = {
  total: number
  count: number
  months: Record<number, number>
}

export type CategoryData = {
  name: string
  total: number
  count: number
  byYear: Record<string, number>
}

export type TopMerchant = {
  name: string
  total: number
  count: number
  cat: string
}

export type LargeTransaction = {
  date: string
  desc: string
  amount: number
  cat: string
}

export type DashboardData = {
  grandTotal: number
  totalTxns: number
  years: number[]
  annual: Record<string, AnnualData>
  categories: CategoryData[]
  topMerchants: TopMerchant[]
  largeTxns: LargeTransaction[]
  monthlyMax: number
  monthCount: number
  isPartialYear: (year: number) => boolean
}
