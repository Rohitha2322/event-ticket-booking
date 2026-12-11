// The API stores dates in UTC but sends them without a "Z".
// Without this, the browser would read them as local time (5.5 hours off in India).
const HAS_TIMEZONE = /(Z|[+-]\d{2}:\d{2})$/

export function parseApiDate(value) {
  return new Date(HAS_TIMEZONE.test(value) ? value : `${value}Z`)
}

export function hasStarted(dateTime) {
  return parseApiDate(dateTime) <= new Date()
}

export function getBookingStatus(event) {
  if (hasStarted(event.date_time)) return { canBook: false, label: 'Event started' }
  if (event.seats_available <= 0) return { canBook: false, label: 'Sold out' }
  return { canBook: true, label: 'Book' }
}

export function canCancelBooking(booking) {
  return booking.status === 'confirmed' && !hasStarted(booking.event.date_time)
}