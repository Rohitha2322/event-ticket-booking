import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'
import BookingModal from '../components/BookingModal'
import EventCard from '../components/EventCard'

const EMPTY_FILTERS = {
  name: '',
  venue: '',
  category: '',
  dateFrom: '',
  dateTo: '',
  minPrice: '',
  maxPrice: '',
}

const inputClass =
  'w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none'

// Turns the form values into the query parameters the API expects.
function toSearchParams(filters) {
  return {
    name: filters.name,
    venue: filters.venue,
    category: filters.category,
    date_from: filters.dateFrom ? `${filters.dateFrom}T00:00:00` : '',
    date_to: filters.dateTo ? `${filters.dateTo}T23:59:59` : '',
    min_price: filters.minPrice,
    max_price: filters.maxPrice,
  }
}

export default function EventsPage() {
  const [events, setEvents] = useState([])
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [selectedEvent, setSelectedEvent] = useState(null)

  const loadEvents = useCallback(async (activeFilters) => {
    setLoading(true)
    setError('')
    try {
      const hasFilters = Object.values(activeFilters).some((value) => value !== '')
      const data = hasFilters
        ? await api.searchEvents(toSearchParams(activeFilters))
        : await api.listEvents()
      setEvents(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadEvents(EMPTY_FILTERS)
  }, [loadEvents])

  // The success message disappears by itself after a few seconds.
  useEffect(() => {
    if (!message) return undefined
    const timer = setTimeout(() => setMessage(''), 4000)
    return () => clearTimeout(timer)
  }, [message])

  const update = (field) => (e) => setFilters({ ...filters, [field]: e.target.value })

  function handleSearch(e) {
    e.preventDefault()
    loadEvents(filters)
  }

  function handleReset() {
    setFilters(EMPTY_FILTERS)
    loadEvents(EMPTY_FILTERS)
  }

  function handleBooked(successMessage) {
    setSelectedEvent(null)
    setMessage(successMessage)
    loadEvents(filters) // refresh so the seats left are up to date
  }

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">Upcoming events</h1>
        <p className="mt-1 text-slate-400">Find something you love and grab your tickets.</p>
      </div>

      <form
        onSubmit={handleSearch}
        className="grid gap-3 rounded-2xl border border-slate-800 bg-slate-900/60 p-4 sm:grid-cols-2 lg:grid-cols-4"
      >
        <input className={inputClass} placeholder="Search by name" value={filters.name} onChange={update('name')} aria-label="Event name" />
        <input className={inputClass} placeholder="Venue" value={filters.venue} onChange={update('venue')} aria-label="Venue" />
        <select className={inputClass} value={filters.category} onChange={update('category')} aria-label="Category">
          <option value="">All categories</option>
          <option value="concert">Concert</option>
          <option value="conference">Conference</option>
          <option value="sports">Sports</option>
          <option value="theatre">Theatre</option>
        </select>
        <div className="flex gap-2">
          <input className={inputClass} type="number" min="0" placeholder="Min ₹" value={filters.minPrice} onChange={update('minPrice')} aria-label="Minimum price" />
          <input className={inputClass} type="number" min="0" placeholder="Max ₹" value={filters.maxPrice} onChange={update('maxPrice')} aria-label="Maximum price" />
        </div>
        <label className="text-xs text-slate-400">
          From date
          <input className={`${inputClass} mt-1`} type="date" value={filters.dateFrom} onChange={update('dateFrom')} />
        </label>
        <label className="text-xs text-slate-400">
          To date
          <input className={`${inputClass} mt-1`} type="date" value={filters.dateTo} onChange={update('dateTo')} />
        </label>
        <div className="flex items-end gap-2 sm:col-span-2">
          <button className="flex-1 rounded-lg bg-indigo-600 px-4 py-2 font-semibold text-white hover:bg-indigo-500">
            Search
          </button>
          <button
            type="button"
            onClick={handleReset}
            className="rounded-lg border border-slate-700 px-4 py-2 text-slate-300 hover:bg-slate-800"
          >
            Reset
          </button>
        </div>
      </form>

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
        <p className="text-slate-400">Loading events…</p>
      ) : events.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-700 p-10 text-center text-slate-400">
          No upcoming events match your search.
        </div>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((event) => (
            <EventCard key={event.id} event={event} onBook={setSelectedEvent} />
          ))}
        </div>
      )}

      {selectedEvent && (
        <BookingModal
          event={selectedEvent}
          onClose={() => setSelectedEvent(null)}
          onBooked={handleBooked}
        />
      )}
    </section>
  )
}