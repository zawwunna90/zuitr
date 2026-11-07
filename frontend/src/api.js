// Every call to the backend goes through here, so the components never contain a URL and the base path changes in one place for deployment.

const BASE = import.meta.env.VITE_API_BASE ?? '/api' // check backend server

// helper function for call backend server
async function request(path, options) {
  const response = await fetch(`${BASE}${path}`, options) // this will wait until server replies
  const body = await response.json().catch(() => null)

  if (!response.ok) {
    // The API returns {error: "..."} for a bad request. For instance, Invalid budget
    throw new Error(body?.error ?? `Request failed (${response.status})`)
  }
  return body
}

// get request for genres
export function fetchGenres() {
  return request('/genres')
}

// post request for recommendations
export function fetchRecommendations(answers) {
  return request('/recommendations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(answers),
  })
}
