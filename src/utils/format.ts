export function fmt(v: number): string {
  return '$' + v.toLocaleString('en-US', {
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  })
}

export function fmt2(v: number): string {
  return '$' + v.toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
}

export function fmtK(v: number): string {
  if (v >= 1000) {
    return '$' + (v / 1000).toFixed(1) + 'k'
  }
  return fmt(v)
}
