import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import { canCancelBooking } from '../utils/eventStatus'
import { formatDateTime, formatPrice } from '../utils/format'

const STATUS_STYLES = {
  confirmed: 'bg-emerald-500/15 text-emerald-300',
  cancelled: 'bg-red-500/15 text-red-300',
}

function BookingRow({ booking, onCancel, cancelling }) {
  const { event } = booking
  const cancellable = canCancelBooking(booking)

  return (
    <article className="flex flex-col gap-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:flex-row sm:items-center sm:justify-between">
      <div className="space-y-1">
        <div className="flex flex-wrap items-center gap-2">
          <h2 className="text-lg font-bold text-white">{event.name}</h2>
          <span className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${STATUS_STYLES[booking.status]}`}>
            {booking.status}
          </span>
        </div>
        <p className="text-sm text-slate-400">📍 {event.venue}</p>
        <p className="text-sm text-slate-400">🗓️ {formatDateTime(event.date_time)}</p>
        <p className="text-xs text-slate-500">Booked on {formatDateTime(booking.booked_at)}</p>
      </div>

      <div className="flex items-center justify-between gap-6 sm:justify-end">
        <div className="text-right">
          <p className="text-sm text-slate-400">
            {booking.tickets} ticket{booking.tickets > 1 ? 's' : ''}
          </p>
          <p className="text-xl font-bold text-white">{formatPrice(booking.total_price)}</p>
        </div>
        {cancellable && (
          <button
            onClick={() => onCancel(booking)}
            disabled={cancelling}
            className="rounded-lg border border-red-500/50 px-4 py-2 text-sm font-semibold text-red-300 hover:bg-red-500/10 disabled:opacity-50"
          >
            {cancelling ? 'Cancelling…' : 'Cancel'}
          </button>
        )}
      </div>
    </article>
  )
}

export default function MyBookingsPage() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [cancellingId, setCancellingId] = useState(null)

  const loadBookings = useCallback(async () => {
    setError('')
    try {
      setBookings(await api.myBookings())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadBookings()
  }, [loadBookings])

  useEffect(() => {
    if (!message) return undefined
    const timer = setTimeout(() => setMessage(''), 4000)
    return () => clearTimeout(timer)
  }, [message])

  async function handleCancel(booking) {
    const confirmed = window.confirm(
      `Cancel your booking for ${booking.event.name}? The tickets will be released.`,
    )
    if (!confirmed) return

    setError('')
    setCancellingId(booking.id)
    try {
      await api.cancelBooking(booking.id)
      setMessage(`Booking for ${booking.event.name} was cancelled.`)
      await loadBookings()
    } catch (err) {
      setError(err.message)
    } finally {
      setCancellingId(null)
    }
  }

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">My bookings</h1>
        <p className="mt-1 text-slate-400">Your tickets and their status.</p>
      </div>

      {message && (
        <p role="status" className="rounded-lg bg-emerald-500/10 px-4 py-3 text-emerald-300">
          ✅ {message}
        </p>
      )}
      {error && (
        <p role="alert" className="rounded-lg bg-red-500/10 px-4 py-3 text-red-300">
          {error}
        </p>
      )}

      {loading ? (
        <p className="text-slate-400">Loading your bookings…</p>
      ) : bookings.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-700 p-10 text-center text-slate-400">
          You have no bookings yet.{' '}
          <Link to="/" className="text-indigo-400 hover:underline">
            Browse events
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {bookings.map((booking) => (
            <BookingRow
              key={booking.id}
              booking={booking}
              onCancel={handleCancel}
              cancelling={cancellingId === booking.id}
            />
          ))}
        </div>
      )}
    </section>
  )
}