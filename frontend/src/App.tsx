import { useEffect, useState } from 'react'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

interface HealthResponse {
  status: string
  service: string
  environment: string
  version: string
  time: string
}

type Status = 'loading' | 'ok' | 'error'

export default function App() {
  const [status, setStatus] = useState<Status>('loading')
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetch(`${API_BASE_URL}/api/v1/health`)
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`)
        return response.json() as Promise<HealthResponse>
      })
      .then((data) => {
        setHealth(data)
        setStatus('ok')
      })
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : 'Unknown error')
        setStatus('error')
      })
  }, [])

  return (
    <main>
      <h1>AI-Powered Online Assignment &amp; Assessment Platform</h1>
      <p>Phase 1 foundation &mdash; frontend and backend wiring check.</p>

      <section>
        <h2>Backend status</h2>
        {status === 'loading' && <p>Checking {API_BASE_URL} ...</p>}
        {status === 'ok' && health && (
          <ul>
            <li>status: {health.status}</li>
            <li>service: {health.service}</li>
            <li>environment: {health.environment}</li>
            <li>version: {health.version}</li>
          </ul>
        )}
        {status === 'error' && (
          <p>
            Could not reach the backend at {API_BASE_URL}. {error}
          </p>
        )}
      </section>
    </main>
  )
}
