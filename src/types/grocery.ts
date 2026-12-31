export interface Grocery {
  id: number
  name: string
  created_at: string
  updated_at: string | null
}

export interface GroceryInput {
  name: string
}

export interface GroceryItem {
  id: number
  grocery_id: number
  name: string
}

export interface GroceryItemInput {
  name: string
}
