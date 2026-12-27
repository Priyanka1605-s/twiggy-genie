export interface UserProfile {
  id: string
  name: string
  email: string
  diet: string
  allergens: string[]
  budget: number
  address: string
  city: string
  lat: number | null
  lng: number | null
}

export interface CartItem {
  cart_item_id: string
  dish_id: string
  name: string
  restaurant_name: string
  quantity: number
  unit_price: number
  subtotal: number
  eta_minutes: number | null
}

export interface Cart {
  items: CartItem[]
  total: number
  budget: number
  within_budget: boolean
  cart_version: number
  eta_minutes: number | null
}

export interface Message {
  role: 'user' | 'assistant'
  content: string
}

export interface ToolTrace {
  tool: string
  status: 'running' | 'success' | 'error'
}
