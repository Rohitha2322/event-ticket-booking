import { useState } from 'react'
import { api } from '../api/client'
import { formatDateTime, formatPrice } from '../utils/format'

export default function BookingModal({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState(1)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const isValid = Number.isInteger(tickets) && tickets >= 1 && tickets <= event.seats_available
  const total = isValid ? event.ticket_price * tickets : 0

  async function handleConfirm() {
    setError('')
    setLoading(true)
    try {
      await api.bookTickets(event.id, tickets)
      onBooked(`Booked ${tickets} ticket(s) for ${event.name}!`)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={`Book tickets for ${event.name}`}
      className="fixed inset-0 z-20 flex items-center justify-center bg-black/70 p-4"
    >
      <div className="w-full max-w-md space-y-5 rounded-2xl border border-slate-700 bg-slate-900 p-6 shadow-2xl">
        <div>
          <h2 className="text-xl font-bold text-white">{event.name}</h2>
          <p className="text-sm text-slate-400">📍 {event.venue}</p>
          <p className="text-sm text-slate-400">🗓️ {formatDateTime(event.date_time)}</p>
        </div>

        <div>
          <p className="mb-2 text-sm font-medium text-slate-300">
            How many tickets? <span className="text-slate-500">({event.seats_available} available)</span>
          </p>
          <div className="flex items-center gap-3">
            <button
              type="button"
              aria-label="Fewer tickets"
              onClick={() => setTickets(Math.max(1, (tickets || 1) - 1))}
              className="h-10 w-10 rounded-lg border border-slate-700 text-xl text-white hover:bg-slate-800"
            >
              −
            </button>
            <input
              type="number"
              min="1"
              max={event.seats_available}
              value={Number.isNaN(tickets) ? '' : tickets}
              onChange={(e) => setTickets(e.target.value === '' ? NaN : Number(e.target.value))}
              aria-label="Number of tickets"
              className="h-10 w-20 rounded-lg border border-slate-700 bg-slate-950 text-center text-white focus:border-indigo-500 focus:outline-none"
            />
            <button
              type="button"
              aria-label="More tickets"
              onClick={() => setTickets(Math.min(event.seats_available, (tickets || 0) + 1))}
              className="h-10 w-10 rounded-lg border border-slate-700 text-xl text-white hover:bg-slate-800"
            >
              +
            </button>
          </div>
          {!isValid && (
            <p className="mt-2 text-sm text-amber-300">
              Enter a whole number between 1 and {event.seats_available}.
            </p>
          )}
        </div>

        <div className="flex items-center justify-between rounded-lg bg-slate-800/60 px-4 py-3">
          <span className="text-slate-300">Total</span>
          <span className="text-xl font-bold text-white">{formatPrice(total)}</span>
        </div>

        {error && (
          <p role="alert" className="rounded-lg bg-red-500/10 px-3 py-2 text-sm text-red-300">
            {error}
          </p>
        )}

        <div className="flex justify-end gap-3">
          <button
            onClick={onClose}
            className="rounded-lg border border-slate-700 px-4 py-2 text-slate-300 hover:bg-slate-800"
          >
            Cancel
          </button>
          <button
            onClick={handleConfirm}
            disabled={!isValid || loading}
            className="rounded-lg bg-indigo-600 px-5 py-2 font-semibold text-white hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loading ? 'Booking…' : 'Confirm booking'}
          </button>
        </div>
      </div>
    </div>
  )
}