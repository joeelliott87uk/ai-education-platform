import { useEffect, useState } from 'react'

import {
  getResourceDashboard,
  discoverResource,
  getResourceDiscoveryJob,
  startLearningResource,
  completeLearningResource,
  skipLearningResource,
} from '../services/resources'

import type {
  ResourceDashboard,
  ResourceDiscoveryJob,
} from '../services/resources'


export function useLearningResources(
  learnerId: number | null,
  onProgressChanged?: () => void,
) {

  // Resource state
  const [dashboard, setDashboard] =
    useState<ResourceDashboard | null>(null)

  const [job, setJob] =
    useState<ResourceDiscoveryJob | null>(null)

  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')


  // ========================================
  // RESTORE LEARNING RESOURCES
  // ========================================

  useEffect(() => {

    let cancelled = false

    setDashboard(null)
    setJob(null)
    setError('')
    setLoading(true)

    if (learnerId === null) {
      setLoading(false)
      return
    }

    getResourceDashboard(learnerId)
      .then(result => {

        if (cancelled) return

        setDashboard(result)
        setJob(result.discovery_job)

      })
      .catch(() => {

        if (!cancelled) {
          setError('Unable to load learning resources.')
        }

      })
      .finally(() => {

        if (!cancelled) {
          setLoading(false)
        }

      })

    return () => {
      cancelled = true
    }

  }, [learnerId])


  // ========================================
  // DISCOVERY JOB POLLING
  // ========================================

  const activeJobId =
    job?.status === 'pending' ||
    job?.status === 'running'
      ? job.id
      : null

  const discovering = activeJobId !== null


  useEffect(() => {

    if (
      activeJobId === null ||
      learnerId === null
    ) return

    let cancelled = false
    let timer: ReturnType<typeof setTimeout>

    const jobId = activeJobId
    const currentLearnerId = learnerId

    async function poll() {

      try {

        const latestJob =
          await getResourceDiscoveryJob(jobId)

        if (cancelled) return

        if (
          latestJob.status === 'pending' ||
          latestJob.status === 'running'
        ) {

          setJob(latestJob)

          timer = setTimeout(poll, 2000)

          return
        }

        // Refresh resources after discovery finishes
        const result = await getResourceDashboard(
          currentLearnerId
        )

        if (cancelled) return

        setDashboard(result)
        setJob(result.discovery_job)
        setError('')

      } catch {

        if (!cancelled) {

          timer = setTimeout(poll, 4000)

        }

      }

    }

    timer = setTimeout(poll, 2000)

    return () => {

      cancelled = true
      clearTimeout(timer)

    }

  }, [activeJobId, learnerId])


  // ========================================
  // REFRESH LEARNING DASHBOARD
  // ========================================

  async function refreshResources() {

    if (learnerId === null) return

    const result = await getResourceDashboard(
      learnerId
    )

    setDashboard(result)
    setJob(result.discovery_job)

  }


  // ========================================
  // REQUEST RESOURCE DISCOVERY
  // ========================================

  async function requestDiscovery() {

    if (
      learnerId === null ||
      busy ||
      discovering ||
      loading
    ) return

    setBusy(true)
    setError('')

    try {

      const discoveryJob = await discoverResource(
        learnerId
      )

      setJob(discoveryJob)

      if (!discoveryJob) {

        await refreshResources()

      }

    } catch (error) {

      setError(
        error instanceof Error
          ? error.message
          : 'Unable to start resource discovery.'
      )

    } finally {

      setBusy(false)

    }

  }


  // ========================================
  // START LEARNING RESOURCE
  // ========================================

  async function startResource(resourceId: number) {

    if (learnerId === null || busy) return

    setBusy(true)
    setError('')

    try {

      await startLearningResource(
        learnerId,
        resourceId
      )

      await refreshResources()

    } catch (error) {

      setError(
        error instanceof Error
          ? error.message
          : 'Unable to start learning resource.'
      )

    } finally {

      setBusy(false)

    }

  }


  // ========================================
  // COMPLETE LEARNING RESOURCE
  // ========================================

  async function completeResource(resourceId: number) {

    if (learnerId === null || busy) return

    setBusy(true)
    setError('')

    try {

      const result = await completeLearningResource(
        learnerId,
        resourceId
      )

      setJob(result.discovery_job)

      await refreshResources()

      // Notify Academy that curriculum progress changed
      onProgressChanged?.()

    } catch (error) {

      setError(
        error instanceof Error
          ? error.message
          : 'Unable to complete learning resource.'
      )

    } finally {

      setBusy(false)

    }

  }


  // ========================================
  // SKIP OPTIONAL RESOURCE
  // ========================================

  async function skipResource(resourceId: number) {

    if (learnerId === null || busy) return

    setBusy(true)
    setError('')

    try {

      await skipLearningResource(
        learnerId,
        resourceId
      )

      await refreshResources()

    } catch (error) {

      setError(
        error instanceof Error
          ? error.message
          : 'Unable to skip learning resource.'
      )

    } finally {

      setBusy(false)

    }

  }


  // ========================================
  // PUBLIC HOOK INTERFACE
  // ========================================

  return {

    currentResource:
      dashboard?.current_resource ?? null,

    optionalResources:
      dashboard?.optional_resources ?? [],

    job,

    loading,
    busy,
    discovering,
    error,

    requestDiscovery,
    startResource,
    completeResource,
    skipResource,
    refreshResources,

  }

}