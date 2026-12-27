import OrdersPage from './OrdersPage'
import RestaurantsPage from './RestaurantsPage'
import ProfilePage from './ProfilePage'
import { useCallback, useEffect, useState } from 'react'
import { ChefHat, Sparkles, Utensils, Package, UserRound, LogOut, MapPin } from 'lucide-react'
import { authAPI, cartAPI } from '../services/api'
import GenieChat from '../components/GenieChat'
import LiveCart from '../components/LiveCart'
import type { UserProfile, Cart } from '../types'

interface Props {
  onLogout: () => void
}

export default function Dashboard({ onLogout }: Props) {
  const [profile, setProfile] = useState<UserProfile | null>(null)
  const [cart, setCart] = useState<Cart | null>(null)
  const [busy, setBusy] = useState(false)
  const [reviewRequest, setReviewRequest] = useState(0)
  const [error, setError] = useState('')
  const [page, setPage] = useState('chat')

  const refreshCart = useCallback(async () => {
    const response = await cartAPI.view()
    setCart(response.data)
  }, [])

  useEffect(() => {
    async function load() {
      try {
        const response = await authAPI.me()
        setProfile(response.data)
        await refreshCart()
      } catch (err: any) {
        if (err.response?.status === 401) {
          onLogout()
        } else {
          setError('Unable to load your dashboard. Please refresh.')
        }
      }
    }

    void load()
  }, [refreshCart, onLogout])

  const navigation = [
    { id: 'chat', label: 'Genie Chat', icon: Sparkles },
    { id: 'restaurants', label: 'Restaurants', icon: Utensils },
    { id: 'orders', label: 'My Orders', icon: Package },
    { id: 'profile', label: 'My Profile', icon: UserRound },
  ]

  return (
    <div className="dashboard">
      <header className="topbar">
        <div className="brand"><ChefHat size={28} /> Twiggy Genie</div>
        <div className="topbar-user">
          <MapPin size={17} />
          <span>{profile?.city || 'Loading...'}</span>
          <div className="user-avatar">{profile?.name?.charAt(0) || 'U'}</div>
          <span>{profile?.name}</span>
        </div>
      </header>

      <div className="dashboard-body">
        <nav className="sidebar">
          <small>WORKSPACE</small>
          {navigation.map(item => (
            <button
              key={item.id}
              disabled={busy}
              className={`nav-btn ${page === item.id ? 'active' : ''}`}
              onClick={() => setPage(item.id)}
            >
              <item.icon size={20} />
              <span>{item.label}</span>
            </button>
          ))}

          <button disabled={busy} className="nav-btn logout-btn" onClick={onLogout}>
            <LogOut size={20} /> <span>Sign out</span>
          </button>
        </nav>

        <main className="dashboard-main">
          {error && <div className="error-box">{error}</div>}

          {profile && !profile.address && (
            <div className="address-warning">
              Delivery address is not set. Open My Profile to add your address before ordering.
            </div>
          )}

          <div style={{ display: page === 'chat' ? 'contents' : 'none' }}>
            <GenieChat
              refreshCart={refreshCart}
              reviewRequest={reviewRequest}
              busy={busy}
              setBusy={setBusy}
            />
          </div>

          {page === 'profile' && profile && (
            <ProfilePage
              profile={profile}
              onSaved={(updatedProfile) => {
                setProfile(updatedProfile)
                void refreshCart().catch(() => {
                  setError('Profile saved, but cart refresh failed.')
                })
              }}
            />
          )}

          {page === 'restaurants' && (
            <RestaurantsPage
              refreshCart={refreshCart}
              busy={busy}
            />
          )}

          {page === 'orders' && <OrdersPage />}
        </main>

        <LiveCart
          cart={cart}
          refresh={refreshCart}
          busy={busy}
          onReview={() => {
            setPage('chat')
            setReviewRequest(prev => prev + 1)
          }}
        />
      </div>
    </div>
  )
}



