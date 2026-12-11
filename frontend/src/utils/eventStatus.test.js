import { describe, expect, test } from 'vitest'
import { getBookingStatus, canCancelBooking, parseApiDate } from './eventStatus'

const inOneDay = () => new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString()
const oneDayAgo = () => new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString()

describe('parseApiDate', () => {
  test('treats dates without a timezone as UTC (the API stores UTC)', () => {
    const date = parseApiDate('2027-01-01T10:00:00')
    expect(date.toISOString()).toBe('2027-01-01T10:00:00.000Z')
  })

  test('keeps dates that already have a timezone', () => {
    const date = parseApiDate('2027-01-01T10:00:00+05:30')
    expect(date.toISOString()).toBe('2027-01-01T04:30:00.000Z')
  })
})

describe('getBookingStatus', () => {
  test('an upcoming event with seats can be booked', () => {
    const status = getBookingStatus({ seats_available: 10, date_time: inOneDay() })
    expect(status).toEqual({ canBook: true, label: 'Book' })
  })

  test('a sold out event cannot be booked', () => {
    const status = getBookingStatus({ seats_available: 0, date_time: inOneDay() })
    expect(status).toEqual({ canBook: false, label: 'Sold out' })
  })

  test('an event that already started cannot be booked', () => {
    const status = getBookingStatus({ seats_available: 10, date_time: oneDayAgo() })
    expect(status).toEqual({ canBook: false, label: 'Event started' })
  })
})

describe('canCancelBooking', () => {
  test('a confirmed booking for an upcoming event can be cancelled', () => {
    const booking = { status: 'confirmed', event: { date_time: inOneDay() } }
    expect(canCancelBooking(booking)).toBe(true)
  })

  test('a cancelled booking cannot be cancelled again', () => {
    const booking = { status: 'cancelled', event: { date_time: inOneDay() } }
    expect(canCancelBooking(booking)).toBe(false)
  })

  test('a booking for an event that started cannot be cancelled', () => {
    const booking = { status: 'confirmed', event: { date_time: oneDayAgo() } }
    expect(canCancelBooking(booking)).toBe(false)
  })
})