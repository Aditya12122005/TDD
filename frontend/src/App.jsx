import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './AuthContext'
import { ToastProvider } from './ToastContext'
import { Layout, ProtectedRoute } from './components'
import {
  AdminBookingsPage, AdminDashboardPage, BookingDetailPage, DashboardPage,
  EventDetailPage, EventFormPage, EventsPage, HomePage, LoginPage,
  MyBookingsPage, NotFoundPage, RegisterPage,
} from './pages'
import './App.css'

export default function App() {
  return <AuthProvider><ToastProvider><BrowserRouter>
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<HomePage />} />
        <Route path="events" element={<EventsPage />} />
        <Route path="events/:id" element={<EventDetailPage />} />
        <Route path="login" element={<LoginPage />} />
        <Route path="register" element={<RegisterPage />} />
        <Route element={<ProtectedRoute />}>
          <Route path="dashboard" element={<DashboardPage />} />
          <Route path="my-bookings" element={<MyBookingsPage />} />
          <Route path="bookings/:id" element={<BookingDetailPage />} />
          <Route element={<ProtectedRoute admin />}>
            <Route path="admin" element={<AdminDashboardPage />} />
            <Route path="admin/events/new" element={<EventFormPage />} />
            <Route path="admin/events/:id/edit" element={<EventFormPage edit />} />
            <Route path="admin/bookings" element={<AdminBookingsPage />} />
          </Route>
        </Route>
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  </BrowserRouter></ToastProvider></AuthProvider>
}
