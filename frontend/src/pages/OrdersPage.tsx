import { useCallback, useEffect, useState } from 'react'
import {
  Package, Clock, MapPin, RefreshCw,
  CheckCircle, Truck, ChefHat, XCircle
} from 'lucide-react'
import { orderAPI } from '../services/api'

interface OrderItem {
  dish_id: string
  name: string
  quantity: number
  subtotal: number
}

interface Order {
  order_id: string
  items: OrderItem[]
  total: number
  status: string
  eta_minutes: number
  delivery_address: string
  created_at: string
  updated_at: string
}

const stages = [
  { id: 'PLACED', label: 'Order placed', icon: Package },
  { id: 'ACCEPTED', label: 'Accepted', icon: CheckCircle },
  { id: 'PREPARING', label: 'Preparing food', icon: ChefHat },
  { id: 'OUT_FOR_DELIVERY', label: 'Out for delivery', icon: Truck },
  { id: 'DELIVERED', label: 'Delivered', icon: CheckCircle },
]

export default function OrdersPage() {
  const [orders, setOrders] = useState<Order[]>([])
  const [loading, setLoading] = useState(true)
  const [cancelling, setCancelling] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const refreshOrders = useCallback(async () => {
    try {
      const response = await orderAPI.list()
      const list: Order[] = response.data.orders || []

      const updated = await Promise.all(
        list.map(async order => {
          if (['DELIVERED', 'CANCELLED'].includes(order.status)) {
            return order
          }

          try {
            const tracked = await orderAPI.track(order.order_id)
            return tracked.data as Order
          } catch {
            return order
          }
        })
      )

      setOrders(updated)
      setError('')
    } catch {
      setError('Unable to refresh orders. Please try again.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void refreshOrders()

    const timer = window.setInterval(() => {
      void refreshOrders()
    }, 5000)

    return () => window.clearInterval(timer)
  }, [refreshOrders])

  async function cancelOrder(orderId: string) {
    if (!window.confirm('Are you sure you want to cancel this order?')) {
      return
    }

    setCancelling(orderId)
    setError('')
    setMessage('')

    try {
      await orderAPI.cancel(orderId)
      setMessage('Your order has been cancelled.')
      await refreshOrders()
    } catch (err: any) {
      const detail = err.response?.data?.detail

      setError(typeof detail === 'string'
        ? detail
        : 'Unable to cancel this order.')
    } finally {
      setCancelling('')
    }
  }

  return (
    <section className="feature-panel">
      <div className="feature-heading">
        <Package size={26} />
        <div>
          <h2>My Orders</h2>
          <p>Track and manage your food orders.</p>
        </div>
      </div>

      <button
        className="menu-btn"
        onClick={() => void refreshOrders()}
      >
        <RefreshCw size={16} /> Refresh orders
      </button>

      <p className="tracking-note">
        Order status refreshes every 5 seconds.
        Delivery progress is simulated for this demo.
      </p>

      {error && <div className="profile-error">{error}</div>}
      {message && <div className="profile-success">{message}</div>}

      {loading && <p>Loading orders...</p>}

      {!loading && !orders.length && (
        <div className="orders-empty">
          <Package size={42} />
          <h3>No orders yet</h3>
          <p>Order your favourite food using Genie Chat.</p>
        </div>
      )}

      <div className="orders-list">
        {orders.map(order => {
          const currentStage = stages.findIndex(
            stage => stage.id === order.status
          )

          const cancelled = order.status === 'CANCELLED'

          return (
            <article className="order-card" key={order.order_id}>
              <div className="order-card-header">
                <div>
                  <h3>Order #{order.order_id.slice(0, 8)}</h3>
                  <small>
                    {new Date(order.created_at).toLocaleString()}
                  </small>
                </div>

                <span className={`order-status ${order.status.toLowerCase()}`}>
                  {order.status.replaceAll('_', ' ')}
                </span>
              </div>

              {!cancelled && (
                <div className="order-timeline">
                  {stages.map((stage, index) => (
                    <div
                      key={stage.id}
                      className={`timeline-step ${
                        index <= currentStage ? 'completed' : ''
                      }`}
                    >
                      <div className="timeline-icon">
                        <stage.icon size={17} />
                      </div>
                      <span>{stage.label}</span>
                    </div>
                  ))}
                </div>
              )}

              {cancelled && (
                <div className="cancelled-notice">
                  <XCircle size={18} /> Order cancelled
                </div>
              )}

              <div className="order-items">
                {order.items.map((item, index) => (
                  <div
                    className="order-item"
                    key={`${item.dish_id}-${index}`}
                  >
                    <span>{item.quantity} x {item.name}</span>
                    <strong>INR {item.subtotal}</strong>
                  </div>
                ))}
              </div>

              <div className="order-total">
                <span>Total paid (simulated)</span>
                <strong>INR {order.total}</strong>
              </div>

              <div className="order-detail">
                <MapPin size={16} />
                <span>{order.delivery_address}</span>
              </div>

              {!['DELIVERED', 'CANCELLED'].includes(order.status) && (
                <div className="order-detail">
                  <Clock size={16} />
                  <span>
                    Original estimated delivery: {order.eta_minutes} min
                  </span>
                </div>
              )}

              {['PLACED', 'ACCEPTED'].includes(order.status) && (
                <button
                  className="cancel-order-btn"
                  disabled={!!cancelling}
                  onClick={() => void cancelOrder(order.order_id)}
                >
                  {cancelling === order.order_id
                    ? 'Cancelling...'
                    : 'Cancel order'}
                </button>
              )}
            </article>
          )
        })}
      </div>
    </section>
  )
}
