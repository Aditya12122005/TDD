import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { ArrowRight, ArrowUpRight, CalendarDays, Check, ChevronDown, DollarSign, MapPin, Search, ShieldCheck, Sparkles, Ticket, Users, X } from 'lucide-react'
import { api, getErrorMessage } from './api'
import { useAuth } from './AuthContext'
import { useToast } from './ToastContext'
import { EmptyState, Loading } from './components'
import { dateTime, money } from './utils'

function EventCard({ event }) {
  const date = new Date(event.start_datetime)
  return <Link className="event-card" to={`/events/${event.id}`}>
    <div className="event-art"><div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" /><span className="art-kicker">{event.city}</span><span className="art-date"><b>{date.toLocaleDateString('en-IN', { day: '2-digit' })}</b><small>{date.toLocaleDateString('en-IN', { month: 'short' }).toUpperCase()}</small></span><div className="art-symbol">✳</div></div>
    <div className="event-card-body"><div className="event-card-meta"><span><MapPin size={14} />{event.venue}</span><span>{event.available_seats} spots left</span></div><h3>{event.title}</h3><p>{event.description || 'An unforgettable night is waiting for you.'}</p><div className="event-card-bottom"><strong>{money(event.ticket_price)} <small>/ person</small></strong><span className="circle-arrow"><ArrowRight size={17} /></span></div></div>
  </Link>
}

function EventGrid({ events }) {
  if (!events.length) return <EmptyState icon={CalendarDays} title="Nothing on the calendar yet" body="Try another search or check back soon for new events." />
  return <div className="event-grid">{events.map((event) => <EventCard key={event.id} event={event} />)}</div>
}

export function HomePage() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [failed, setFailed] = useState(false)
  const [request, setRequest] = useState(0)
  const [query, setQuery] = useState('')
  useEffect(() => {
    let active = true
    api.get('/api/events/', { params: { page_size: 3 } })
      .then(({ data }) => { if (active) { setEvents(data.items); setFailed(false) } })
      .catch(() => { if (active) setFailed(true) })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [request])
  function discover(event) { event.preventDefault(); window.location.href = `/events?q=${encodeURIComponent(query)}` }
  return <>
    <section className="hero-panel"><div className="hero-copy"><div className="eyebrow"><Sparkles size={14} /> REAL MOMENTS, LIVE</div><h1>Make a night<br />of <em>something.</em></h1><p>Discover the shows, sounds, and gatherings that turn an ordinary day into a story worth telling.</p><form className="hero-search" onSubmit={discover}><Search size={19} /><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Artist, event, or venue" aria-label="Search events" /><button className="button button-dark" type="submit">Explore events <ArrowRight size={16} /></button></form><div className="hero-trust"><span className="avatar-stack"><i>J</i><i>M</i><i>A</i></span><span><b>12k+</b> nights made memorable</span><span className="trust-divider" /><span className="stars">★★★★★</span><span>4.9 attendee rating</span></div></div><div className="hero-visual"><div className="hero-sun" /><div className="hero-poster"><div className="poster-top">UP NEXT · LIVE MUSIC</div><div className="poster-lines">GOOD<br />VIBES<br /><span>ONLY</span></div><div className="poster-bottom"><span>YOUR NEXT GREAT NIGHT</span><span>01 / 26</span></div></div><div className="floating-note"><span className="note-icon"><CalendarDays size={17} /></span><span><b>Live this week</b><small>Good plans start here</small></span><ArrowUpRight size={16} /></div><div className="decor-star">✳</div></div><div className="hero-vertical">FIND YOUR PEOPLE · FEEL THE MOMENT</div></section>
    <section className="section-block"><div className="section-heading"><div><div className="eyebrow eyebrow-muted">CURATED FOR YOU</div><h2>Worth going out for<span className="brand-dot">.</span></h2></div><Link className="text-link" to="/events">Explore all events <ArrowRight size={16} /></Link></div>{loading ? <Loading label="Finding your next night out…" /> : failed ? <EmptyState icon={CalendarDays} title="Events couldn't load" body="The event service isn't responding. Please try again." action={<button className="button button-dark" onClick={() => { setLoading(true); setRequest((value) => value + 1) }}>Try again</button>} /> : <EventGrid events={events} />}</section>
    <section className="feature-strip"><div><span className="feature-icon"><ShieldCheck /></span><h3>Plans you can trust</h3><p>Secure checkout and instant booking confirmation.</p></div><div><span className="feature-icon"><Sparkles /></span><h3>Picked with care</h3><p>Good events, in the places you love.</p></div><div><span className="feature-icon"><Ticket /></span><h3>Easy from here</h3><p>Keep every ticket together in one place.</p></div></section>
    <section className="cta-banner"><div><div className="eyebrow">YOUR NEXT STORY STARTS HERE</div><h2>There's a seat with your name on it.</h2></div><Link className="button button-light" to="/events">Find your event <ArrowRight size={17} /></Link><div className="cta-stamp">✳</div></section>
  </>
}

