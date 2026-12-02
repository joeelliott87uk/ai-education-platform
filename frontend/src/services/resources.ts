// Educational resource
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

  status:
    | 'assigned'
    | 'in_progress'
    | 'completed'
    | 'skipped'

  assigned_by: 'astra' | 'learning_assistant'

  assignment_reason:
    | 'curriculum'
    | 'knowledge_gap'
    | 'additional_reading'

  position: number
  assigned_at: string
  started_at: string | null
  completed_at: string | null

  topic_title?: string
  level_number?: number
  level_title?: string
}


// Luna's resource discovery job
export interface ResourceDiscoveryJob {
  id: number
  learner_id: number
  topic_id: number | null
  resource_id: number | null

  trigger_type:
    | 'curriculum_generated'
    | 'resource_completed'
    | 'knowledge_gap'
    | 'curriculum_revised'
    | 'level_unlocked'
    | 'manual_retry'

  status:
    | 'pending'
    | 'running'
    | 'completed'
    | 'failed'
    | 'interrupted'

  current_stage: string | null
  progress_message: string | null
  search_attempts: number
  selection_reason: string | null
  error_message: string | null

  started_at: string | null
  completed_at: string | null
  created_at: string
  updated_at: string
}


// Learner's resource dashboard
export interface ResourceDashboard {
  learner_id: number
  current_resource: LearningResource | null
  optional_resources: LearningResource[]
  discovery_job: ResourceDiscoveryJob | null
}


// Resource completion response
export interface ResourceCompletion {
  resource: LearningResource
  discovery_job: ResourceDiscoveryJob | null
}


// Shared API request
async function request<T>(
  path: string,
  options?: RequestInit,
): Promise<T> {

  const response = await fetch(
    `/api/academy${path}`,
    {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    },
  )

  if (!response.ok) {

    const error = await response
      .json()
      .catch(() => null)

    throw new Error(
      typeof error?.detail === 'string'
        ? error.detail
        : `Resource request failed: ${response.status}`
    )
  }

  return response.json()
}


// Retrieve current educational resources
export function getResourceDashboard(
  learnerId: number,
) {
  return request<ResourceDashboard>(
    `/learners/${learnerId}/resources`
  )
}


// Request resource discovery
export function discoverResource(
  learnerId: number,
) {
  return request<ResourceDiscoveryJob | null>(
    `/learners/${learnerId}/resources/discover`,
    {
      method: 'POST',
    },
  )
}


// Retrieve Luna's discovery progress
export function getResourceDiscoveryJob(
  jobId: number,
) {
  return request<ResourceDiscoveryJob>(
    `/resource-jobs/${jobId}`
  )
}


// Start an educational resource
export function startLearningResource(
  learnerId: number,
  resourceId: number,
) {
  return request<LearningResource>(
    `/learners/${learnerId}/resources/${resourceId}/start`,
    {
      method: 'POST',
    },
  )
}


// Complete an educational resource
export function completeLearningResource(
  learnerId: number,
  resourceId: number,
) {
  return request<ResourceCompletion>(
    `/learners/${learnerId}/resources/${resourceId}/complete`,
    {
      method: 'POST',
    },
  )
}


// Skip optional educational material
export function skipLearningResource(
  learnerId: number,
  resourceId: number,
) {
  return request<LearningResource>(
    `/learners/${learnerId}/resources/${resourceId}/skip`,
    {
      method: 'POST',
    },
  )
}