/* eslint-disable react-refresh/only-export-components */
import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { api } from './api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(() => Boolean(localStorage.getItem('event_booking_token')))

  useEffect(() => {
    if (!localStorage.getItem('event_booking_token')) {
      return
    }
    api.get('/api/auth/me')
      .then(({ data }) => setUser(data))
      .catch(() => localStorage.removeItem('event_booking_token'))
      .finally(() => setLoading(false))
  }, [])

  const value = useMemo(() => ({
    user,
    loading,
    async login(credentials) {
      const { data } = await api.post('/api/auth/login', credentials)
      localStorage.setItem('event_booking_token', data.access_token)
      try {
        const profile = await api.get('/api/auth/me')
        setUser(profile.data)
        return profile.data
      } catch (error) {
        localStorage.removeItem('event_booking_token')
        throw error
      }
    },
    async register(details) {
      await api.post('/api/auth/register', details)
    },
    logout() {
      localStorage.removeItem('event_booking_token')
      setUser(null)
    },
  }), [user, loading])

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  return useContext(AuthContext)
}
