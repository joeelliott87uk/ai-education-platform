import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import ImageDropzone from './ImageDropzone'
import type { Learner, LearnerProfile } from '../services/academy'

interface LearnerModalProps {
  learner: Learner | null
  onClose: () => void
  onSave: (profile: LearnerProfile, image: File | null) => Promise<void>
}

// Empty learner profile
const emptyProfile: LearnerProfile = {
  display_name: '',
  profile_image_path: null,
  background: '',
  technical_knowledge: '',
  career_objectives: '',
  areas_of_interest: '',
  project_ambitions: '',
  learning_preferences: '',
  learning_challenges: '',
}

// Profile form fields
const fields = [
  {
    key: 'background',
    label: 'Professional background',
    placeholder: 'Tell Astra about your experience.',
  },
  {
    key: 'technical_knowledge',
    label: 'Current technical knowledge',
    placeholder: 'Languages, frameworks, tools and existing skills.',
  },
  {
    key: 'career_objectives',
    label: 'Career objectives',
    placeholder: 'What do you want to achieve professionally?',
  },
  {
    key: 'areas_of_interest',
    label: 'Areas of interest',
    placeholder: 'LLM architecture, image models, automation...',
  },
  {
    key: 'project_ambitions',
    label: 'Project ambitions',
    placeholder: 'What real-world systems would you like to build?',
  },
  {
    key: 'learning_preferences',
    label: 'Learning preferences',
    placeholder: 'How do you learn most effectively?',
  },
  {
    key: 'learning_challenges',
    label: 'Learning challenges',
    placeholder: 'What makes learning difficult for you?',
  },
] as const

export default function LearnerModal({
  learner,
  onClose,
  onSave,
}: LearnerModalProps) {
  const [profile, setProfile] = useState<LearnerProfile>(
    learner ?? emptyProfile
  )

  const [image, setImage] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(
    learner?.profile_image_path ?? null
  )
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  // Generate and release temporary image previews
  useEffect(() => {
    if (!image) return

    const url = URL.createObjectURL(image)
    setPreview(url)

    return () => URL.revokeObjectURL(url)
  }, [image])

  // Update profile field
  function updateField(
    field: keyof LearnerProfile,
    value: string | null
  ) {
    setProfile(previous => ({
      ...previous,
      [field]: value,
    }))
  }

  // Save learner
  async function handleSubmit(event: FormEvent) {
    event.preventDefault()

    if (!profile.display_name.trim()) {
      setError('Please enter a learner name.')
      return
    }

    setSaving(true)
    setError('')

    try {
      await onSave(
        {
          ...profile,
          display_name: profile.display_name.trim(),
        },
        image
      )
      onClose()
    } catch {
      setError('Unable to save learner profile.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div
      className="learner-modal-overlay"
      onClick={() => !saving && onClose()}
    >
      <section
        className="learner-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="learner-modal-title"
        onClick={event => event.stopPropagation()}
      >
        <header className="learner-modal-header">
          <h2 id="learner-modal-title">
            {learner ? 'Edit learner' : 'Add new learner'}
          </h2>

          <button
            type="button"
            onClick={onClose}
            disabled={saving}
            aria-label="Close"
          >
            ×
          </button>
        </header>

        <form onSubmit={handleSubmit}>
          <fieldset disabled={saving}>
            <ImageDropzone
              preview={preview}
              onChange={setImage}
              onRemove={() => {
                setImage(null)
                setPreview(null)
                updateField('profile_image_path', null)
              }}
            />

            <label>
              Learner name
              <input
                value={profile.display_name}
                onChange={event =>
                  updateField('display_name', event.target.value)
                }
                required
                maxLength={255}
              />
            </label>

            {fields.map(field => (
              <label key={field.key}>
                {field.label}
                <textarea
                  value={profile[field.key] ?? ''}
                  placeholder={field.placeholder}
                  onChange={event =>
                    updateField(field.key, event.target.value)
                  }
                  rows={3}
                />
              </label>
            ))}
          </fieldset>

          {error && <p role="alert">{error}</p>}

          <footer className="learner-modal-footer">
            <button
              type="button"
              onClick={onClose}
              disabled={saving}
            >
              Cancel
            </button>

            <button type="submit" disabled={saving}>
              {saving
                ? 'Saving...'
                : learner
                  ? 'Save changes'
                  : 'Add learner'}
            </button>
          </footer>
        </form>
      </section>
    </div>
  )
}