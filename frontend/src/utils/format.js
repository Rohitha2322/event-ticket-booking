import { parseApiDate } from './eventStatus'

// Shows an event date in the user's local time, e.g. "Sat, 20 Dec 2026, 6:30 pm"
export function formatDateTime(value) {
  return parseApiDate(value).toLocaleString('en-IN', {
    weekday: 'short',
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  })
}

// Shows money in rupees, e.g. "₹1,499"
export function formatPrice(amount) {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  }).format(amount)
}