export function EventsPage() {
  const [params, setParams] = useSearchParams()
  const [q, setQ] = useState(params.get('q') || '')
  const [city, setCity] = useState(params.get('city') || '')
  const [events, setEvents] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(true)
  const [failed, setFailed] = useState(false)
  const [request, setRequest] = useState(0)
  useEffect(() => {
    api.get('/api/events/search', { params: { q: params.get('q') || undefined, city: params.get('city') || undefined, page, page_size: 9 } })
      .then(({ data }) => { setEvents(data.items); setTotal(data.total); setFailed(false) })
      .catch(() => { setEvents([]); setTotal(0); setFailed(true) })
      .finally(() => setLoading(false))
  }, [params, page, request])
  function search(e) { e.preventDefault(); setLoading(true); setPage(1); setParams({ ...(q ? { q } : {}), ...(city ? { city } : {}) }) }
  return <section className="listing-page"><div className="listing-head"><div className="eyebrow eyebrow-muted">YOUR CITY, YOUR SCENE</div><h1>Find your <em>next thing.</em></h1><p>Little plans. Big nights. Find something that feels like you.</p></div><form className="filter-bar" onSubmit={search}><label><Search size={17} /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Event, artist, or venue" /></label><label><MapPin size={17} /><input value={city} onChange={(e) => setCity(e.target.value)} placeholder="City" /></label><button className="button button-dark">Search events <ArrowRight size={16} /></button></form><div className="results-row"><strong>{total} {total === 1 ? 'event' : 'events'} to explore</strong><span>Sorted by date <ChevronDown size={15} /></span></div>{loading ? <Loading /> : failed ? <EmptyState icon={CalendarDays} title="Events couldn't load" body="The event service isn't responding. Please try again." action={<button className="button button-dark" onClick={() => { setLoading(true); setRequest((value) => value + 1) }}>Try again</button>} /> : <EventGrid events={events} />}{total > 9 && <div className="pagination"><button className="button button-quiet" disabled={page === 1} onClick={() => setPage(page - 1)}>Previous</button><span>Page {page} of {Math.ceil(total / 9)}</span><button className="button button-quiet" disabled={page >= Math.ceil(total / 9)} onClick={() => setPage(page + 1)}>Next</button></div>}</section>
}

