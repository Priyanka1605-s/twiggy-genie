import { useState } from 'react'
import type { FormEvent } from 'react'
import { ChefHat, Mail, Lock, User, ArrowRight, Sparkles, ShieldCheck, Clock } from 'lucide-react'
import { authAPI } from '../services/api'

interface Props {
  onLogin: () => void
}

export default function AuthPage({ onLogin }: Props) {
  const [signup, setSignup] = useState(false)
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const formData = new FormData(e.currentTarget)
    const submittedEmail = String(formData.get("email") || "").trim().toLowerCase()
    const submittedPassword = String(formData.get("password") || "")
    setLoading(true)
    setError('')

    try {
      const response = signup
        ? await authAPI.signup(name.trim(), submittedEmail, submittedPassword)
        : await authAPI.login(submittedEmail, submittedPassword)

      localStorage.setItem('twiggy_token', response.data.token)
      onLogin()
    } catch (err: any) {
      const detail = err.response?.data?.detail
      setError(
        typeof detail === 'string'
          ? detail
          : 'Authentication failed. Please check your details.'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-layout">
      <section className="auth-hero">
        <div className="brand">
          <ChefHat size={32} />
          <span>Twiggy Genie</span>
        </div>

        <div className="hero-content">
          <span className="hero-tag">
            <Sparkles size={16} /> AI-powered food ordering
          </span>

          <h1>Your cravings.<br />Your rules.<br />Your Genie.</h1>

          <p>
            Discover delicious meals that match your taste,
            dietary preferences, allergies and budget.
          </p>

          <div className="hero-feature">
            <Sparkles /> Natural language food ordering
          </div>

          <div className="hero-feature">
            <ShieldCheck /> Personalized dietary guardrails
          </div>

          <div className="hero-feature">
            <Clock /> Simulated real-time order tracking
          </div>
        </div>

        <small>Built for the Twiggy Genie AI Engineer Hackathon</small>
      </section>

      <section className="auth-panel">
        <div className="auth-card">
          <div className="auth-icon">
            <ChefHat size={30} />
          </div>

          <h2>{signup ? 'Create your account' : 'Welcome back!'}</h2>

          <p>
            {signup
              ? 'Start your personalized food journey.'
              : 'Sign in to chat with your food Genie.'}
          </p>

          <form onSubmit={handleSubmit}>
            {signup && (
              <label>
                Full name
                <div className="input-wrap">
                  <User size={18} />
                  <input
                    required
                    value={name}
                    onChange={e => setName(e.target.value)}
                    placeholder="Your name"
                  />
                </div>
              </label>
            )}

            <label>
              Email address
              <div className="input-wrap">
                <Mail size={18} />
                <input
                  required
                  name="email" type="email" autoComplete="email"
                  value={email}
                  onChange={e => setEmail(e.target.value)}
                  placeholder="you@example.com"
                />
              </div>
            </label>

            <label>
              Password
              <div className="input-wrap">
                <Lock size={18} />
                <input
                  required
                  name="password" type="password" autoComplete={signup ? "new-password" : "current-password"}
                  minLength={8}
                  value={password}
                  onChange={e => setPassword(e.target.value)}
                  placeholder="At least 8 characters"
                />
              </div>
            </label>

            {error && <div className="error-box">{error}</div>}

            <button className="primary-btn" disabled={loading}>
              {loading
                ? 'Please wait...'
                : signup ? 'Create account' : 'Sign in'}
              <ArrowRight size={18} />
            </button>
          </form>

          <div className="auth-switch">
            {signup ? 'Already have an account?' : 'New to Twiggy Genie?'}

            <button onClick={() => {
              setSignup(!signup); setPassword("")
              setError('')
            }}>
              {signup ? 'Sign in' : 'Create account'}
            </button>
          </div>
        </div>
      </section>
    </div>
  )
}


