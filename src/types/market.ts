export interface Market {
  id: number
  name: string
  description: string | null
  created_at: string
  updated_at: string | null
}

export interface MarketInput {
  name: string
  description?: string | null
}