export function EventDetailPage() {
  const { id } = useParams()
  const { user } = useAuth()
  const notify = useToast()
  const navigate = useNavigate()
  const [event, setEvent] = useState(null)
  const [quantity, setQuantity] = useState(1)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  useEffect(() => { api.get(`/api/events/${id}`).then(({ data }) => setEvent(data)).catch((e) => notify(getErrorMessage(e), 'error')).finally(() => setLoading(false)) }, [id, notify])
  async function book() {
    if (!user) return navigate('/login')
    setSaving(true)
    try { const { data } = await api.post('/api/bookings/', { event_id: event.id, quantity }); notify('Your tickets are confirmed.'); navigate(`/bookings/${data.id}`) }
    catch (e) { notify(getErrorMessage(e), 'error') }
    finally { setSaving(false) }
  }
  if (loading) return <Loading />
  if (!event) return <EmptyState title="We couldn't find that event" body="It may have ended or been removed." action={<Link className="button button-dark" to="/events">Browse events</Link>} />
  return <section className="detail-page"><Link className="back-link" to="/events">← Back to events</Link><div className="detail-layout"><div className="detail-main"><div className="detail-art"><div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" /><span className="eyebrow">{event.city} · LIVE EVENT</span><div className="detail-art-title">{event.title}</div><div className="art-symbol">✳</div></div><div className="detail-title-row"><div><div className="eyebrow eyebrow-muted">THE NIGHT IS YOURS</div><h1>{event.title}</h1></div><span className="status-pill"><span /> On sale now</span></div><p className="detail-description">{event.description || 'Get ready for a memorable evening. Gather your people and come experience it live.'}</p><div className="detail-facts"><div><CalendarDays /><span><small>DATE & TIME</small><b>{dateTime(event.start_datetime)}</b></span></div><div><MapPin /><span><small>VENUE</small><b>{event.venue}, {event.city}</b></span></div><div><Ticket /><span><small>AVAILABILITY</small><b>{event.available_seats} seats remaining</b></span></div></div></div><aside className="booking-card"><div className="eyebrow eyebrow-muted">MAKE IT A NIGHT</div><div className="booking-price">{money(event.ticket_price)} <small>/ ticket</small></div><div className="booking-date"><CalendarDays size={17} /> {new Date(event.start_datetime).toLocaleDateString('en-IN', { weekday: 'long', month: 'long', day: 'numeric' })}</div><label className="field-label" htmlFor="quantity">Tickets</label><div className="quantity-control"><button onClick={() => setQuantity(Math.max(1, quantity - 1))} aria-label="Remove one ticket">−</button><span>{quantity}</span><button onClick={() => setQuantity(Math.min(10, event.available_seats, quantity + 1))} aria-label="Add one ticket">+</button></div><div className="price-total"><span>Total</span><strong>{money(event.ticket_price * quantity)}</strong></div><button className="button button-dark button-wide" onClick={book} disabled={saving || event.available_seats < 1}>{saving ? 'Booking…' : user ? 'Reserve tickets' : 'Sign in to reserve'} <ArrowRight size={17} /></button><p className="secure-note"><ShieldCheck size={14} /> Secure checkout · No hidden fees</p></aside></div></section>
}

export function LoginPage() {
  const [form, setForm] = useState({ email: '', password: '' })
  const [saving, setSaving] = useState(false)
  const { login } = useAuth()
  const navigate = useNavigate()
  const notify = useToast()
  async function submit(e) { e.preventDefault(); setSaving(true); try { const user = await login(form); navigate(user.role === 'admin' ? '/admin' : '/dashboard') } catch (error) { notify(getErrorMessage(error), 'error') } finally { setSaving(false) } }
  return <AuthFrame eyebrow="WELCOME BACK" title={<>The good nights<br />start <em>here.</em></>} subtitle="Sign in to pick up where you left off."><form className="auth-form" onSubmit={submit}><Field label="Email address" type="email" autoComplete="email" value={form.email} onChange={(email) => setForm({ ...form, email })} required /><Field label="Password" type="password" autoComplete="current-password" value={form.password} onChange={(password) => setForm({ ...form, password })} required /><button className="button button-dark button-wide" disabled={saving}>{saving ? 'Signing in…' : 'Sign in'} <ArrowRight size={16} /></button><p className="form-foot">New to Eventide? <Link to="/register">Create an account</Link></p></form></AuthFrame>
}

