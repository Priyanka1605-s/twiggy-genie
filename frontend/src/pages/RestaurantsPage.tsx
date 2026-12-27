import { useEffect, useState } from 'react'
import { Utensils, Search, Star, Clock, Plus, ArrowLeft } from 'lucide-react'
import { restaurantAPI, cartAPI } from '../services/api'

interface Dish {
  id: string
  name: string
  price: number
  veg_type: string
  rating: number
  eta_minutes: number | null
  allergens: string[]
  jain_friendly: boolean
}

interface Restaurant {
  id: string
  name: string
  cuisine: string
  rating: number
  city: string
  matching_dishes: Dish[]
}

interface Props {
  refreshCart: () => Promise<void>
  busy: boolean
}

export default function RestaurantsPage({ refreshCart, busy }: Props) {
  const [restaurants, setRestaurants] = useState<Restaurant[]>([])
  const [selected, setSelected] = useState<Restaurant | null>(null)
  const [dishes, setDishes] = useState<Dish[]>([])
  const [query, setQuery] = useState('')
  const [maxPrice, setMaxPrice] = useState('')
  const [cuisine, setCuisine] = useState('')
  const [loading, setLoading] = useState(false)
  const [adding, setAdding] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function searchRestaurants() {
    setLoading(true)
    setError('')
    setMessage('')
    setSelected(null)

    try {
      const params: Record<string, string | number> = {
        limit: 20,
      }

      if (query.trim()) params.query = query.trim()
      if (cuisine.trim()) params.cuisine = cuisine.trim()
      if (Number(maxPrice) > 0) params.max_price = Number(maxPrice)

      const response = await restaurantAPI.search(params)
      setRestaurants(response.data.restaurants || [])
    } catch {
      setError('Unable to load restaurants. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void searchRestaurants()
  }, [])

  async function openMenu(restaurant: Restaurant) {
    setLoading(true)
    setError('')
    setMessage('')

    try {
      const response = await restaurantAPI.menu(restaurant.id)
      setDishes(response.data.dishes || [])
      setSelected(restaurant)
    } catch {
      setError('Unable to load this menu.')
    } finally {
      setLoading(false)
    }
  }

  async function addDish(dish: Dish) {
    setAdding(dish.id)
    setError('')
    setMessage('')

    try {
      await cartAPI.add(dish.id, 1)
      await refreshCart()
      setMessage(`${dish.name} added to your cart.`)
    } catch (err: any) {
      const detail = err.response?.data?.detail
      setError(typeof detail === 'string'
        ? detail
        : 'Unable to add this dish. Check your cart before retrying.')
    } finally {
      setAdding('')
    }
  }

  function renderDish(dish: Dish) {
    return (
      <article className="dish-card" key={dish.id}>
        <div className="dish-info">
          <span className={`diet-label ${dish.veg_type}`}>
            {dish.veg_type === 'veg' ? 'VEG' :
             dish.veg_type === 'egg' ? 'EGG' : 'NON-VEG'}
          </span>

          <h4>{dish.name}</h4>
          <strong>INR {dish.price}</strong>

          <div className="restaurant-meta">
            <Star size={14} /> {dish.rating}
            <Clock size={14} />
            {dish.eta_minutes !== null
              ? `${dish.eta_minutes} min`
              : 'ETA unavailable'}
          </div>

          {dish.jain_friendly && <small>Jain friendly</small>}

          <small>
            Dataset allergens: {dish.allergens?.length
              ? dish.allergens.join(', ')
              : 'None listed'}
          </small>
        </div>

        <button
          className="add-dish-btn"
          disabled={busy || !!adding}
          onClick={() => void addDish(dish)}
        >
          <Plus size={16} />
          {adding === dish.id ? 'Adding...' : 'Add'}
        </button>
      </article>
    )
  }

  return (
    <section className="feature-panel">
      <div className="feature-heading">
        <Utensils size={26} />
        <div>
          <h2>Explore Restaurants</h2>
          <p>Discover food matching your saved preferences.</p>
        </div>
      </div>

      {error && <div className="profile-error">{error}</div>}
      {message && <div className="profile-success">{message}</div>}

      {!selected && (
        <form
          className="restaurant-filters"
          onSubmit={e => {
            e.preventDefault()
            void searchRestaurants()
          }}
        >
          <input
            placeholder="Search dish or restaurant"
            value={query}
            onChange={e => setQuery(e.target.value)}
          />

          <input
            placeholder="Cuisine"
            value={cuisine}
            onChange={e => setCuisine(e.target.value)}
          />

          <input
            type="number"
            min="1"
            placeholder="Max price (INR)"
            value={maxPrice}
            onChange={e => setMaxPrice(e.target.value)}
          />

          <button disabled={loading} className="profile-save">
            <Search size={17} /> Search
          </button>
        </form>
      )}

      {loading && <p className="feature-loading">Loading...</p>}

      {!loading && !selected && (
        <div className="restaurant-list">
          <p className="result-count">
            {restaurants.length} matching restaurants
          </p>

          {restaurants.map(restaurant => (
            <article className="restaurant-card" key={restaurant.id}>
              <div className="restaurant-card-header">
                <div>
                  <h3>{restaurant.name}</h3>
                  <p>{restaurant.cuisine} | {restaurant.city}</p>
                </div>

                <span className="rating-pill">
                  <Star size={14} /> {restaurant.rating}
                </span>
              </div>

              {restaurant.matching_dishes.slice(0, 3).map(renderDish)}

              <button
                className="menu-btn"
                onClick={() => void openMenu(restaurant)}
              >
                View full menu
              </button>
            </article>
          ))}

          {!restaurants.length && (
            <p>No matching restaurants. Try different filters.</p>
          )}
        </div>
      )}

      {!loading && selected && (
        <div className="restaurant-list">
          <button className="menu-btn" onClick={() => setSelected(null)}>
            <ArrowLeft size={16} /> Back to restaurants
          </button>

          <h3>{selected.name}</h3>
          <p>{selected.cuisine}</p>

          {dishes.map(renderDish)}

          {!dishes.length && (
            <p>No dishes match your saved preferences.</p>
          )}
        </div>
      )}
    </section>
  )
}
