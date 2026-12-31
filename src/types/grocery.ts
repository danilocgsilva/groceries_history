export interface Grocery {
  id: number
  name: string
  created_at: string
  updated_at: string | null
}

export interface GroceryInput {
  name: string
}
