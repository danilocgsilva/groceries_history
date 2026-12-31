import { createRouter, createWebHistory } from 'vue-router'

import GroceryEditPage from './components/GroceryEditPage.vue'
import GroceriesPage from './components/GroceriesPage.vue'

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: { name: 'groceries' },
    },
    {
      path: '/groceries',
      name: 'groceries',
      component: GroceriesPage,
    },
    {
      path: '/groceries/:groceryId',
      name: 'grocery-edit',
      component: GroceryEditPage,
      props: (route) => ({ groceryId: Number(route.params.groceryId) }),
      beforeEnter: (route) => {
        const groceryId = Number(route.params.groceryId)
        if (!Number.isSafeInteger(groceryId) || groceryId < 1) {
          return { name: 'groceries' }
        }
      },
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: { name: 'groceries' },
    },
  ],
})
