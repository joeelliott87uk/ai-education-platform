import { useEffect, useRef, useState } from 'react'
import type { ClipboardEvent, FormEvent } from 'react'
import '../styles/MessageComposer.css'

interface MessageComposerProps {
  connected: boolean
  busy?: boolean
  onSend: (
    message: string,
    attachments: File[]
  ) => Promise<void>
}

function AttachmentPreview({ file }: { file: File }) {
  const [preview, setPreview] = useState('')

  useEffect(() => {
    if (!file.type.startsWith('image/')) return

    const url = URL.createObjectURL(file)

    setPreview(url)

    return () => URL.revokeObjectURL(url)
  }, [file])

  if (preview) {
    return (
      <img
        className="attachment-image"
        src={preview}
        alt={file.name}
      />
    )
  }

  return (
    <div className="attachment-document">
      <svg
        width="26"
        height="26"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
      >
        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
        <path d="M14 2v6h6M8 13h8M8 17h8" />
      </svg>

      <span>
        {file.name.split('.').pop()?.toUpperCase()}
      </span>
    </div>
  )
}

export default function MessageComposer({
  connected,
  busy = false,
  onSend,
}: MessageComposerProps) {
  const [message, setMessage] = useState('')
  const [attachments, setAttachments] =
    useState<File[]>([])

  const [error, setError] = useState('')
  const fileInput = useRef<HTMLInputElement>(null)

  function addFiles(files: File[]) {
    setAttachments(previous => [
      ...previous,
      ...files,
    ])
  }

  function removeFile(index: number) {
    setAttachments(previous =>
      previous.filter((_, i) => i !== index)
    )
  }

  function handlePaste(
    event: ClipboardEvent<HTMLTextAreaElement>
  ) {
    const files = Array.from(
      event.clipboardData.files
    )

    if (files.length > 0) {
      addFiles(files)
    }
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()

    if (!connected || busy) return

    if (!message.trim() && !attachments.length) {
      return
    }

    setError('')

    try {
      await onSend(message.trim(), attachments)

      setMessage('')
      setAttachments([])
    } catch {
      setError(
        'Unable to send message. Please try again.'
      )
    }
  }

  return (
    <form
      className="plan-composer"
      onSubmit={handleSubmit}
    >
      {attachments.length > 0 && (
        <div className="attachment-list">
          {attachments.map((file, index) => (
            <div
              className="attachment-item"
              key={`${file.name}-${file.lastModified}-${index}`}
            >
              <div className="attachment-preview">

                <AttachmentPreview file={file} />

                <button
                  type="button"
                  className="attachment-remove"
                  disabled={busy}
                  onClick={() => removeFile(index)}
                  aria-label={`Remove ${file.name}`}
                >
                  <svg
                    width="12"
                    height="12"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    aria-hidden="true"
                  >
                    <path d="m6 6 12 12M18 6 6 18" />
                  </svg>
                </button>

              </div>

              <span
                className="attachment-name"
                title={file.name}
              >
                {file.name}
              </span>
            </div>
          ))}
        </div>
      )}

      <textarea
        value={message}
        onChange={event =>
          setMessage(event.target.value)
        }
        onPaste={handlePaste}
        placeholder="Message Astra..."
        aria-label="Message Astra"
        rows={3}
        disabled={busy}
      />

      <input
        ref={fileInput}
        type="file"
        multiple
        hidden
        onChange={event => {
          addFiles(
            Array.from(event.target.files ?? [])
          )

          event.target.value = ''
        }}
      />

      {error && <p role="alert">{error}</p>}

      <div className="composer-actions">

        <button
          type="button"
          className="attachment-button"
          onClick={() => fileInput.current?.click()}
          disabled={busy}
          aria-label="Attach files"
          title="Attach files"
        >
          <svg
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.7"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
          >
            <path d="m21.4 11.6-9.2 9.2a6 6 0 0 1-8.5-8.5l10-10a4 4 0 0 1 5.7 5.7l-10 10a2 2 0 0 1-2.8-2.8l9.2-9.2" />
          </svg>
        </button>

        <span className="connection-status">
          {busy
            ? 'Astra is working...'
            : connected
              ? ''
              : 'Astra not connected'}
        </span>

        <button
          type="submit"
          className="send-button"
          disabled={
            !connected ||
            busy ||
            (!message.trim() && !attachments.length)
          }
          aria-label="Send message"
        >
          <svg
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
          >
            <path d="M12 19V5M5 12l7-7 7 7" />
          </svg>
        </button>

      </div>
    </form>
  )
}