export function RegisterPage() {
  const [form, setForm] = useState({ full_name: '', email: '', password: '' })
  const [saving, setSaving] = useState(false)
  const { register, login } = useAuth()
  const navigate = useNavigate()
  const notify = useToast()
  async function submit(e) { e.preventDefault(); if (form.password.length < 8) return notify('Use at least 8 characters for your password.', 'error'); setSaving(true); try { await register(form); const user = await login({ email: form.email, password: form.password }); navigate(user.role === 'admin' ? '/admin' : '/dashboard') } catch (error) { notify(getErrorMessage(error), 'error') } finally { setSaving(false) } }
  return <AuthFrame eyebrow="A BETTER KIND OF PLAN" title={<>Find your<br /><em>people.</em></>} subtitle="Create an account and make more of your free time."><form className="auth-form" onSubmit={submit}><Field label="Full name" autoComplete="name" value={form.full_name} onChange={(full_name) => setForm({ ...form, full_name })} minLength={2} required /><Field label="Email address" type="email" autoComplete="email" value={form.email} onChange={(email) => setForm({ ...form, email })} required /><Field label="Password" type="password" autoComplete="new-password" value={form.password} onChange={(password) => setForm({ ...form, password })} minLength={8} required /><small className="field-hint">At least 8 characters</small><button className="button button-dark button-wide" disabled={saving}>{saving ? 'Creating your account…' : 'Create account'} <ArrowRight size={16} /></button><p className="form-foot">Already have an account? <Link to="/login">Sign in</Link></p></form></AuthFrame>
}

function Field({ label, onChange, ...props }) { return <label className="form-field"><span>{label}</span><input {...props} onChange={(e) => onChange(e.target.value)} /></label> }

function AuthFrame({ eyebrow, title, subtitle, children }) { return <section className="auth-layout"><div className="auth-copy"><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{subtitle}</p><div className="auth-decoration">✳</div></div><div className="auth-card"><div className="eyebrow eyebrow-muted">YOUR EVENTIDE ACCOUNT</div>{children}</div></section> }

export function DashboardPage() {
  const { user } = useAuth()
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  useEffect(() => { api.get('/api/bookings/my-bookings').then(({ data }) => setBookings(data)).catch(() => {}).finally(() => setLoading(false)) }, [])
  const tickets = useMemo(() => bookings.filter((b) => b.status === 'confirmed').reduce((sum, b) => sum + b.quantity, 0), [bookings])
  return <section className="dashboard-page"><div className="dashboard-welcome"><div><div className="eyebrow eyebrow-muted">YOUR EVENTIDE</div><h1>Hey, {user?.full_name?.split(' ')[0]} <span>✳</span></h1><p>Your next great night is closer than you think.</p></div><Link className="button button-dark" to="/events">Discover events <ArrowRight size={16} /></Link></div><div className="stat-grid"><StatCard icon={Ticket} label="UPCOMING TICKETS" value={tickets} hint="Ready when you are" /><StatCard icon={CalendarDays} label="TOTAL BOOKINGS" value={bookings.length} hint="Every memory starts somewhere" /><StatCard icon={Sparkles} label="MEMORIES MADE" value={bookings.filter((b) => b.status === 'confirmed').length} hint="Here's to the next one" /></div><div className="section-heading compact-heading"><div><div className="eyebrow eyebrow-muted">KEEP THE GOOD TIMES GOING</div><h2>Your recent tickets</h2></div><Link className="text-link" to="/my-bookings">All bookings <ArrowRight size={15} /></Link></div>{loading ? <Loading /> : bookings.length ? <div className="booking-list">{bookings.slice(0, 3).map((booking) => <BookingRow key={booking.id} booking={booking} />)}</div> : <EmptyState icon={Ticket} title="Your ticket wallet is waiting" body="Book your first event and it will show up here." action={<Link className="button button-dark" to="/events">Find an event</Link>} />}</section>
}

