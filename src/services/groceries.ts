import type {
  Grocery,
  GroceryInput,
  GroceryItem,
  GroceryItemInput,
} from '../types/grocery'

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

async function request(path: string, init?: RequestInit): Promise<Response> {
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

export async function getGroceries(): Promise<Grocery[]> {
  const response = await request('/groceries/')
  return (await response.json()) as Grocery[]
}

export async function getGrocery(id: number): Promise<Grocery> {
  const response = await request(`/groceries/${id}`)
  return (await response.json()) as Grocery
}

export async function createGrocery(input: GroceryInput): Promise<Grocery> {
  const response = await request('/groceries/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  })
  return (await response.json()) as Grocery
}

export async function updateGrocery(id: number, input: GroceryInput): Promise<Grocery> {
  const response = await request(`/groceries/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  })
  return (await response.json()) as Grocery
}

export async function deleteGrocery(id: number): Promise<void> {
  await request(`/groceries/${id}`, { method: 'DELETE' })
}

export async function getGroceryItems(groceryId: number): Promise<GroceryItem[]> {
  const response = await request(`/groceries/${groceryId}/items/`)
  return (await response.json()) as GroceryItem[]
}

export async function createGroceryItem(
  groceryId: number,
  input: GroceryItemInput,
): Promise<GroceryItem> {
  const response = await request(`/groceries/${groceryId}/items/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  })
  return (await response.json()) as GroceryItem
}

export async function updateGroceryItem(
  groceryId: number,
  itemId: number,
  input: GroceryItemInput,
): Promise<GroceryItem> {
  const response = await request(`/groceries/${groceryId}/items/${itemId}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  })
  return (await response.json()) as GroceryItem
}

export async function deleteGroceryItem(
  groceryId: number,
  itemId: number,
): Promise<void> {
  await request(`/groceries/${groceryId}/items/${itemId}`, { method: 'DELETE' })
}
