export interface Project {
  id: number
  name: string
  description: string | null
}

export interface ProjectPlan {
  id: number
  version: number
  content: string
  status: string
  created_at: string
}

export interface Stage {
  id: number
  title: string
  description: string | null
  position: number
  completion_criteria: string | null
  status: string
}

export interface PlanResponse {
  project: Project
  plan: ProjectPlan
  stages: Stage[]
}

export async function getProjects(
  signal?: AbortSignal
): Promise<Project[]> {
  const response = await fetch(
    '/api/projects/',
    { signal }
  )

  if (!response.ok) {
    throw new Error(
      `Unable to retrieve projects: ${response.status}`
    )
  }

  return response.json()
}

export async function getProjectPlan(
  projectId: number,
  signal?: AbortSignal
): Promise<PlanResponse | null> {
  const response = await fetch(
    `/api/projects/${projectId}/plan`,
    { signal }
  )

  if (response.status === 404) {
    const error = await response.json()

    if (error.detail === 'No active plan found') {
      return null
    }
  }

  if (!response.ok) {
    throw new Error(
      `Unable to retrieve project plan: ${response.status}`
    )
  }

  return response.json()
}
