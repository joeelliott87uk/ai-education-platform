import { useState } from 'react'
import ProjectSelector from '../components/ProjectSelector'
import ProjectViewer from '../components/ProjectViewer'
import MessageComposer from '../components/MessageComposer'
import type { Project } from '../services/projects'
import { streamChatMessage } from '../services/chat'
import type { WorkingMode } from '../services/chat'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import '../styles/MainWindow.css'


export default function MainWindow() {
  const [showProjects, setShowProjects] = useState(false)
  const [showViewer, setShowViewer] = useState(false)

  const [mode, setMode] =
    useState<WorkingMode>('mentor')

  const [busy, setBusy] = useState(false)

  const [activeProject, setActiveProject] =
    useState<Project | null>(null)
  
  // Conversation state
  const [conversationId, setConversationId] =
    useState<number | null>(null)

  const [messages, setMessages] = useState<{
    id: string
    role: 'user' | 'assistant'
    content: string
  }[]>([])

  function selectProject(project: Project) {
    setActiveProject(project)
    setShowProjects(false)
    setShowViewer(false)
  }



  // Stream messages from Astra
  async function sendMessage(
    message: string,
    attachments: File[]
  ): Promise<void> {
    if (attachments.length > 0) {
      throw new Error('Attachments are not connected yet.')
    }

    const userId = crypto.randomUUID()
    const assistantId = crypto.randomUUID()

    setMessages(previous => [
      ...previous,
      { id: userId, role: 'user', content: message },
      { id: assistantId, role: 'assistant', content: '' },
    ])

    setBusy(true)

    try {
      await streamChatMessage(
        {
          message,
          mode,
          conversation_id: conversationId,
          project_id: activeProject?.id ?? null,
        },
        event => {
          if (event.type === 'conversation') {
            setConversationId(event.conversation_id)
          }

          if (event.type === 'delta') {
            setMessages(previous =>
              previous.map(item =>
                item.id === assistantId
                  ? { ...item, content: item.content + event.content }
                  : item
              )
            )
          }
        }
      )
    } catch {
      setMessages(previous =>
        previous.map(item =>
          item.id === assistantId
            ? {
                ...item,
                content: item.content + '\n\n**Response interrupted.**',
              }
            : item
        )
      )
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="plan-workspace">

      <div className="plan-chat">

        <header className="plan-header">

          <div>
            <h2>
              {activeProject?.name ?? 'New project'}
            </h2>

            {activeProject?.description && (
              <p>{activeProject.description}</p>
            )}
          </div>

          <div className="workspace-controls">

            <div className="mode-control">
              <button
                type="button"
                className={mode === 'mentor' ? 'active' : ''}
                onClick={() => setMode('mentor')}
                aria-pressed={mode === 'mentor'}
                disabled={busy}
              >
                Mentor
              </button>

              <button
                type="button"
                className={mode === 'developer' ? 'active' : ''}
                onClick={() => setMode('developer')}
                aria-pressed={mode === 'developer'}
                disabled={busy}
              >
                Developer
              </button>
            </div>

            {activeProject && (
              <button
                type="button"
                className="viewer-toggle"
                onClick={() =>
                  setShowViewer(previous => !previous)
                }
                aria-label={
                  showViewer
                    ? 'Close project viewer'
                    : 'Open project viewer'
                }
                aria-expanded={showViewer}
                title={
                  showViewer
                    ? 'Close project viewer'
                    : 'Open project viewer'
                }
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                  width: '36px',
                  height: '36px',
                  background: showViewer
                    ? '#eeeeee'
                    : 'transparent',
                  color: '#202020',
                  border: 'none',
                  borderRadius: '8px',
                  cursor: 'pointer',
                }}
              >
                <svg
                  width="22"
                  height="22"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <rect
                    x="3"
                    y="3"
                    width="18"
                    height="18"
                    rx="2"
                  />
                  <path d="M15 3v18" />
                </svg>
              </button>
            )}

          </div>

        </header>

        <div className="plan-conversation">
          {messages.length > 0 ? (
            messages.map(item => (
              <article
                key={item.id}
                className={`chat-message ${item.role}`}
              >
                <strong>
                  {item.role === 'assistant' ? 'Astra' : 'You'}
                </strong>

                <div className="message-content">
                  {item.role === 'assistant' ? (
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {item.content}
                    </ReactMarkdown>
                  ) : (
                    item.content
                  )}
                </div>
              </article>
            ))
          ) : !activeProject ? (
            <div className="plan-welcome">
              <h1>What are we building?</h1>
              <p>Tell me about your next project.</p>
              <p>
                Or{' '}
                <button
                  type="button"
                  className="existing-project-link"
                  onClick={() => setShowProjects(true)}
                  disabled={busy}
                >
                  open an existing project
                </button>
              </p>
            </div>
          ) : (
            <div className="plan-welcome">
              <h1>{activeProject.name}</h1>
              <p>Conversation restoration is not connected yet.</p>
            </div>
          )}
        </div>

        <MessageComposer
          connected={true}
          busy={busy}
          onSend={sendMessage}
        />

      </div>

      {showProjects && (
        <aside className="plan-project-viewer">

          <div className="viewer-header">
            <h3>Existing projects</h3>

            <button
              type="button"
              onClick={() => setShowProjects(false)}
              aria-label="Close project selector"
            >
              ×
            </button>
          </div>

          <div className="viewer-content">
            <ProjectSelector onSelect={selectProject} />
          </div>

        </aside>
      )}

      {activeProject && showViewer && (
        <aside className="plan-project-viewer">

          <div className="viewer-header">
            <h3>Project viewer</h3>
          </div>

          <div className="viewer-content">
            <ProjectViewer
              key={activeProject.id}
              projectId={activeProject.id}
            />
          </div>

        </aside>
      )}

    </div>
  )
}
