const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export async function request(path: string, init?: RequestInit): Promise<Response> {
  let response: Response

  try {
    response = await fetch(`${apiBaseUrl}${path}`, init)
  } catch (cause) {
    const reason = cause instanceof Error ? ` ${cause.message}` : ''
    throw new Error(`Could not reach the API at ${apiBaseUrl}.${reason} Check that the API is running and CORS is configured.`)
  }

  if (!response.ok) {
    const body = await response.text()
    let detail = body || response.statusText
    try {
      const parsed: unknown = JSON.parse(body)
      if (typeof parsed === 'object' && parsed !== null && 'detail' in parsed) {
        const value = parsed.detail
        detail = typeof value === 'string' ? value : JSON.stringify(value)
      }
    } catch {
      // Keep the response text when the API does not return JSON.
    }
    throw new Error(`API request failed (${response.status}): ${detail}`)
  }

  return response
}
