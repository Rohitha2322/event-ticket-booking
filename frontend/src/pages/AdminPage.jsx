import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'
import EventForm from '../components/EventForm'
import { formatDateTime, formatPrice } from '../utils/format'

function EventRow({ event, onEdit, onDelete, onAddSeats }) {
  const [seats, setSeats] = useState('')

  async function handleAddSeats(e) {
    e.preventDefault()
    const added = await onAddSeats(event, Number(seats))
    if (added) setSeats('')
  }

  return (
    <article className="space-y-3 rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h3 className="text-lg font-bold text-white">{event.name}</h3>
          <p className="text-sm text-slate-400">
            {event.event_code} · {event.category} · 📍 {event.venue}
          </p>
          <p className="text-sm text-slate-400">🗓️ {formatDateTime(event.date_time)}</p>
          <p className="text-sm text-slate-300">
            {formatPrice(event.ticket_price)} · {event.seats_available} seats left
          </p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => onEdit(event)}
            className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-200 hover:bg-slate-800"
          >
            Edit
          </button>
          <button
            onClick={() => onDelete(event)}
            className="rounded-lg border border-red-500/50 px-3 py-2 text-sm text-red-300 hover:bg-red-500/10"
          >
            Delete
          </button>
        </div>
      </div>

      <form onSubmit={handleAddSeats} className="flex items-center gap-2">
        <input
          type="number"
          min="1"
          step="1"
          required
          value={seats}
          onChange={(e) => setSeats(e.target.value)}
          placeholder="Seats to add"
          aria-label={`Seats to add to ${event.name}`}
          className="w-36 rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white placeholder-slate-500 focus:border-indigo-500 focus:outline-none"
        />
        <button className="rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white hover:bg-emerald-500">
          Add seats
        </button>
      </form>
    </article>
  )
}

export default function AdminPage() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [editingEvent, setEditingEvent] = useState(null)
  const [saving, setSaving] = useState(false)
  const [formKey, setFormKey] = useState(0) // changing the key gives a fresh, empty form

  const loadEvents = useCallback(async () => {
    try {
      setEvents(await api.listEvents())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadEvents()
  }, [loadEvents])

  useEffect(() => {
    if (!message) return undefined
    const timer = setTimeout(() => setMessage(''), 4000)
    return () => clearTimeout(timer)
  }, [message])

  // Runs an admin action, then shows the result or the API's error message.
  async function perform(action, successMessage) {
    setError('')
    try {
      await action()
      setMessage(successMessage)
      await loadEvents()
      return true
    } catch (err) {
      setError(err.message)
      return false
    }
  }

  async function handleSave(payload) {
    setSaving(true)
    const isEditing = Boolean(editingEvent)
    const saved = await perform(
      () => (isEditing ? api.updateEvent(editingEvent.id, payload) : api.createEvent(payload)),
      isEditing ? 'Event updated.' : 'Event created.',
    )
    setSaving(false)
    if (saved) {
      setEditingEvent(null)
      setFormKey((key) => key + 1)
    }
  }

  function handleDelete(event) {
    if (!window.confirm(`Delete "${event.name}"? This cannot be undone.`)) return
    perform(() => api.deleteEvent(event.id), `"${event.name}" was deleted.`)
  }

  function handleAddSeats(event, seats) {
    return perform(
      () => api.addSeats(event.id, seats),
      `Added ${seats} seats to "${event.name}".`,
    )
  }

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-white">Admin</h1>
        <p className="mt-1 text-slate-400">Create, edit and remove events, and add seats.</p>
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

      <EventForm
        key={editingEvent ? `edit-${editingEvent.id}` : `new-${formKey}`}
        event={editingEvent}
        submitting={saving}
        onSubmit={handleSave}
        onCancel={editingEvent ? () => setEditingEvent(null) : undefined}
      />

      <h2 className="text-xl font-bold text-white">Upcoming events</h2>
      {loading ? (
        <p className="text-slate-400">Loading events…</p>
      ) : events.length === 0 ? (
        <div className="rounded-2xl border border-dashed border-slate-700 p-10 text-center text-slate-400">
          No upcoming events yet. Create the first one above.
        </div>
      ) : (
        <div className="space-y-4">
          {events.map((event) => (
            <EventRow
              key={event.id}
              event={event}
              onEdit={setEditingEvent}
              onDelete={handleDelete}
              onAddSeats={handleAddSeats}
            />
          ))}
        </div>
      )}
    </section>
  )
}