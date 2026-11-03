// Every call to the backend goes through here, so the components never
// contain a URL and the base path changes in one place for deployment.

const BASE = import.meta.env.VITE_API_BASE ?? '/api'

async function request(path, options) {
  const response = await fetch(`${BASE}${path}`, options)
  const body = await response.json().catch(() => null)

  if (!response.ok) {
    // The API returns {error: "..."} for a bad request; show that rather
    // than a status code the buyer cannot act on.
    throw new Error(body?.error ?? `Request failed (${response.status})`)
  }
  return body
}

export function fetchGenres() {
  return request('/genres')
}

export function fetchRecommendations(answers) {
  return request('/recommendations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(answers),
  })
}
