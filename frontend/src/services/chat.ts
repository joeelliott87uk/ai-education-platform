// Chat request and response types

export type WorkingMode = 'mentor' | 'developer'

export interface ChatRequest {
  message: string
  mode: WorkingMode
  conversation_id: number | null
  project_id: number | null
}

export interface ChatResponse {
  conversation_id: number
  message_id: number
  response: string
  mode: WorkingMode
}

// Send a message to Astra

export async function sendChatMessage(
  request: ChatRequest
): Promise<ChatResponse> {
  const response = await fetch('/api/chat/message', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  })

  if (!response.ok) {
    throw new Error(
      `Chat request failed: ${response.status}`
    )
  }

  return response.json()
}

// Streaming response events
export type StreamEvent =
  | { type: 'conversation'; conversation_id: number }
  | { type: 'delta'; content: string }
  | { type: 'complete'; message_id: number }
  | { type: 'error'; content: string }

// Stream Astra's response
export async function streamChatMessage(
  request: ChatRequest,
  onEvent: (event: StreamEvent) => void
): Promise<void> {
  const response = await fetch('/api/chat/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  })

  if (!response.ok || !response.body) {
    throw new Error('Unable to start stream.')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  let completed = false

  function processLine(line: string) {
    if (!line.trim()) return

    const event: StreamEvent = JSON.parse(line)

    if (event.type === 'error') {
      throw new Error(event.content)
    }

    if (event.type === 'complete') {
      completed = true
    }

    onEvent(event)
  }

  try {
    while (true) {
      const { done, value } = await reader.read()

      if (done) break

      buffer += decoder.decode(value, { stream: true })

      const lines = buffer.split('\n')
      buffer = lines.pop() ?? ''

      for (const line of lines) {
        processLine(line)
      }
    }

    buffer += decoder.decode()
    processLine(buffer)

    if (!completed) {
      throw new Error('Stream interrupted.')
    }
  } finally {
    await reader.cancel()
    reader.releaseLock()
  }
}