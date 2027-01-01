import { request } from './api'
import type { Market, MarketInput } from '../types/market'

export async function getMarkets(): Promise<Market[]> {
  const response = await request('/markets/')
  return (await response.json()) as Market[]
}

export async function getMarket(id: number): Promise<Market> {
  const response = await request(`/markets/${id}`)
  return (await response.json()) as Market
}

export async function createMarket(input: MarketInput): Promise<Market> {
  const response = await request('/markets/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  })
  return (await response.json()) as Market
}

export async function updateMarket(id: number, input: MarketInput): Promise<Market> {
  const response = await request(`/markets/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  })
  return (await response.json()) as Market
}

export async function deleteMarket(id: number): Promise<void> {
  await request(`/markets/${id}`, { method: 'DELETE' })
}