export function MyBookingsPage() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  useEffect(() => { api.get('/api/bookings/my-bookings').then(({ data }) => setBookings(data)).catch(() => {}).finally(() => setLoading(false)) }, [])
  return <section className="dashboard-page"><div className="listing-head left-head"><div className="eyebrow eyebrow-muted">YOUR TICKET WALLET</div><h1>My <em>bookings.</em></h1><p>All your plans, together in one place.</p></div>{loading ? <Loading /> : bookings.length ? <div className="booking-list">{bookings.map((booking) => <BookingRow key={booking.id} booking={booking} />)}</div> : <EmptyState icon={Ticket} title="No bookings yet" body="A good night out is only a few clicks away." action={<Link className="button button-dark" to="/events">Explore events</Link>} />}</section>
}

function BookingRow({ booking }) { return <Link className="booking-row" to={`/bookings/${booking.id}`}><div className="booking-date-badge"><CalendarDays size={18} /><span>#{String(booking.id).padStart(4, '0')}</span></div><div className="booking-row-main"><strong>Booking {booking.booking_reference}</strong><span>{booking.quantity} {booking.quantity === 1 ? 'ticket' : 'tickets'} · {money(booking.total_price)}</span></div><span className={`booking-status status-${booking.status}`}>{booking.status}</span><span className="circle-arrow"><ArrowRight size={16} /></span></Link> }

export function BookingDetailPage() {
  const { id } = useParams()
  const [booking, setBooking] = useState(null)
  const [event, setEvent] = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const notify = useToast()
  const refresh = useCallback(() => api.get(`/api/bookings/${id}`).then(async ({ data }) => { setBooking(data); const result = await api.get(`/api/events/${data.event_id}`).catch(() => null); setEvent(result?.data || null) }).catch((e) => notify(getErrorMessage(e), 'error')).finally(() => setLoading(false)), [id, notify])
  useEffect(() => { refresh() }, [refresh])
  async function cancel() { setSaving(true); try { await api.delete(`/api/bookings/${id}`); notify('Booking cancelled and seats returned.'); await refresh() } catch (e) { notify(getErrorMessage(e), 'error') } finally { setSaving(false) } }
  if (loading) return <Loading />
  if (!booking) return <EmptyState title="Booking not found" body="This ticket may have moved or been removed." action={<Link className="button button-dark" to="/my-bookings">Back to your tickets</Link>} />
  return <section className="receipt-wrap"><Link className="back-link" to="/my-bookings">← Back to your tickets</Link><div className="receipt-card"><div className="receipt-success"><span><Check size={22} /></span><div><div className="eyebrow eyebrow-muted">{booking.status === 'confirmed' ? 'YOU’RE ALL SET' : 'BOOKING CANCELLED'}</div><h1>{booking.status === 'confirmed' ? 'It’s going to be a good one.' : 'Your tickets are cancelled.'}</h1></div></div><div className="receipt-ticket"><div className="receipt-ticket-main"><div className="eyebrow eyebrow-muted">BOOKING REFERENCE</div><strong>{booking.booking_reference}</strong><div className="receipt-event">{event?.title || `Event #${booking.event_id}`}</div><div className="receipt-facts"><span><Ticket size={16} /> {booking.quantity} {booking.quantity === 1 ? 'ticket' : 'tickets'}</span><span><DollarSign size={16} /> {money(booking.total_price)} paid</span>{event && <span><CalendarDays size={16} /> {dateTime(event.start_datetime)}</span>}</div></div><div className="receipt-perforation"><span /></div><div className="receipt-qr">EV<br /><small>ADMIT<br />{booking.quantity}</small></div></div><div className="receipt-actions"><Link className="button button-dark" to="/events">Discover more events <ArrowRight size={16} /></Link>{booking.status === 'confirmed' && event && new Date(event.start_datetime) > new Date() && <button className="button button-quiet danger-button" onClick={cancel} disabled={saving}>{saving ? 'Cancelling…' : 'Cancel booking'} <X size={15} /></button>}</div></div></section>
}

function StatCard({ icon: Icon, label, value, hint, change }) { return <div className="stat-card"><div className="stat-card-top"><span className="stat-icon"><Icon size={19} /></span>{change && <span className="stat-change"><ArrowUpRight size={14} />{change}</span>}</div><div className="stat-label">{label}</div><strong>{value}</strong><small>{hint}</small></div> }

export function AdminDashboardPage() {
  const [events, setEvents] = useState([])
  const [bookings, setBookings] = useState([])
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)
  const notify = useToast()
  const load = useCallback(() => Promise.all([api.get('/api/events/manage'), api.get('/api/bookings/'), api.get('/api/analytics/overview')]).then(([e, b, a]) => { setEvents(e.data.items); setBookings(b.data); setAnalytics(a.data) }).catch((error) => notify(getErrorMessage(error), 'error')).finally(() => setLoading(false)), [notify])
  useEffect(() => { load() }, [load])
  async function remove(id) { if (!window.confirm('Delete this event? Events with active bookings cannot be removed.')) return; try { await api.delete(`/api/events/${id}`); notify('Event deleted.'); load() } catch (e) { notify(getErrorMessage(e), 'error') } }
  async function addSeats(event) { const value = window.prompt(`How many seats should be added to ${event.title}?`); const seats = Number(value); if (!Number.isInteger(seats) || seats < 1) return; try { await api.post(`/api/events/${event.id}/seats`, { seats }); notify('Seats added.'); load() } catch (e) { notify(getErrorMessage(e), 'error') } }
  if (loading) return <Loading />
  return <section className="dashboard-page"><div className="dashboard-welcome"><div><div className="eyebrow eyebrow-muted">THE CONTROL ROOM</div><h1>Admin <em>overview.</em></h1><p>Here’s what’s happening across your events.</p></div><Link className="button button-dark" to="/admin/events/new">＋ Create event</Link></div><div className="stat-grid admin-stats"><StatCard icon={Users} label="TOTAL USERS" value={analytics?.total_users ?? '—'} hint="Registered attendees" change={analytics?.user_growth || null} /><StatCard icon={CalendarDays} label="TOTAL EVENTS" value={analytics?.total_events ?? events.length} hint="Published and upcoming" /><StatCard icon={Ticket} label="TICKETS SOLD" value={analytics?.tickets_sold ?? bookings.filter((b) => b.status === 'confirmed').reduce((n, b) => n + b.quantity, 0)} hint="Confirmed bookings" change={analytics?.booking_growth || null} /><StatCard icon={DollarSign} label="GROSS REVENUE" value={analytics ? money(analytics.revenue) : '—'} hint="From confirmed sales" /></div><div className="section-heading compact-heading"><div><div className="eyebrow eyebrow-muted">WHAT’S COMING UP</div><h2>Event management</h2></div><Link className="text-link" to="/admin/bookings">Manage bookings <ArrowRight size={15} /></Link></div>{events.length ? <div className="admin-event-list">{events.map((event) => <div className="admin-event-row" key={event.id}><div className="admin-event-date"><b>{new Date(event.start_datetime).toLocaleDateString('en-IN', { day: '2-digit' })}</b><span>{new Date(event.start_datetime).toLocaleDateString('en-IN', { month: 'short' })}</span></div><div className="admin-event-info"><strong>{event.title}</strong><span>{event.city} · {dateTime(event.start_datetime)}</span></div><span className="admin-seat-count">{event.available_seats} / {event.total_seats} seats</span><button className="button button-quiet button-small" onClick={() => addSeats(event)}>+ seats</button><Link className="button button-quiet button-small" to={`/admin/events/${event.id}/edit`}>Edit</Link><button className="icon-button danger-icon" onClick={() => remove(event.id)} aria-label={`Delete ${event.title}`}><X size={17} /></button></div>)}</div> : <EmptyState icon={CalendarDays} title="Your events start here" body="Create your first event and it will show up here." action={<Link className="button button-dark" to="/admin/events/new">Create event</Link>} />}<AnalyticsPanel analytics={analytics} /></section>
}

