import type { GenerationJob } from '../services/curriculum'
import '../styles/CurriculumGenerationModal.css'

interface CurriculumGenerationModalProps {
  job: GenerationJob
  onClose: () => void
}

// Curriculum generation progress window
export default function CurriculumGenerationModal({
  job,
  onClose,
}: CurriculumGenerationModalProps) {
  const failed = job.status === 'failed'
  const interrupted = job.status === 'interrupted'
  const finished = job.status === 'completed'
  const stopped = failed || interrupted

  // Format estimated remaining time
  function formatEta(seconds: number | null) {
    if (seconds === null) return 'Calculating estimate...'
    if (seconds === 0) return 'Finishing up...'

    const minutes = Math.floor(seconds / 60)
    const remaining = seconds % 60

    return minutes > 0
      ? `${minutes}m ${remaining}s remaining`
      : `${remaining}s remaining`
  }

  return (
    <div className="curriculum-generation-overlay">
      <section
        className="curriculum-generation-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="generation-title"
      >
        {/* Generation indicator */}
        <div className="generation-indicator">
          {stopped ? (
            <span className="generation-failure">!</span>
          ) : finished ? (
            <span className="generation-success">✓</span>
          ) : (
            <div className="generation-spinner" />
          )}
        </div>

        {/* Heading */}
        <h2 id="generation-title">
          {stopped
            ? 'Generation interrupted'
            : finished
              ? 'Your curriculum is ready'
              : 'Designing your curriculum'}
        </h2>

        <p className="generation-description">
          {stopped
            ? 'Your learner profile remains safe.'
            : 'Astra is preparing your personalised engineering education.'}
        </p>

        {/* Progress information */}
        <div className="generation-progress-heading">
          <strong>{job.progress_percentage}%</strong>

          {!stopped && !finished && (
            <span>
              {formatEta(job.estimated_seconds_remaining)}
            </span>
          )}
        </div>

        {/* Progress bar */}
        <div
          className="generation-progress-track"
          role="progressbar"
          aria-label="Curriculum generation progress"
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={job.progress_percentage}
        >
          <div
            className={`generation-progress-fill ${
              stopped ? 'failed' : ''
            }`}
            style={{
              width: `${job.progress_percentage}%`,
            }}
          />
        </div>

        {/* Live status message */}
        <p
          className="generation-status-message"
          aria-live="polite"
        >
          {job.progress_message ?? 'Preparing generation...'}
        </p>

        {/* Failure information */}
        {stopped && (
          <>
            <div className="generation-error" role="alert">
              {job.error_message ??
                'Generation stopped before completion.'}
            </div>

            <button
              type="button"
              className="generation-close-button"
              onClick={onClose}
            >
              Close
            </button>
          </>
        )}

        {!stopped && !finished && (
          <p className="generation-footer">
            Your progress is saved automatically.
          </p>
        )}
      </section>
    </div>
  )
}