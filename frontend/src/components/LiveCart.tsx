import { ShoppingBag, Plus, Minus, Trash2, Clock } from 'lucide-react'
import { cartAPI } from '../services/api'
import type { Cart } from '../types'

interface Props {
  cart: Cart | null
  refresh: () => Promise<void>
  onReview: () => void
  busy: boolean
}

export default function LiveCart({ cart, refresh, onReview, busy }: Props) {
  async function update(id: string, quantity: number) {
    try {
      await cartAPI.update(id, quantity)
      await refresh()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Unable to update cart')
    }
  }

  return (
    <aside className="cart-panel">
      <div className="panel-heading">
        <ShoppingBag size={22} />
        <h2>Your cart</h2>
        <span className="count-badge">{cart?.items.length || 0}</span>
      </div>

      {!cart?.items.length ? (
        <div className="empty-cart">
          <ShoppingBag size={44} />
          <h3>Your cart is empty</h3>
          <p>Ask Genie to find something delicious.</p>
        </div>
      ) : (
        <div className="cart-items">
          {cart.items.map(item => (
            <div className="cart-item" key={item.dish_id}>
              <strong>{item.name}</strong>
              <small>{item.restaurant_name}</small>

              <div className="cart-item-bottom">
                <div className="quantity-control">
                  <button disabled={busy} onClick={() => update(item.dish_id, item.quantity - 1)}>
                    <Minus size={14} />
                  </button>
                  <span>{item.quantity}</span>
                  <button disabled={busy} onClick={() => update(item.dish_id, item.quantity + 1)}>
                    <Plus size={14} />
                  </button>
                </div>
                <strong>₹{item.subtotal}</strong>
                <button disabled={busy} className="delete-btn" onClick={() => update(item.dish_id, 0)}>
                  <Trash2 size={16} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="cart-summary">
        <div className="summary-row">
          <span>Budget</span>
          <strong>₹{cart?.budget || 0}</strong>
        </div>
        <div className="summary-row total-row">
          <span>Total</span>
          <strong>₹{cart?.total || 0}</strong>
        </div>

        {cart && !cart.within_budget && (
          <div className="error-box">Cart exceeds your saved budget.</div>
        )}

        {cart?.eta_minutes != null && (
          <div className="eta-label">
            <Clock size={16} /> Estimated delivery: {cart.eta_minutes} min
          </div>
        )}

        <button className="primary-btn" disabled={busy || !cart?.items.length} onClick={onReview}>
          Review order
        </button>
        <small>Orders require your explicit confirmation.</small>
      </div>
    </aside>
  )
}
