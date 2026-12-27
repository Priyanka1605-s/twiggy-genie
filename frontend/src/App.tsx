import { useCallback, useState } from 'react'
import AuthPage from './pages/AuthPage'
import Dashboard from './pages/Dashboard'

export default function App() {
  const [authenticated, setAuthenticated] = useState(
    Boolean(localStorage.getItem('twiggy_token'))
  )

  const logout = useCallback(() => {
    localStorage.removeItem('twiggy_token')
    setAuthenticated(false)
  }, [])

  if (!authenticated) {
    return <AuthPage onLogin={() => setAuthenticated(true)} />
  }

  return <Dashboard onLogout={logout} />
}
