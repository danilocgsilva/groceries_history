<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { useNavigationStore } from '../stores/navigation'
import {
  createGrocery,
  deleteGrocery,
  getGroceries,
} from '../services/groceries'
import type { Grocery, GroceryInput } from '../types/grocery'

const router = useRouter()
const navigation = useNavigationStore()
const groceries = ref<Grocery[]>([])
const loading = ref(true)
const saving = ref(false)
const deletingId = ref<number | null>(null)
const error = ref('')
const form = reactive<GroceryInput>({ name: '' })

function resetForm() {
  form.name = ''
}

async function loadGroceries() {
  loading.value = true
  error.value = ''
  try {
    groceries.value = await getGroceries()
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to load groceries.'
  } finally {
    loading.value = false
  }
}

async function saveGrocery() {
  saving.value = true
  error.value = ''
  try {
    const created = await createGrocery({ name: form.name.trim() })
    groceries.value = [...groceries.value, created]
    resetForm()
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to save this grocery.'
  } finally {
    saving.value = false
  }
}

async function openGrocery(grocery: Grocery) {
  navigation.selectGrocery(grocery.id)
  await router.push({ name: 'grocery-edit', params: { groceryId: grocery.id } })
}

async function removeGrocery(grocery: Grocery) {
  deletingId.value = grocery.id
  error.value = ''
  try {
    await deleteGrocery(grocery.id)
    groceries.value = groceries.value.filter((item) => item.id !== grocery.id)
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to delete this grocery.'
  } finally {
    deletingId.value = null
  }
}

onMounted(loadGroceries)
</script>

<template>
  <v-container class="page-container py-8 py-md-12">
    <section class="hero">
      <div>
        <v-chip
          class="mb-5"
          color="primary"
          prepend-icon="mdi-sprout"
          size="small"
          variant="tonal"
        >
          The everyday list
        </v-chip>
        <h1 class="hero-title">Good food,<br /><span class="text-primary">well gathered.</span></h1>
        <p class="text-body-1 text-medium-emphasis mb-0">
          Keep a simple list of the groceries you need.
        </p>
      </div>
      <v-sheet class="hero-note pa-5 pa-md-6" color="secondary" rounded="xl">
        <v-avatar color="white" size="44" class="mb-4">
          <v-icon color="primary" icon="mdi-basket-outline" />
        </v-avatar>
        <p class="text-subtitle-1 font-weight-medium mb-1">A simpler way to shop</p>
        <p class="text-body-2 text-medium-emphasis mb-0">
          Everything on your list, all in one place.
        </p>
      </v-sheet>
    </section>

    <v-alert v-if="error" class="mb-6" type="error" variant="tonal" role="alert">
      {{ error }}
      <template #append>
        <v-btn
          v-if="!loading"
          color="error"
          size="small"
          variant="text"
          @click="loadGroceries"
        >
          Try again
        </v-btn>
      </template>
    </v-alert>

    <v-row align="start">
      <v-col cols="12" md="7">
        <v-card class="panel-card h-100" rounded="xl">
          <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-3 pa-5 pa-md-6">
            <div>
              <p class="text-overline text-medium-emphasis mb-1">Your inventory</p>
              <div class="d-flex align-center ga-3">
                <span class="text-h5 font-weight-medium">Groceries</span>
                <v-chip color="primary" size="small" variant="tonal">{{ groceries.length }}</v-chip>
              </div>
            </div>
            <v-btn
              color="primary"
              :disabled="loading"
              prepend-icon="mdi-refresh"
              variant="text"
              @click="loadGroceries"
            >
              Refresh
            </v-btn>
          </v-card-title>
          <v-divider />
          <v-card-text class="pa-0">
            <div v-if="loading" class="empty-state" role="status">
              <v-progress-circular color="primary" indeterminate size="32" width="3" />
              <p class="text-body-2 text-medium-emphasis mt-4 mb-0">Gathering your list…</p>
            </div>
            <div v-else-if="groceries.length === 0" class="empty-state">
              <v-avatar class="mb-4" color="secondary" size="56">
                <v-icon color="primary" icon="mdi-cart-outline" size="28" />
              </v-avatar>
              <h2 class="text-h6 mb-1">Your list is clear.</h2>
              <p class="text-body-2 text-medium-emphasis mb-0">
                Add your first grocery to get started.
              </p>
            </div>
            <v-list v-else class="grocery-list py-0" bg-color="transparent">
              <v-list-item
                v-for="grocery in groceries"
                :key="grocery.id"
                class="grocery-row px-5 px-md-6"
              >
                <v-list-item-title class="font-weight-medium">{{ grocery.name }}</v-list-item-title>
                <template #append>
                  <div class="d-flex align-center ga-1">
                    <v-tooltip location="top" text="Edit groceries and its possible variations">
                      <template #activator="{ props: tooltipProps }">
                        <v-btn
                          v-bind="tooltipProps"
                          :aria-label="`Edit ${grocery.name}`"
                          icon="mdi-pencil-outline"
                          size="small"
                          variant="text"
                          @click="openGrocery(grocery)"
                        />
                      </template>
                    </v-tooltip>
                    <v-btn
                      :aria-label="`Delete ${grocery.name}`"
                      :disabled="deletingId === grocery.id"
                      :loading="deletingId === grocery.id"
                      icon="mdi-delete-outline"
                      color="error"
                      size="small"
                      variant="text"
                      @click="removeGrocery(grocery)"
                    />
                  </div>
                </template>
              </v-list-item>
            </v-list>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="5">
        <v-card class="panel-card" rounded="xl">
          <v-card-item class="pa-5 pa-md-6">
            <template #prepend>
              <v-avatar class="mr-3" color="secondary" size="44">
                <v-icon color="primary" icon="mdi-pencil-plus-outline" />
              </v-avatar>
            </template>
            <v-card-title class="pa-0">Add a grocery</v-card-title>
            <v-card-subtitle class="pa-0 mt-1">
              Add a grocery to start organizing its items.
            </v-card-subtitle>
          </v-card-item>
          <v-divider />
          <v-card-text class="pa-5 pa-md-6">
            <v-form class="grocery-form" @submit.prevent="saveGrocery">
              <v-text-field
                v-model="form.name"
                autocomplete="off"
                label="Grocery name"
                maxlength="100"
                name="name"
                prepend-inner-icon="mdi-food-apple-outline"
                required
                variant="outlined"
              />
              <v-btn
                block
                color="primary"
                :loading="saving"
                prepend-icon="mdi-plus"
                size="large"
                type="submit"
              >
                Add to my list
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>
