import { defineStore } from 'pinia'

export const useNavigationStore = defineStore('navigation', {
  state: () => ({
    selectedGroceryId: null as number | null,
  }),
  actions: {
    selectGrocery(groceryId: number) {
      this.selectedGroceryId = groceryId
    },
    clearSelectedGrocery() {
      this.selectedGroceryId = null
    },
  },
})
