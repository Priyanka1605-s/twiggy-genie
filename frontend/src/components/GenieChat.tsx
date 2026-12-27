import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { Sparkles, Send, Bot, CheckCircle2, LoaderCircle, XCircle, RotateCcw } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { streamChat } from '../services/stream'
import { chatAPI } from '../services/api'
import type { Message, ToolTrace } from '../types'

interface Props {
  refreshCart: () => Promise<void>
  reviewRequest: number
  busy: boolean
  setBusy: (value: boolean) => void
}

const welcome: Message = {
  role: 'assistant',
  content: 'Hi! I am your food Genie. Tell me what you are craving, your budget or any dietary preferences. I will help you find a delicious meal!'
}

const suggestions = [
  'Find vegetarian food under ₹300',
  'Suggest a spicy meal',
  'Find restaurants near my address',
  'Show my cart'
]

export default function GenieChat({ refreshCart, reviewRequest, busy, setBusy }: Props) {
  const [messages, setMessages] = useState<Message[]>([welcome])
  const [input, setInput] = useState('')
  const [traces, setTraces] = useState<ToolTrace[]>([])
  const [status, setStatus] = useState('')
  const [awaitingConfirmation, setAwaitingConfirmation] = useState(false)
  const bottom = useRef<HTMLDivElement>(null)
  const lastReview = useRef(reviewRequest)
  const running = useRef(false)

  useEffect(() => {
    bottom.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, traces, status])

  useEffect(() => {
    if (reviewRequest !== lastReview.current) {
      lastReview.current = reviewRequest
      void sendMessage('Preview my cart before placing the order')
    }
  }, [reviewRequest])

  async function sendMessage(text: string) {
    if (!text.trim() || busy || running.current) return

    running.current = true
    setBusy(true)
    setInput('')
    setTraces([])
    setAwaitingConfirmation(false)
    setStatus('Genie is thinking...')
    setMessages(prev => [...prev, { role: 'user', content: text }])

    let receivedResult = false

    try {
      await streamChat(text, (event, data) => {
        if (event === 'status') {
          setStatus(data.message)
        }

        if (event === 'tool_start') {
          setTraces(prev => [...prev, {
            tool: data.tool,
            status: 'running'
          }])
          setStatus(`Running ${data.tool}...`)
        }

        if (event === 'tool_end') {
          setTraces(prev => {
            const next = [...prev]
            const index = next.findIndex(
              item => item.tool === data.tool && item.status === 'running'
            )
            if (index >= 0) {
              next[index] = {
                tool: data.tool,
                status: data.success ? 'success' : 'error'
              }
            }
            return next
          })

          void refreshCart().catch(() => {})
        }

        if (event === 'result') {
          receivedResult = true
          setMessages(prev => [...prev, {
            role: 'assistant',
            content: data.reply
          }])
          setAwaitingConfirmation(Boolean(data.awaiting_confirmation))
          if (Array.isArray(data.trace)) {
            setTraces(data.trace.map((item: any) => ({
              tool: item.tool,
              status: item.success ? 'success' : 'error'
            })))
          }
        }

        if (event === 'error') {
          throw new Error(data.message || 'Genie could not respond')
        }
      })

      if (!receivedResult) {
        throw new Error('The response stream ended unexpectedly')
      }
    } catch {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Something went wrong. Please check your cart and orders before trying again.'
      }])
    } finally {
      try {
        await refreshCart()
      } catch {
        // Cart can be refreshed again from the dashboard.
      }
      running.current = false
      setBusy(false)
      setStatus('')
    }
  }

  async function reset() {
    if (busy) return

    try {
      await chatAPI.reset()
      setMessages([welcome])
      setTraces([])
      setAwaitingConfirmation(false)
    } catch {
      alert('Unable to reset conversation')
    }
  }

  function submit(e: FormEvent) {
    e.preventDefault()
    void sendMessage(input)
  }

  return (
    <section className="chat-panel">
      <header className="chat-header">
        <div className="genie-avatar"><Sparkles size={24} /></div>
        <div>
          <h2>Your food Genie</h2>
          <small>AI assistant powered by MCP</small>
        </div>
        <button className="icon-btn reset-btn" disabled={busy} onClick={reset} title="Reset conversation">
          <RotateCcw size={18} />
        </button>
      </header>

      <div className="chat-messages">
        {messages.map((message, index) => (
          <div className={`message-row ${message.role}`} key={index}>
            {message.role === 'assistant' && (
              <div className="bot-avatar"><Bot size={18} /></div>
            )}
            <div className={`message-bubble ${message.role}`}>
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {message.content}
              </ReactMarkdown>
            </div>
          </div>
        ))}

        {messages.length === 1 && (
          <div className="suggestions">
            {suggestions.map(text => (
              <button disabled={busy} key={text} onClick={() => sendMessage(text)}>
                {text}
              </button>
            ))}
          </div>
        )}

        {traces.length > 0 && (
          <div className="tool-trace">
            <h4>MCP tool activity</h4>
            {traces.map((trace, index) => (
              <div className="trace-row" key={index}>
                {trace.status === 'running'
                  ? <LoaderCircle className="spin" size={16} />
                  : trace.status === 'success'
                    ? <CheckCircle2 color="#16a34a" size={16} />
                    : <XCircle color="#dc2626" size={16} />}
                <code>{trace.tool}</code>
                <small>{trace.status}</small>
              </div>
            ))}
          </div>
        )}

        {status && (
          <div className="thinking">
            <LoaderCircle size={16} className="spin" /> {status}
          </div>
        )}

        {awaitingConfirmation && !busy && (
          <div className="confirmation-actions">
            <button className="primary-btn" onClick={() => sendMessage('YES')}>
              Yes, confirm
            </button>
            <button className="secondary-btn" onClick={() => sendMessage('No, do not place the order')}>
              No, cancel confirmation
            </button>
          </div>
        )}

        <div ref={bottom} />
      </div>

      <form className="chat-input" onSubmit={submit}>
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          placeholder="Ask Genie anything..."
          maxLength={2000}
          disabled={busy}
        />
        <button disabled={busy || !input.trim()} title="Send message">
          <Send size={20} />
        </button>
      </form>

      <div className="chat-footer">
        AI-powered ordering · Explicit confirmation required
      </div>
    </section>
  )
}

