export interface Market {
  id: number
  name: string
  created_at: string
  updated_at: string | null
}

export interface MarketInput {
  name: string
}
