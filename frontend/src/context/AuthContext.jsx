import { createContext, useContext, useState } from 'react'
import { api, tokenStorage } from '../api/client'

const AuthContext = createContext(null)
const EMAIL_KEY = 'email'

function readTokenPayload(token) {
  try {
    const base64 = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    const payload = JSON.parse(atob(base64))
    return payload.exp * 1000 > Date.now() ? payload : null
  } catch {
    return null
  }
}

function loadSavedUser() {
  const token = tokenStorage.get()
  const payload = token && readTokenPayload(token)
  if (!payload) {
    tokenStorage.clear()
    return null
  }
  return { role: payload.role, email: localStorage.getItem(EMAIL_KEY) }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(loadSavedUser)

  async function login(email, password) {
    const { access_token } = await api.login({ email, password })
    tokenStorage.set(access_token)
    localStorage.setItem(EMAIL_KEY, email)
    setUser({ role: readTokenPayload(access_token).role, email })
  }

  async function register(name, email, password) {
    await api.register({ name, email, password })
    await login(email, password)
  }

  function logout() {
    tokenStorage.clear()
    localStorage.removeItem(EMAIL_KEY)
    setUser(null)
  }

  const value = { user, isAdmin: user?.role === 'admin', login, register, logout }
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  return useContext(AuthContext)
}