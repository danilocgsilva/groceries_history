import { createRouter, createWebHistory } from 'vue-router'

import FamiliesPage from './components/FamiliesPage.vue'
import FamilyEditPage from './components/FamilyEditPage.vue'
import GroceryEditPage from './components/GroceryEditPage.vue'
import GroceriesPage from './components/GroceriesPage.vue'
import MarketEditPage from './components/MarketEditPage.vue'
import MarketsPage from './components/MarketsPage.vue'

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
      path: '/families',
      name: 'families',
      component: FamiliesPage,
    },
    {
      path: '/families/:familyId',
      name: 'family-edit',
      component: FamilyEditPage,
      props: (route) => ({ familyId: Number(route.params.familyId) }),
      beforeEnter: (route) => {
        const familyId = Number(route.params.familyId)
        if (!Number.isSafeInteger(familyId) || familyId < 1) {
          return { name: 'families' }
        }
      },
    },
    {
      path: '/markets',
      name: 'markets',
      component: MarketsPage,
    },
    {
      path: '/markets/:marketId',
      name: 'market-edit',
      component: MarketEditPage,
      props: (route) => ({ marketId: Number(route.params.marketId) }),
      beforeEnter: (route) => {
        const marketId = Number(route.params.marketId)
        if (!Number.isSafeInteger(marketId) || marketId < 1) {
          return { name: 'markets' }
        }
      },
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
