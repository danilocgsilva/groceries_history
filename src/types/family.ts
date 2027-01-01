export interface Family {
  id: number
  name: string
  created_at: string
  updated_at: string | null
}

export interface FamilyInput {
  name: string
}
