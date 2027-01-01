<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, RouterView } from 'vue-router'
import { useTheme } from 'vuetify'

const theme = useTheme()
const themeStorageKey = 'grocer-theme'
const savedTheme = localStorage.getItem(themeStorageKey)
if (savedTheme === 'grocerDark') void theme.change(savedTheme, false)
const isDarkTheme = computed(() => theme.global.name.value === 'grocerDark')

async function toggleTheme() {
  const nextTheme = isDarkTheme.value ? 'grocer' : 'grocerDark'
  await theme.change(nextTheme)
  localStorage.setItem(themeStorageKey, nextTheme)
}
</script>

<template>
  <v-app>
    <v-app-bar color="background" flat height="76">
      <v-container class="page-container d-flex align-center justify-space-between">
        <RouterLink class="brand-link" to="/groceries" aria-label="Grocer home">
          <v-avatar color="primary" size="38">
            <v-icon icon="mdi-leaf" color="white" />
          </v-avatar>
          <span class="text-h6 font-weight-bold">grocer<span class="text-primary">.</span></span>
        </RouterLink>
        <div class="d-flex align-center ga-2">
          <nav class="d-none d-md-flex align-center ga-1" aria-label="Main navigation">
            <v-btn :to="{ name: 'groceries' }" exact variant="text">Groceries</v-btn>
            <v-btn :to="{ name: 'families' }" exact variant="text">Families</v-btn>
          </nav>
          <v-menu>
            <template #activator="{ props: menuProps }">
              <v-btn
                class="d-md-none"
                v-bind="menuProps"
                aria-label="Open navigation menu"
                icon="mdi-menu"
                variant="text"
              />
            </template>
            <v-list density="compact">
              <v-list-item
                :to="{ name: 'groceries' }"
                prepend-icon="mdi-cart-outline"
                title="Groceries"
              />
              <v-list-item
                :to="{ name: 'families' }"
                prepend-icon="mdi-account-group-outline"
                title="Families"
              />
            </v-list>
          </v-menu>
          <v-chip color="primary" prepend-icon="mdi-format-list-checks" size="small" variant="tonal">
            Your pantry, in good order
          </v-chip>
          <v-btn
            :aria-label="isDarkTheme ? 'Switch to light theme' : 'Switch to dark theme'"
            :aria-pressed="isDarkTheme"
            :icon="isDarkTheme ? 'mdi-weather-sunny' : 'mdi-weather-night'"
            :title="isDarkTheme ? 'Switch to light theme' : 'Switch to dark theme'"
            color="primary"
            variant="text"
            @click="toggleTheme"
          />
        </div>
      </v-container>
    </v-app-bar>
    <v-main>
      <RouterView />
    </v-main>
  </v-app>
</template>
