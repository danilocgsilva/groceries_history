import { request } from './api'
import type { Family, FamilyInput } from '../types/family'

export async function getFamilies(): Promise<Family[]> {
  const response = await request('/families/')
  return (await response.json()) as Family[]
}

export async function getFamily(id: number): Promise<Family> {
  const response = await request(`/families/${id}`)
  return (await response.json()) as Family
}

export async function createFamily(input: FamilyInput): Promise<Family> {
  const response = await request('/families/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  })
  return (await response.json()) as Family
}

export async function updateFamily(id: number, input: FamilyInput): Promise<Family> {
  const response = await request(`/families/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  })
  return (await response.json()) as Family
}

export async function deleteFamily(id: number): Promise<void> {
  await request(`/families/${id}`, { method: 'DELETE' })
}