function AnalyticsPanel({ analytics }) { if (!analytics) return null; return <div className="analytics-grid"><div className="analytics-card"><div className="section-heading"><div><div className="eyebrow eyebrow-muted">MOST LOVED</div><h3>Popular events</h3></div><ArrowUpRight size={17} /></div>{analytics.popular_events?.length ? analytics.popular_events.slice(0, 5).map((item, index) => <div className="analytics-row" key={item.event_id}><span className="rank">0{index + 1}</span><strong>{item.title}</strong><span>{item.tickets_sold} sold</span></div>) : <p className="muted-copy">No ticket sales yet.</p>}</div><div className="analytics-card"><div className="section-heading"><div><div className="eyebrow eyebrow-muted">SALES PULSE</div><h3>Recent trends</h3></div><ArrowUpRight size={17} /></div>{analytics.booking_trends?.length ? <div className="trend-bars">{analytics.booking_trends.map((item) => <div key={item.date}><span style={{ height: `${Math.max(8, item.bookings * 12)}px` }} /><small>{new Date(item.date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })}</small></div>)}</div> : <p className="muted-copy">Booking activity will appear here.</p>}</div></div> }

const emptyEvent = { title: '', description: '', venue: '', city: '', start_datetime: '', end_datetime: '', booking_start_datetime: '', booking_end_datetime: '', ticket_price: '', total_seats: '' }
const datetimeLocal = (value) => {
  if (!value) return ''
  const local = new Date(new Date(value).getTime() - new Date(value).getTimezoneOffset() * 60_000)
  return local.toISOString().slice(0, 16)
}

