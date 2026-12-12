import { getBookingStatus } from '../utils/eventStatus'
import { formatDateTime, formatPrice } from '../utils/format'

const CATEGORY_STYLES = {
  concert: 'bg-pink-500/15 text-pink-300',
  conference: 'bg-sky-500/15 text-sky-300',
  sports: 'bg-emerald-500/15 text-emerald-300',
  theatre: 'bg-amber-500/15 text-amber-300',
}

export default function EventCard({ event, onBook }) {
  const { canBook, label } = getBookingStatus(event)

  return (
    <article className="flex flex-col justify-between rounded-2xl border border-slate-800 bg-slate-900/60 p-5 shadow-lg transition hover:border-indigo-500/50">
      <div className="space-y-3">
        <span className={`inline-block rounded-full px-3 py-1 text-xs font-semibold capitalize ${CATEGORY_STYLES[event.category] || 'bg-slate-700 text-slate-200'}`}>
          {event.category}
        </span>
        <h2 className="text-xl font-bold text-white">{event.name}</h2>
        <p className="text-sm text-slate-400">📍 {event.venue}</p>
        <p className="text-sm text-slate-400">🗓️ {formatDateTime(event.date_time)}</p>
        <p className="text-xs text-slate-500">Event code: {event.event_code}</p>
      </div>

      <div className="mt-5 flex items-end justify-between gap-3">
        <div>
          <p className="text-2xl font-bold text-white">{formatPrice(event.ticket_price)}</p>
          <p className="text-xs text-slate-400">
            {event.seats_available > 0 ? `${event.seats_available} seats left` : 'No seats left'}
          </p>
        </div>
        <button
          onClick={() => onBook(event)}
          disabled={!canBook}
          className="rounded-lg bg-indigo-600 px-5 py-2 font-semibold text-white transition hover:bg-indigo-500 disabled:cursor-not-allowed disabled:bg-slate-700 disabled:text-slate-400"
        >
          {label}
        </button>
      </div>
    </article>
  )
}