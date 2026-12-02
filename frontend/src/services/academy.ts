// Learner profile fields
export interface LearnerProfile {
  display_name: string
  profile_image_path: string | null
  background: string | null
  technical_knowledge: string | null
  career_objectives: string | null
  areas_of_interest: string | null
  project_ambitions: string | null
  learning_preferences: string | null
  learning_challenges: string | null
}

// Stored learner
export interface Learner extends LearnerProfile {
  id: number
  created_at: string
  updated_at: string
}

const BASE_URL = '/api/academy/learners'

// Shared API request handler
async function request<T>(
  path = '',
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!response.ok) {
    throw new Error(`Academy request failed: ${response.status}`)
  }

  return response.json()
}

// Retrieve all learners
export function getLearners() {
  return request<Learner[]>()
}

// Retrieve individual learner
export function getLearner(id: number) {
  return request<Learner>(`/${id}`)
}

// Create learner
export function createLearner(profile: LearnerProfile) {
  return request<Learner>('', {
    method: 'POST',
    body: JSON.stringify(profile),
  })
}

// Update learner
export function updateLearner(
  id: number,
  profile: LearnerProfile
) {
  return request<Learner>(`/${id}`, {
    method: 'PUT',
    body: JSON.stringify(profile),
  })
}

// Delete learner
export function deleteLearner(id: number) {
  return request<{ deleted: boolean }>(`/${id}`, {
    method: 'DELETE',
  })
}

// Upload learner profile image
export async function uploadLearnerImage(
  file: File
): Promise<string> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch('/api/academy/images', {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    throw new Error('Unable to upload profile image.')
  }

  const result = await response.json()
  return result.image_path
}

// Retrieve persistent learner selection
export async function getSelectedLearner(): Promise<number | null> {
  const response = await fetch('/api/academy/selection')

  if (!response.ok) {
    throw new Error('Unable to retrieve learner selection.')
  }

  const result = await response.json()
  return result.learner_id
}

// Save persistent learner selection
export async function setSelectedLearner(
  learnerId: number | null
): Promise<void> {
  const response = await fetch('/api/academy/selection', {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      learner_id: learnerId,
    }),
  })

  if (!response.ok) {
    throw new Error('Unable to save learner selection.')
  }
}