export function EventFormPage({ edit = false }) {
  const { id } = useParams()
  const [form, setForm] = useState(emptyEvent)
  const [loading, setLoading] = useState(edit)
  const [saving, setSaving] = useState(false)
  const notify = useToast()
  const navigate = useNavigate()
  useEffect(() => { if (edit) api.get(`/api/events/manage/${id}`).then(({ data }) => setForm({ ...data, start_datetime: datetimeLocal(data.start_datetime), end_datetime: datetimeLocal(data.end_datetime), booking_start_datetime: datetimeLocal(data.booking_start_datetime), booking_end_datetime: datetimeLocal(data.booking_end_datetime) })).catch((e) => notify(getErrorMessage(e), 'error')).finally(() => setLoading(false)) }, [edit, id, notify])
  function change(field, value) { setForm((current) => ({ ...current, [field]: value })) }
  async function submit(e) { e.preventDefault(); setSaving(true); const payload = { ...form, ticket_price: Number(form.ticket_price), total_seats: Number(form.total_seats) }; for (const key of ['start_datetime', 'end_datetime', 'booking_start_datetime', 'booking_end_datetime']) payload[key] = new Date(form[key]).toISOString(); try { if (edit) await api.put(`/api/events/${id}`, payload); else await api.post('/api/events/', payload); notify(edit ? 'Event updated.' : 'Event created.'); navigate('/admin') } catch (error) { notify(getErrorMessage(error), 'error') } finally { setSaving(false) } }
  if (loading) return <Loading />
  return <section className="form-page"><Link className="back-link" to="/admin">← Back to dashboard</Link><div className="form-page-heading"><div className="eyebrow eyebrow-muted">EVENT MANAGER</div><h1>{edit ? 'Shape the details.' : <>Make it <em>happen.</em></>}</h1><p>{edit ? 'Keep the details up to date for your guests.' : 'The best nights start with a little planning.'}</p></div><form className="event-form" onSubmit={submit}><div className="form-section-title"><span>01</span><div><h2>The essentials</h2><p>Set the scene for your attendees.</p></div></div><Field label="Event title" value={form.title} onChange={(v) => change('title', v)} minLength={3} required /><label className="form-field"><span>Description</span><textarea value={form.description} onChange={(e) => change('description', e.target.value)} rows={4} placeholder="What makes this event special?" /></label><div className="form-grid"><Field label="Venue" value={form.venue} onChange={(v) => change('venue', v)} required /><Field label="City" value={form.city} onChange={(v) => change('city', v)} required /></div><div className="form-section-title"><span>02</span><div><h2>When it happens</h2><p>Give your guests a date to look forward to.</p></div></div><div className="form-grid"><Field label="Starts" type="datetime-local" value={form.start_datetime} onChange={(v) => change('start_datetime', v)} required /><Field label="Ends" type="datetime-local" value={form.end_datetime} onChange={(v) => change('end_datetime', v)} required /></div><div className="form-grid"><Field label="Bookings open" type="datetime-local" value={form.booking_start_datetime} onChange={(v) => change('booking_start_datetime', v)} required /><Field label="Bookings close" type="datetime-local" value={form.booking_end_datetime} onChange={(v) => change('booking_end_datetime', v)} required /></div><div className="form-section-title"><span>03</span><div><h2>Tickets & availability</h2><p>Be clear about what it costs and how many can come.</p></div></div><div className="form-grid"><Field label="Ticket price (₹)" type="number" min="0" step="0.01" value={form.ticket_price} onChange={(v) => change('ticket_price', v)} required /><Field label="Total seats" type="number" min="1" value={form.total_seats} onChange={(v) => change('total_seats', v)} required /></div>{edit && <label className="form-field"><span>Event status</span><select value={form.status || 'scheduled'} onChange={(e) => change('status', e.target.value)}><option value="scheduled">Scheduled</option><option value="cancelled">Cancelled</option><option value="completed">Completed</option></select></label>}<div className="form-submit-row"><Link className="button button-quiet" to="/admin">Cancel</Link><button className="button button-dark" disabled={saving}>{saving ? 'Saving…' : edit ? 'Save changes' : 'Publish event'} <ArrowRight size={16} /></button></div></form></section>
}

