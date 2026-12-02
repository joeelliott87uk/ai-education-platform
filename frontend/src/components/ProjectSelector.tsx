import { useEffect, useState } from 'react'
import { getProjects } from '../services/projects'
import type { Project } from '../services/projects'

interface ProjectSelectorProps {
  onSelect: (project: Project) => void
}

export default function ProjectSelector({
  onSelect,
}: ProjectSelectorProps) {
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    async function loadProjects() {
      try {
        const result = await getProjects(
          controller.signal
        )

        setProjects(result)
      } catch (err) {
        if (controller.signal.aborted) return

        setError(
          err instanceof Error
            ? err.message
            : 'Unable to retrieve projects.'
        )
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }
    }

    loadProjects()

    return () => controller.abort()
  }, [])

  if (loading) {
    return <p>Loading projects...</p>
  }

  if (error) {
    return <p role="alert">{error}</p>
  }

  if (projects.length === 0) {
    return <p>No existing projects found.</p>
  }

  return (
    <div className="project-selector">
      {projects.map(project => (
        <button
          key={project.id}
          type="button"
          className="project-option"
          onClick={() => onSelect(project)}
        >
          <strong>{project.name}</strong>

          {project.description && (
            <span>{project.description}</span>
          )}
        </button>
      ))}
    </div>
  )
}
