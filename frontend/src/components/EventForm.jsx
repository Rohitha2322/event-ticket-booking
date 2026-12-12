import { useState } from 'react'
import { parseApiDate } from '../utils/eventStatus'
import FormField from './FormField'

const CATEGORIES = ['concert', 'conference', 'sports', 'theatre']

// <input type="datetime-local"> wants local time like "2026-12-20T18:30".
function toLocalInputValue(apiDate) {
  const date = parseApiDate(apiDate)
  const pad = (n) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`
}

function buildInitialValues(event) {
  if (!event) {
    return {
      event_code: '',
      name: '',
      venue: '',
      category: 'concert',
      date_time: '',
      ticket_price: '',
      seats_available: '',
    }
  }
  return {
    event_code: event.event_code,
    name: event.name,
    venue: event.venue,
    category: event.category,
    date_time: toLocalInputValue(event.date_time),
    ticket_price: String(event.ticket_price),
    seats_available: '',
  }
}

export default function EventForm({ event, onSubmit, onCancel, submitting }) {
  const isEditing = Boolean(event)
  const [values, setValues] = useState(() => buildInitialValues(event))

  const update = (field) => (e) => setValues({ ...values, [field]: e.target.value })

  function handleSubmit(e) {
    e.preventDefault()
    const payload = {
      event_code: values.event_code.trim(),
      name: values.name.trim(),
      venue: values.venue.trim(),
      category: values.category,
      // toISOString() converts the local time to UTC, which is what the API stores.
      date_time: new Date(values.date_time).toISOString(),
      ticket_price: Number(values.ticket_price),
    }
    // Seats of an existing event are changed with "Add seats", never overwritten here.
    if (!isEditing) payload.seats_available = Number(values.seats_available)
    onSubmit(payload)
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-4 rounded-2xl border border-slate-800 bg-slate-900/60 p-6"
    >
      <h2 className="text-xl font-bold text-white">{isEditing ? 'Edit event' : 'Add a new event'}</h2>

      <div className="grid gap-4 sm:grid-cols-2">
        <FormField label="Event code" required value={values.event_code} onChange={update('event_code')} placeholder="e.g. CONC-010" />
        <FormField label="Name" required value={values.name} onChange={update('name')} />
        <FormField label="Venue" required value={values.venue} onChange={update('venue')} />

        <label className="block">
          <span className="mb-1 block text-sm font-medium text-slate-300">Category</span>
          <select
            value={values.category}
            onChange={update('category')}
            className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 capitalize text-white focus:border-indigo-500 focus:outline-none"
          >
            {CATEGORIES.map((category) => (
              <option key={category} value={category}>{category}</option>
            ))}
          </select>
        </label>

        <FormField label="Date and time" type="datetime-local" required value={values.date_time} onChange={update('date_time')} />
        <FormField label="Ticket price (₹)" type="number" min="0" step="0.01" required value={values.ticket_price} onChange={update('ticket_price')} />
        {!isEditing && (
          <FormField label="Seats available" type="number" min="0" step="1" required value={values.seats_available} onChange={update('seats_available')} />
        )}
      </div>

      <div className="flex justify-end gap-3">
        {onCancel && (
          <button type="button" onClick={onCancel} className="rounded-lg border border-slate-700 px-4 py-2 text-slate-300 hover:bg-slate-800">
            Cancel
          </button>
        )}
        <button disabled={submitting} className="rounded-lg bg-indigo-600 px-5 py-2 font-semibold text-white hover:bg-indigo-500 disabled:opacity-50">
          {submitting ? 'Saving…' : isEditing ? 'Save changes' : 'Create event'}
        </button>
      </div>
    </form>
  )
}