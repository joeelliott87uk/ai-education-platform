import { useEffect, useState } from 'react'

import LearnerModal from '../components/LearnerModal'
import LearnerSelector from '../components/LearnerSelector'
import CurriculumGenerationModal from '../components/CurriculumGenerationModal'
import CurriculumLevelCard from '../components/CurriculumLevelCard'

import {
  getLearners,
  createLearner,
  updateLearner,
  deleteLearner,
  uploadLearnerImage,
  getSelectedLearner,
  setSelectedLearner,
} from '../services/academy'

import type {
  Learner,
  LearnerProfile,
} from '../services/academy'

import {
  generateCurriculum,
  getGenerationJob,
  getActiveGeneration,
  getCurriculum,
} from '../services/curriculum'

import type {
  GenerationJob,
  Curriculum,
} from '../services/curriculum'

import LearningResources from '../components/LearningResources'

import '../styles/Academy.css'


// Academy dashboard
export default function Academy() {

  // Learner state
  const [learners, setLearners] = useState<Learner[]>([])
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editingLearner, setEditingLearner] = useState<Learner | null>(null)
  const [menuOpen, setMenuOpen] = useState(false)

  // Curriculum state
  const [curriculum, setCurriculum] = useState<Curriculum | null>(null)
  const [generationJob, setGenerationJob] = useState<GenerationJob | null>(null)
  const [generating, setGenerating] = useState(false)
  const [curriculumLoading, setCurriculumLoading] = useState(true)


  // ========================================
  // INITIAL DATA LOADING
  // ========================================

  // Restore learners and saved selection
  useEffect(() => {
    Promise.all([
      getLearners(),
      getSelectedLearner(),
    ])
      .then(([profiles, savedId]) => {
        setLearners(profiles)

        setSelectedId(
          profiles.some(learner => learner.id === savedId)
            ? savedId
            : null
        )
      })
      .catch(() => setError('Unable to load learner profiles.'))
      .finally(() => setLoading(false))
  }, [])


  // Restore curriculum when learner changes
  useEffect(() => {
    let cancelled = false

    setCurriculum(null)
    setGenerationJob(null)
    setCurriculumLoading(true)

    if (selectedId === null) {
      setCurriculumLoading(false)
      return
    }

    Promise.all([
      getCurriculum(selectedId),
      getActiveGeneration(selectedId),
    ])
      .then(([savedCurriculum, activeJob]) => {
        if (cancelled) return

        setCurriculum(savedCurriculum)
        setGenerationJob(activeJob)
      })
      .catch(() => {
        if (!cancelled) {
          setError('Unable to load curriculum.')
        }
      })
      .finally(() => {
        if (!cancelled) {
          setCurriculumLoading(false)
        }
      })

    return () => {
      cancelled = true
    }
  }, [selectedId])


  // Monitor curriculum generation progress
  const activeJobId =
    generationJob?.status === 'pending' ||
    generationJob?.status === 'running'
      ? generationJob.id
      : null

  useEffect(() => {
    if (activeJobId === null) return

    const jobId = activeJobId
    let cancelled = false
    let timer: ReturnType<typeof setTimeout>

    async function poll() {
      try {
        const job = await getGenerationJob(jobId)

        if (cancelled) return

        if (job.status === 'completed') {
          const saved = await getCurriculum(job.learner_id)

          if (cancelled) return

          setCurriculum(saved)
          setGenerationJob(null)
          return
        }

        setGenerationJob(job)

        if (
          job.status === 'pending' ||
          job.status === 'running'
        ) {
          timer = setTimeout(poll, 1500)
        }
      } catch {
        if (!cancelled) {
          timer = setTimeout(poll, 3000)
        }
      }
    }

    timer = setTimeout(poll, 1500)

    return () => {
      cancelled = true
      clearTimeout(timer)
    }
  }, [activeJobId])


  // ========================================
  // LEARNER MANAGEMENT
  // ========================================

  // Currently selected learner
  const selectedLearner = learners.find(
    learner => learner.id === selectedId
  )


  // Change and persist active learner
  async function selectLearner(id: number | null) {
    if (generating || generationJob) return

    try {
      await setSelectedLearner(id)
      setSelectedId(id)
      setMenuOpen(false)
      setError('')
    } catch {
      setError('Unable to save learner selection.')
    }
  }


  // Open add learner modal
  function openAddLearner() {
    setEditingLearner(null)
    setModalOpen(true)
    setMenuOpen(false)
  }


  // Open edit learner modal
  function openEditLearner() {
    if (!selectedLearner) return

    setEditingLearner(selectedLearner)
    setModalOpen(true)
    setMenuOpen(false)
  }


  // Create or update learner
  async function saveLearner(
    profile: LearnerProfile,
    image: File | null
  ) {
    if (image) {
      profile = {
        ...profile,
        profile_image_path: await uploadLearnerImage(image),
      }
    }

    const saved = editingLearner
      ? await updateLearner(editingLearner.id, profile)
      : await createLearner(profile)

    setLearners(previous =>
      editingLearner
        ? previous.map(item =>
            item.id === saved.id ? saved : item
          )
        : [...previous, saved]
    )

    await selectLearner(saved.id)
  }


  // Delete selected learner
  async function removeLearner() {
    if (!selectedLearner) return
    if (generating || generationJob) return

    setMenuOpen(false)

    if (!window.confirm(
      `Delete ${selectedLearner.display_name}'s learner profile?`
    )) return

    try {
      await deleteLearner(selectedLearner.id)

      setLearners(previous =>
        previous.filter(item => item.id !== selectedLearner.id)
      )

      setSelectedId(null)
      setCurriculum(null)
      setError('')
    } catch {
      setError('Unable to delete learner.')
    }
  }


  // ========================================
  // CURRICULUM GENERATION
  // ========================================

  // Start personalised curriculum generation
  async function startGeneration() {
    if (
      !selectedId ||
      generating ||
      generationJob ||
      curriculumLoading ||
      curriculum?.status === 'active'
    ) return

    setGenerating(true)
    setError('')
    setMenuOpen(false)

    try {
      const job = await generateCurriculum(selectedId)

      if (job.status === 'completed') {
        const saved = await getCurriculum(job.learner_id)
        setCurriculum(saved)
        setGenerationJob(null)
      } else {
        setGenerationJob(job)
      }
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : 'Unable to generate curriculum.'
      )
    } finally {
      setGenerating(false)
    }
  }

    // Refresh curriculum after educational progress changes
  async function refreshCurriculumProgress() {

    if (selectedId === null) return

    try {

      const updatedCurriculum = await getCurriculum(
        selectedId
      )

      setCurriculum(previous =>
        previous?.learner_id === updatedCurriculum?.learner_id
          ? updatedCurriculum
          : previous
      )

    } catch {

      setError('Unable to refresh curriculum progress.')

    }

  }

  // ========================================
  // DASHBOARD METRICS
  // ========================================

  const levels = curriculum?.levels ?? []

  const currentLevel = levels.find(
    level =>
      level.status === 'available' ||
      level.status === 'in_progress'
  )

  const completedProjects = levels.filter(
    level => level.project?.status === 'completed'
  ).length

  const understoodTopics = levels.reduce(
    (total, level) =>
      total + level.topics.filter(
        topic => topic.understood
      ).length,
    0
  )


  // ========================================
  // DASHBOARD INTERFACE
  // ========================================

  return (
    <div className="academy-dashboard">
      <div className="academy-container">

        {/* Dashboard heading */}
        <header className="academy-header">
          <div>
            <h1>Academy</h1>
            <p>Your personal engineering education.</p>
          </div>

          <button
            type="button"
            className="academy-primary-button"
            onClick={openAddLearner}
            disabled={generating || generationJob !== null}
          >
            + Add learner
          </button>
        </header>


        {/* Loading and errors */}
        {loading && (
          <p className="academy-status">
            Loading learners...
          </p>
        )}

        {error && (
          <p className="academy-error" role="alert">
            {error}
          </p>
        )}


        {!loading && (
          <>

            {/* Learner selection */}
            <div className="academy-learner-bar">
              <LearnerSelector
                learners={learners}
                selectedId={selectedId}
                onSelect={selectLearner}
              />

              {selectedLearner && (
                <div className="academy-learner-menu">
                  <button
                    type="button"
                    className="academy-menu-trigger"
                    aria-label="Learner options"
                    aria-expanded={menuOpen}
                    disabled={generating || generationJob !== null}
                    onClick={() => setMenuOpen(!menuOpen)}
                  >
                    ⋮
                  </button>

                  {menuOpen && (
                    <div className="academy-menu-dropdown">
                      <button onClick={openEditLearner}>
                        Edit current learner
                      </button>

                      <button onClick={removeLearner}>
                        Delete learner profile
                      </button>
                    </div>
                  )}
                </div>
              )}
            </div>


            {/* Selected learner dashboard */}
            {selectedLearner ? (
              <section className="academy-learner-content">

                {/* Learning overview */}
                <div className="academy-section-heading">
                  <h2>Your learning journey</h2>

                  <p>
                    Develop your knowledge. Build meaningful
                    projects. Become a better engineer.
                  </p>
                </div>


                {/* Progress metrics */}
                <div className="academy-metrics">

                  <article className="academy-metric-card">
                    <span className="academy-metric-label">
                      Current level
                    </span>

                    <strong className="academy-metric-value">
                      {currentLevel?.level_number ?? '—'}
                    </strong>

                    <span className="academy-metric-description">
                      {currentLevel?.title ??
                        (curriculum?.status === 'completed'
                          ? 'Curriculum completed'
                          : 'Awaiting curriculum')}
                    </span>
                  </article>

                  <article className="academy-metric-card">
                    <span className="academy-metric-label">
                      Topics understood
                    </span>

                    <strong className="academy-metric-value">
                      {understoodTopics}
                    </strong>

                    <span className="academy-metric-description">
                      Demonstrated understanding
                    </span>
                  </article>

                  <article className="academy-metric-card">
                    <span className="academy-metric-label">
                      Projects completed
                    </span>

                    <strong className="academy-metric-value">
                      {completedProjects}
                    </strong>

                    <span className="academy-metric-description">
                      Practical experience
                    </span>
                  </article>

                </div>


                {/* Curriculum overview */}
                <article className="academy-curriculum-card">
                  <span className="academy-eyebrow">
                    PERSONALISED EDUCATION
                  </span>

                  <h2>
                    {curriculum
                      ? curriculum.title
                      : 'Build your personal curriculum'}
                  </h2>

                  <p>
                    {curriculum
                      ? curriculum.overview
                      : 'Astra will assess your experience, interests and professional ambitions to create a personalised curriculum that evolves as you develop your engineering skills.'}
                  </p>

                  {curriculum?.status !== 'active' && (
                    <button
                      type="button"
                      className="academy-primary-button"
                      disabled={
                        generating ||
                        curriculumLoading ||
                        generationJob !== null
                      }
                      onClick={startGeneration}
                    >
                      {curriculumLoading
                        ? 'Loading curriculum...'
                        : generating
                          ? 'Preparing...'
                          : curriculum?.status === 'completed'
                            ? 'Regenerate curriculum'
                            : 'Generate curriculum'}
                    </button>
                  )}
                </article>


                {/* Curriculum levels */}
                {curriculum && (
                  <section className="academy-curriculum-levels">
                    <div className="academy-section-heading">
                      <h2>Curriculum levels</h2>

                      <p>
                        Your personalised path towards
                        professional engineering competency.
                      </p>
                    </div>

                    {levels.map(level => (
                      <CurriculumLevelCard
                        key={level.id}
                        level={level}
                      />
                    ))}
                  </section>
                )}


                {/* Learning and assessment */}
                <div className="academy-learning-grid">

                  <LearningResources
                    key={`${selectedLearner.id}-${curriculum?.id ?? 'none'}`}
                    learnerId={selectedLearner.id}
                    hasActiveCurriculum={
                      curriculum?.status === 'active'
                    }
                    onProgressChanged={
                      refreshCurriculumProgress
                    }
                  />

                  <article className="academy-content-card">
                    <span className="academy-eyebrow">
                      DEVELOPMENT
                    </span>

                    <h3>Recent assessments</h3>

                    <p>
                      Review Astra's feedback, demonstrated
                      competencies and opportunities to
                      strengthen your engineering knowledge.
                    </p>

                    <div className="academy-card-empty">
                      No assessments recorded yet.
                    </div>
                  </article>

                </div>

              </section>

            ) : (

              /* Empty Academy dashboard */
              <section className="academy-empty">
                <span className="academy-eyebrow">
                  YOUR NEXT CHAPTER
                </span>

                <h2>Welcome to Academy</h2>

                <p>
                  Create your learner profile and let Astra
                  design an education around your ambitions.
                </p>

                <button
                  type="button"
                  className="academy-primary-button"
                  onClick={openAddLearner}
                >
                  Add new learner
                </button>
              </section>

            )}
          </>
        )}
      </div>


      {/* Curriculum generation lightbox */}
      {generationJob && (
        <CurriculumGenerationModal
          job={generationJob}
          onClose={() => setGenerationJob(null)}
        />
      )}


      {/* Add and edit learner modal */}
      {modalOpen && (
        <LearnerModal
          learner={editingLearner}
          onClose={() => setModalOpen(false)}
          onSave={saveLearner}
        />
      )}

    </div>
  )
}