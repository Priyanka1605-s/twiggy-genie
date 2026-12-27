import { API_URL } from './api'

export async function streamChat(
  message: string,
  onEvent: (event: string, data: any) => void
) {
  const token = localStorage.getItem('twiggy_token')

  const response = await fetch(`${API_URL}/api/chat/stream`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ message }),
  })

  if (!response.ok || !response.body) {
    throw new Error('Unable to connect to Genie')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()

  let buffer = ''

  try {
    while (true) {
      const { value, done } = await reader.read()

      if (done) break

      buffer += decoder.decode(value, { stream: true })

      const blocks = buffer.split('\n\n')
      buffer = blocks.pop() || ''

      for (const block of blocks) {
        let event = 'message'
        let data = ''

        for (const line of block.split('\n')) {
          if (line.startsWith('event:')) {
            event = line.slice(6).trim()
          }

          if (line.startsWith('data:')) {
            data = line.slice(5).trim()
          }
        }

        if (data) {
          onEvent(event, JSON.parse(data))
        }
      }
    }
  } finally {
    reader.releaseLock()
  }
}
