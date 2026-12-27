import { useState } from 'react'
import type { FormEvent } from 'react'
import { UserRound, Save, MapPin, ShieldCheck } from 'lucide-react'
import { authAPI } from '../services/api'
import type { UserProfile } from '../types'

interface Props {
  profile: UserProfile
  onSaved: (profile: UserProfile) => void
}

const cities: Record<string, [number, number]> = {
  Bengaluru: [12.9716, 77.5946],
  Mumbai: [19.0760, 72.8777],
  Delhi: [28.6139, 77.2090],
  Hyderabad: [17.3850, 78.4867],
  Chennai: [13.0827, 80.2707],
  Pune: [18.5204, 73.8567],
}

const allergyOptions = [
  'peanut',
  'tree_nut',
  'dairy',
  'egg',
  'gluten',
  'shellfish',
  'soy',
]

export default function ProfilePage({ profile, onSaved }: Props) {
  const [diet, setDiet] = useState(profile.diet)
  const [allergens, setAllergens] = useState<string[]>(profile.allergens || [])
  const [budget, setBudget] = useState(profile.budget)
  const [city, setCity] = useState(profile.city)
  const [address, setAddress] = useState(profile.address || '')
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  function toggleAllergen(value: string) {
    setAllergens(previous =>
      previous.includes(value)
        ? previous.filter(item => item !== value)
        : [...previous, value]
    )
  }

  async function saveProfile(event: FormEvent) {
    event.preventDefault()
    setSaving(true)
    setMessage('')
    setError('')

    try {
      const coordinates = cities[city]

      const response = await authAPI.updateProfile({
        diet,
        allergens,
        budget,
        city,
        address: address.trim(),
        lat: coordinates[0],
        lng: coordinates[1],
      })

      onSaved(response.data)
      setMessage('Your preferences have been saved successfully.')
    } catch {
      setError('Unable to save preferences. Please try again.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="feature-panel">
      <div className="feature-heading">
        <UserRound size={26} />
        <div>
          <h2>My Profile</h2>
          <p>Personalize your food ordering experience.</p>
        </div>
      </div>

      <form className="profile-form" onSubmit={saveProfile}>
        <div className="profile-section">
          <h3>Account information</h3>
          <label>Full name</label>
          <input value={profile.name} disabled />

          <label>Email address</label>
          <input value={profile.email} disabled />
        </div>

        <div className="profile-section">
          <h3><ShieldCheck size={19} /> Food preferences</h3>

          <label>Dietary preference</label>
          <select value={diet} onChange={e => setDiet(e.target.value)}>
            <option value="veg">Vegetarian</option>
            <option value="jain">Jain</option>
            <option value="eggetarian">Eggetarian</option>
            <option value="nonveg">Non-vegetarian</option>
          </select>

          <label>Food allergies</label>
          <div className="allergy-options">
            {allergyOptions.map(allergen => (
              <button
                type="button"
                key={allergen}
                aria-pressed={allergens.includes(allergen)}
                className={
                  allergens.includes(allergen)
                    ? 'allergy-chip selected'
                    : 'allergy-chip'
                }
                onClick={() => toggleAllergen(allergen)}
              >
                {allergen.replace('_', ' ')}
              </button>
            ))}
          </div>

          <label>Default budget (INR)</label>
          <input
            type="number"
            min="1"
            required
            value={budget}
            onChange={e => setBudget(Number(e.target.value))}
          />
        </div>

        <div className="profile-section">
          <h3><MapPin size={19} /> Delivery address</h3>

          <label>City</label>
          <select value={city} onChange={e => setCity(e.target.value)}>
            {Object.keys(cities).map(item => (
              <option key={item} value={item}>{item}</option>
            ))}
          </select>

          <label>Complete delivery address</label>
          <textarea
            required
            maxLength={500}
            rows={4}
            value={address}
            onChange={e => setAddress(e.target.value)}
            placeholder="House number, street, area and landmark"
          />

          <small>
            Delivery estimates use approximate city-center coordinates.
          </small>
        </div>

        {message && <div className="profile-success">{message}</div>}
        {error && <div className="profile-error">{error}</div>}

        <button className="profile-save" disabled={saving}>
          <Save size={18} />
          {saving ? 'Saving...' : 'Save preferences'}
        </button>
      </form>
    </section>
  )
}