export function AdminBookingsPage() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const notify = useToast()
  useEffect(() => { api.get('/api/bookings/').then(({ data }) => setBookings(data)).catch((e) => notify(getErrorMessage(e), 'error')).finally(() => setLoading(false)) }, [notify])
  return <section className="dashboard-page"><div className="listing-head left-head"><div className="eyebrow eyebrow-muted">ATTENDEE OVERVIEW</div><h1>Booking <em>management.</em></h1><p>Every confirmed ticket, all in one view.</p></div>{loading ? <Loading /> : bookings.length ? <div className="booking-list">{bookings.map((booking) => <Link className="booking-row" to={`/bookings/${booking.id}`} key={booking.id}><div className="booking-date-badge"><Ticket size={18} /><span>#{String(booking.id).padStart(4, '0')}</span></div><div className="booking-row-main"><strong>{booking.booking_reference}</strong><span>Attendee #{booking.user_id} · Event #{booking.event_id} · {booking.quantity} tickets · {money(booking.total_price)}</span></div><span className={`booking-status status-${booking.status}`}>{booking.status}</span><ArrowRight size={16} /></Link>)}</div> : <EmptyState icon={Ticket} title="No tickets sold yet" body="New bookings will appear here." />}</section>
}

export function NotFoundPage() { return <div className="not-found"><div className="eyebrow eyebrow-muted">404 · WRONG TURN</div><div className="not-found-number">4<span>✳</span>4</div><h1>This isn't the event you're looking for.</h1><p>Let's get you back to the good stuff.</p><Link className="button button-dark" to="/">Back to Eventide <ArrowRight size={16} /></Link></div> }
