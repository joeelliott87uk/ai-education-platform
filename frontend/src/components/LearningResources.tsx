import { useLearningResources } from '../hooks/useLearningResources'

import '../styles/LearningResources.css'


interface LearningResourcesProps {
  learnerId: number
  hasActiveCurriculum: boolean
  onProgressChanged?: () => void
}


export default function LearningResources({
  learnerId,
  hasActiveCurriculum,
  onProgressChanged,
}: LearningResourcesProps) {

  const {
    currentResource,
    optionalResources,
    job,
    loading,
    busy,
    discovering,
    error,
    requestDiscovery,
    startResource,
    completeResource,
    skipResource,
  } = useLearningResources(
    learnerId,
    onProgressChanged,
  )

  const discoveryFailed =
    job?.status === 'failed' ||
    job?.status === 'interrupted'


  return (
    <article className="academy-content-card learning-resources">

      {/* Section heading */}
      <span className="academy-eyebrow">
        KNOWLEDGE
      </span>

      <h3>Continue learning</h3>

      <p className="learning-resources-introduction">
        Personalised educational resources selected by Luna
        to support your engineering development.
      </p>


      {/* Loading state */}
      {loading && (
        <div className="learning-resource-empty">
          Loading your learning resources...
        </div>
      )}


      {/* Error message */}
      {error && (
        <div
          className="learning-resource-error"
          role="alert"
        >
          {error}
        </div>
      )}


      {/* Luna's discovery progress */}
      {discovering && (
        <div
          className="learning-discovery-status"
          aria-live="polite"
        >

          <div className="learning-discovery-spinner" />

          <div>
            <strong>Luna is researching</strong>

            <p>
              {job?.progress_message ??
                'Preparing your next learning resource...'}
            </p>

            {Boolean(job?.search_attempts) && (
              <small>
                Search attempt {job?.search_attempts}
              </small>
            )}
          </div>

        </div>
      )}


      {/* Current required learning resource */}
      {!loading && currentResource && (
        <div className="learning-current-resource">

          {/* Video thumbnail */}
          {currentResource.thumbnail_url && (
            <a
              className="learning-video-thumbnail"
              href={currentResource.resource_url}
              target="_blank"
              rel="noopener noreferrer"
              onClick={() => {
                if (currentResource.status === 'assigned') {
                  void startResource(currentResource.id)
                }
              }}
            >
              <img
                src={currentResource.thumbnail_url}
                alt={currentResource.title}
                loading="lazy"
              />

              <span className="learning-video-play">
                ▶
              </span>

              {currentResource.duration_minutes && (
                <span className="learning-video-duration">
                  {currentResource.duration_minutes} min
                </span>
              )}
            </a>
          )}


          {/* Resource details */}
          <div className="learning-resource-details">

            <div className="learning-resource-labels">
              <span className="learning-required-label">
                Required learning
              </span>

              {currentResource.status === 'in_progress' && (
                <span className="learning-in-progress-label">
                  In progress
                </span>
              )}
            </div>

            <h4>{currentResource.title}</h4>

            {currentResource.source_name && (
              <p className="learning-resource-creator">
                {currentResource.source_name}
              </p>
            )}

            {currentResource.topic_title && (
              <div className="learning-resource-topic">
                <span>Learning topic</span>
                <strong>
                  {currentResource.topic_title}
                </strong>
              </div>
            )}


            {/* Personalised recommendation */}
            {currentResource.recommendation_reason && (
              <div className="learning-recommendation">

                <strong>Why Luna chose this</strong>

                <p>
                  {currentResource.recommendation_reason}
                </p>

              </div>
            )}


            {/* Learning actions */}
            <div className="learning-resource-actions">

              <a
                className="learning-watch-button"
                href={currentResource.resource_url}
                target="_blank"
                rel="noopener noreferrer"
                onClick={() => {
                  if (
                    currentResource.status === 'assigned'
                  ) {
                    void startResource(currentResource.id)
                  }
                }}
              >
                ▶ Watch video
              </a>

              <button
                type="button"
                className="learning-complete-button"
                disabled={busy}
                onClick={() =>
                  completeResource(currentResource.id)
                }
              >
                ✓ Mark completed
              </button>

            </div>

          </div>

        </div>
      )}


      {/* Discovery failure */}
      {!loading &&
        !discovering &&
        discoveryFailed &&
        !currentResource && (

          <div className="learning-discovery-failed">

            <strong>Resource discovery interrupted</strong>

            <p>
              Luna needs another attempt to find your
              next educational resource.
            </p>

            <button
              type="button"
              className="academy-primary-button"
              disabled={busy || !hasActiveCurriculum}
              onClick={requestDiscovery}
            >
              {busy ? 'Preparing...' : 'Retry discovery'}
            </button>

          </div>
        )}


      {/* No current resource */}
      {!loading &&
        !discovering &&
        !discoveryFailed &&
        !currentResource && (

          <div className="learning-resource-empty">

            {hasActiveCurriculum ? (
              <>
                <p>
                  No outstanding required learning
                  resources are currently assigned.
                </p>

                {job?.current_stage !== 'not_required' && (
                  <button
                    type="button"
                    className="academy-primary-button"
                    disabled={busy}
                    onClick={requestDiscovery}
                  >
                    {busy
                      ? 'Preparing...'
                      : 'Find next learning resource'}
                  </button>
                )}
              </>
            ) : (
              <p>
                Generate your curriculum to begin
                receiving personalised learning resources.
              </p>
            )}

          </div>
        )}


      {/* Optional educational resources */}
      {!loading && optionalResources.length > 0 && (

        <section className="learning-optional-resources">

          <h4>Additional learning</h4>

          <p>
            Optional resources to deepen your understanding.
          </p>

          {optionalResources.map(resource => (

            <div
              className="learning-optional-resource"
              key={resource.id}
            >

              <span className="learning-optional-type">
                {resource.resource_type.replaceAll('_', ' ')}
              </span>

              <a
                href={resource.resource_url}
                target="_blank"
                rel="noopener noreferrer"
                onClick={() => {
                  if (resource.status === 'assigned') {
                    void startResource(resource.id)
                  }
                }}
              >
                {resource.title} ↗
              </a>

              {resource.recommendation_reason && (
                <p>{resource.recommendation_reason}</p>
              )}

              <div className="learning-optional-actions">

                <button
                  type="button"
                  disabled={busy}
                  onClick={() =>
                    completeResource(resource.id)
                  }
                >
                  Mark completed
                </button>

                <button
                  type="button"
                  disabled={busy}
                  onClick={() =>
                    skipResource(resource.id)
                  }
                >
                  Dismiss
                </button>

              </div>

            </div>

          ))}

        </section>

      )}

    </article>
  )
}