export interface Grocery {
  id: number
  name: string
  category: string
  quantity: number
  price: number
  created_at: string
  updated_at: string | null
}

export interface GroceryInput {
  name: string
  category: string
  quantity: number
  price: number
}
