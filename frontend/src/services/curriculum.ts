// Curriculum generation job
export interface GenerationJob {
  id: number
  learner_id: number
  curriculum_id: number | null
  generation_type: 'initial' | 'regeneration'
  status:
    | 'pending'
    | 'running'
    | 'completed'
    | 'failed'
    | 'interrupted'
  current_stage: string | null
  progress_percentage: number
  progress_message: string | null
  estimated_seconds_remaining: number | null
  error_message: string | null
}

// Shared curriculum API request
async function request<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`/api/academy${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!response.ok) {
    const error = await response.json().catch(() => null)

    throw new Error(
      typeof error?.detail === 'string'
        ? error.detail
        : `Curriculum request failed: ${response.status}`
    )
  }

  return response.json()
}

// Start curriculum generation
export function generateCurriculum(learnerId: number) {
  return request<GenerationJob>(
    `/learners/${learnerId}/curriculum/generate`,
    { method: 'POST' }
  )
}

// Retrieve generation progress
export function getGenerationJob(jobId: number) {
  return request<GenerationJob>(
    `/generation/${jobId}`
  )
}

// Restore an ongoing generation job
export function getActiveGeneration(learnerId: number) {
  return request<GenerationJob | null>(
    `/learners/${learnerId}/generation`
  )
}

// Learning resource
export interface LearningResource {
  id: number
  topic_id: number
  title: string
  description: string | null
  source_name: string | null
  resource_url: string
  thumbnail_url: string | null
  resource_type:
    | 'video'
    | 'article'
    | 'documentation'
    | 'research_paper'
    | 'book'
  duration_minutes: number | null
  recommendation_reason: string | null
  is_required: boolean | number
  status: 'assigned' | 'in_progress' | 'completed' | 'skipped'
}

// Curriculum learning topic
export interface CurriculumTopic {
  id: number
  position: number
  title: string
  description: string
  category: 'technical' | 'mindset'
  learning_objectives: string
  assessment_criteria: string
  practical_application: string

  resources: LearningResource[]
  resources_completed: boolean
  theory_taught: boolean
  understood: boolean
  project_applied: boolean
}

// Practical engineering project
export interface CurriculumProject {
  id: number
  project_id: number | null
  title: string
  description: string
  purpose: string
  technical_requirements: string
  acceptance_criteria: string
  technology_stack: string[] | string

  specification_markdown: string | null
  local_path: string | null
  local_url: string | null
  github_url: string | null

  status:
    | 'not_started'
    | 'setting_up'
    | 'setup_failed'
    | 'ready'
    | 'in_progress'
    | 'completed'
}

// Calculated level progress
export interface LevelProgress {
  progress_percentage: number
  completed_requirements: number
  total_requirements: number
  project_completed: boolean
  eligible_for_completion: boolean
}

// Permitted level activities
export interface LevelPermissions {
  can_teach: boolean
  can_setup_project: boolean
  can_start_build: boolean
  can_continue_build: boolean
  can_replace_project: boolean
  can_complete_level: boolean
  teaching_only: boolean
}

// Individual curriculum level
export interface CurriculumLevel {
  id: number
  level_number: number
  title: string
  description: string
  learning_objectives: string

  status:
    | 'locked'
    | 'available'
    | 'in_progress'
    | 'completed'

  topics: CurriculumTopic[]
  project: CurriculumProject | null
  progress: LevelProgress
  permissions: LevelPermissions
}

// Complete curriculum
export interface Curriculum {
  id: number
  learner_id: number
  version: number
  title: string
  overview: string | null

  status:
    | 'draft'
    | 'active'
    | 'completed'
    | 'superseded'

  levels: CurriculumLevel[]
}

// Retrieve learner curriculum
export function getCurriculum(learnerId: number) {
  return request<Curriculum | null>(
    `/learners/${learnerId}/curriculum`
  )
}