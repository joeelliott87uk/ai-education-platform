import { useState } from 'react'
import type { Learner } from '../services/academy'

interface LearnerSelectorProps {
  learners: Learner[]
  selectedId: number | null
  onSelect: (id: number | null) => Promise<void>
}

// Learner profile dropdown
export default function LearnerSelector({
  learners,
  selectedId,
  onSelect,
}: LearnerSelectorProps) {
  const [open, setOpen] = useState(false)
  const [selecting, setSelecting] = useState(false)

  const selected = learners.find(
    learner => learner.id === selectedId
  )

  // Change active learner
  async function select(id: number) {
    setSelecting(true)
    setOpen(false)

    try {
      await onSelect(id)
    } finally {
      setSelecting(false)
    }
  }

  // Render learner identity
  function renderLearner(learner: Learner) {
    return (
      <>
        {learner.profile_image_path ? (
          <img
            className="learner-avatar"
            src={learner.profile_image_path}
            alt=""
          />
        ) : (
          <span className="learner-avatar learner-initial">
            {learner.display_name.charAt(0).toUpperCase()}
          </span>
        )}

        <span className="learner-identity">
          <strong>{learner.display_name}</strong>
          <small>Curriculum not generated</small>
        </span>
      </>
    )
  }

  return (
    <div className="learner-selector">
      <button
        type="button"
        className="learner-selector-trigger"
        disabled={learners.length === 0 || selecting}
        aria-expanded={open}
        onClick={() => setOpen(previous => !previous)}
      >
        {selected ? (
          renderLearner(selected)
        ) : (
          <span>
            {learners.length === 0
              ? 'No learner profiles'
              : 'Select learner'}
          </span>
        )}

        <span className="learner-selector-arrow">⌄</span>
      </button>

      {open && (
        <div className="learner-selector-dropdown">
          {learners.map(learner => (
            <button
              type="button"
              key={learner.id}
              className={`learner-selector-option ${
                learner.id === selectedId ? 'selected' : ''
              }`}
              onClick={() => select(learner.id)}
            >
              {renderLearner(learner)}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}