import type {
  Grocery,
  GroceryInput,
  GroceryItem,
  GroceryItemInput,
} from '../types/grocery'
import { request } from './api'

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
