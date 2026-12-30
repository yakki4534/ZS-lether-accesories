const whole = new Intl.NumberFormat('en-GB', { style: 'currency', currency: 'GBP', maximumFractionDigits: 0 })
const exact = new Intl.NumberFormat('en-GB', { style: 'currency', currency: 'GBP' })

/** Formats pence as pounds: 4900 -> £49, 4950 -> £49.50 */
export const formatPence = (pence: number): string => (pence % 100 === 0 ? whole : exact).format(pence / 100)
