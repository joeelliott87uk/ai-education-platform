import { useState } from 'react'
import type { CurriculumLevel } from '../services/curriculum'
import '../styles/CurriculumLevelCard.css'

interface CurriculumLevelCardProps {
  level: CurriculumLevel
}

// Individual curriculum level
export default function CurriculumLevelCard({
  level,
}: CurriculumLevelCardProps) {
  const [expanded, setExpanded] = useState(
    level.status === 'available' ||
    level.status === 'in_progress'
  )

  const [showSpecification, setShowSpecification] = useState(false)

  const project = level.project
  const progress = level.progress.progress_percentage

  const statusLabels = {
    locked: 'Upcoming',
    available: 'Ready to begin',
    in_progress: 'In progress',
    completed: 'Completed',
  }

  // Render assessment indicator
  function indicator(completed: boolean) {
    return (
      <span
        className={`topic-indicator ${
          completed ? 'complete' : 'pending'
        }`}
        aria-label={completed ? 'Complete' : 'Outstanding'}
      >
        {completed ? '✓' : '–'}
      </span>
    )
  }

  return (
    <article className={`curriculum-level-card ${level.status}`}>

      {/* Level heading */}
      <button
        type="button"
        className="curriculum-level-header"
        aria-expanded={expanded}
        onClick={() => setExpanded(previous => !previous)}
      >
        <div className="curriculum-level-number">
          {String(level.level_number).padStart(2, '0')}
        </div>

        <div className="curriculum-level-heading">
          <span>LEVEL {level.level_number}</span>
          <h3>{level.title}</h3>
        </div>

        <span className={`curriculum-level-status ${level.status}`}>
          {statusLabels[level.status]}
        </span>

        <span className="curriculum-expand">
          {expanded ? '−' : '+'}
        </span>
      </button>

      {/* Level progress */}
      <div className="curriculum-level-progress">
        <div className="curriculum-progress-label">
          <span>Level progress</span>
          <strong>{progress}%</strong>
        </div>

        <div
          className="curriculum-progress-track"
          role="progressbar"
          aria-label={`Level ${level.level_number} progress`}
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={progress}
        >
          <div
            className="curriculum-progress-fill"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      {expanded && (
        <div className="curriculum-level-body">

          <p className="curriculum-level-description">
            {level.description}
          </p>

          {/* Learning topics */}
          <section className="curriculum-topics">
            <h4>Learning topics</h4>

            <div className="curriculum-topic-table-wrapper">
              <table className="curriculum-topic-table">
                <thead>
                  <tr>
                    <th>Topic</th>
                    <th>Resources</th>
                    <th>Taught</th>
                    <th>Understood</th>
                    <th>Project</th>
                  </tr>
                </thead>

                <tbody>
                  {level.topics.map(topic => (
                    <tr key={topic.id}>
                      <td>
                        <strong>{topic.title}</strong>

                        <span className="curriculum-topic-category">
                          {topic.category === 'mindset'
                            ? 'Mindset'
                            : 'Technical'}
                        </span>
                      </td>

                      <td>
                        {indicator(topic.resources_completed)}
                      </td>

                      <td>
                        {indicator(topic.theory_taught)}
                      </td>

                      <td>
                        {indicator(topic.understood)}
                      </td>

                      <td>
                        {indicator(topic.project_applied)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          {/* Practical project */}
          {project && (
            <section className="curriculum-project">

              <span className="academy-eyebrow">
                PRACTICAL PROJECT
              </span>

              <h3>{project.title}</h3>
              <p>{project.description}</p>

              <div className="curriculum-project-links">

                <div className="curriculum-project-link">
                  <span>Project specification</span>

                  {project.specification_markdown ? (
                    <button
                      type="button"
                      onClick={() =>
                        setShowSpecification(previous => !previous)
                      }
                    >
                      {showSpecification
                        ? 'Hide specification'
                        : 'View specification'}
                    </button>
                  ) : (
                    <small>Not created</small>
                  )}
                </div>

                <div className="curriculum-project-link">
                  <span>GitHub repository</span>

                  {project.github_url ? (
                    <a
                      href={project.github_url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      Open repository ↗
                    </a>
                  ) : (
                    <small>Not connected</small>
                  )}
                </div>

                <div className="curriculum-project-link">
                  <span>Local application</span>

                  {project.local_url ? (
                    <a
                      href={project.local_url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      Open application ↗
                    </a>
                  ) : (
                    <small>Not configured</small>
                  )}
                </div>

                <div className="curriculum-project-link">
                  <span>Project folder</span>
                  <small>
                    {project.local_path ?? 'Not created'}
                  </small>
                </div>

              </div>

              {showSpecification && (
                <pre className="curriculum-project-specification">
                  {project.specification_markdown}
                </pre>
              )}

            </section>
          )}

          {/* Available learning actions */}
          <div className="curriculum-level-actions">

            {level.status === 'locked' ? (
              <p>Complete the previous level to unlock.</p>

            ) : level.status === 'completed' ? (
              <p>✓ All level requirements completed.</p>

            ) : level.permissions.teaching_only ? (
              <>
                <p>
                  Your project is complete. Finish the
                  outstanding learning requirements to progress.
                </p>

                <button
                  type="button"
                  className="academy-primary-button"
                  disabled
                >
                  Start teaching session
                </button>
              </>

            ) : level.permissions.can_setup_project ? (
              <button
                type="button"
                className="academy-primary-button"
                disabled
              >
                Set up project
              </button>

            ) : level.permissions.can_teach ? (
              <button
                type="button"
                className="academy-primary-button"
                disabled
              >
                {level.permissions.can_continue_build
                  ? 'Continue mentor session'
                  : 'Start mentor session'}
              </button>
            ) : null}

          </div>

        </div>
      )}
    </article>
  )
}