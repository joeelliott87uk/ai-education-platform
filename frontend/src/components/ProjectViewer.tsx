import { useEffect, useState } from 'react'
import { getProjectPlan } from '../services/projects'
import type { PlanResponse } from '../services/projects'

interface ProjectViewerProps {
  projectId: number
}

export default function ProjectViewer({
  projectId,
}: ProjectViewerProps) {
  const [data, setData] = useState<PlanResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showPlan, setShowPlan] = useState(false)

  useEffect(() => {
    const controller = new AbortController()

    setLoading(true)
    setData(null)
    setError('')
    setShowPlan(false)

    async function loadPlan() {
      try {
        const result = await getProjectPlan(
          projectId,
          controller.signal
        )

        if (!controller.signal.aborted) {
          setData(result)
        }
      } catch (err) {
        if (controller.signal.aborted) return

        setError(
          err instanceof Error
            ? err.message
            : 'Unable to load project plan.'
        )
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }
    }

    loadPlan()

    return () => controller.abort()
  }, [projectId])

  if (loading) {
    return <p>Loading project information...</p>
  }

  if (error) {
    return <p role="alert">{error}</p>
  }

  if (!data) {
    return (
      <section>
        <h3>Project discovery</h3>
        <p>No approved plan yet.</p>
        <p>
          Continue your conversation with Astra
          to establish the project requirements.
        </p>
      </section>
    )
  }

  const completedStages = data.stages.filter(
    stage => stage.status === 'completed'
  ).length

  const progress = data.stages.length
    ? Math.round(
        completedStages / data.stages.length * 100
      )
    : 0

  return (
    <section>
      <h2>{data.project.name}</h2>
      <p>{data.project.description}</p>

      <h3>Project progress</h3>

      <progress
        value={progress}
        max={100}
        style={{ width: '100%' }}
      />

      <p>
        {completedStages} of {data.stages.length}
        {' '}stages completed ({progress}%)
      </p>

      <h3>Project specification</h3>

      <p>Version {data.plan.version}.0</p>
      <p>Status: {data.plan.status}</p>

      <button
        type="button"
        onClick={() => setShowPlan(!showPlan)}
      >
        {showPlan
          ? 'Hide specification'
          : 'View specification'}
      </button>

      {showPlan && (
        <div
          style={{
            whiteSpace: 'pre-wrap',
            overflowWrap: 'anywhere',
            lineHeight: 1.6,
          }}
        >
          {data.plan.content}
        </div>
      )}

      <h3>Development stages</h3>

      {data.stages.map(stage => (
        <details
          key={stage.id}
          style={{
            border: '1px solid #dddddd',
            borderRadius: '8px',
            padding: '12px',
            marginBottom: '10px',
          }}
        >
          <summary>
            <strong>
              {stage.position}. {stage.title}
            </strong>
          </summary>

          <p>
            Status: {stage.status.replace(/_/g, ' ')}
          </p>

          <h4>Objectives</h4>

          <p style={{ whiteSpace: 'pre-wrap' }}>
            {stage.description}
          </p>

          <h4>Completion criteria</h4>
          <p>{stage.completion_criteria}</p>
        </details>
      ))}
    </section>
  )
}
