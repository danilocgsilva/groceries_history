<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import {
  createGrocery,
  deleteGrocery,
  getGroceries,
  updateGrocery,
} from './services/groceries'
import type { Grocery, GroceryInput } from './types/grocery'

const groceries = ref<Grocery[]>([])
const loading = ref(true)
const saving = ref(false)
const deletingId = ref<number | null>(null)
const error = ref('')
const editingId = ref<number | null>(null)

const form = reactive<GroceryInput>({
  name: '',
  category: '',
  quantity: 1,
  price: 0,
})

const formTitle = computed(() => (editingId.value === null ? 'Add an item' : 'Edit item'))

function resetForm() {
  editingId.value = null
  Object.assign(form, { name: '', category: '', quantity: 1, price: 0 })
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

function startEditing(grocery: Grocery) {
  editingId.value = grocery.id
  Object.assign(form, {
    name: grocery.name,
    category: grocery.category,
    quantity: grocery.quantity,
    price: grocery.price,
  })
  error.value = ''
}

async function saveGrocery() {
  saving.value = true
  error.value = ''
  const input: GroceryInput = {
    name: form.name.trim(),
    category: form.category.trim(),
    quantity: Number(form.quantity),
    price: Number(form.price),
  }

  try {
    if (editingId.value === null) {
      const created = await createGrocery(input)
      groceries.value = [...groceries.value, created]
    } else {
      const updated = await updateGrocery(editingId.value, input)
      groceries.value = groceries.value.map((grocery) =>
        grocery.id === updated.id ? updated : grocery,
      )
    }
    resetForm()
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to save this grocery.'
  } finally {
    saving.value = false
  }
}

async function removeGrocery(grocery: Grocery) {
  deletingId.value = grocery.id
  error.value = ''
  try {
    await deleteGrocery(grocery.id)
    groceries.value = groceries.value.filter((item) => item.id !== grocery.id)
    if (editingId.value === grocery.id) resetForm()
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to delete this grocery.'
  } finally {
    deletingId.value = null
  }
}

onMounted(loadGroceries)
</script>

<template>
  <v-app>
    <v-app-bar color="background" flat height="76">
      <v-container class="page-container d-flex align-center justify-space-between">
        <a class="brand-link" href="/" aria-label="Grocer home">
          <v-avatar color="primary" size="38">
            <v-icon icon="mdi-leaf" color="white" />
          </v-avatar>
          <span class="text-h6 font-weight-bold">grocer<span class="text-primary">.</span></span>
        </a>
        <v-chip color="primary" prepend-icon="mdi-format-list-checks" size="small" variant="tonal">
          Your pantry, in good order
        </v-chip>
      </v-container>
    </v-app-bar>

    <v-main>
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
              Keep track of what you need, what you have, and what it costs.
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
                    lines="two"
                  >
                    <template #prepend>
                      <v-avatar class="item-avatar" color="secondary" size="44">
                        <span class="text-subtitle-1 font-weight-medium text-primary">
                          {{ grocery.name.trim().charAt(0).toUpperCase() || '?' }}
                        </span>
                      </v-avatar>
                    </template>
                    <v-list-item-title class="font-weight-medium">{{ grocery.name }}</v-list-item-title>
                    <v-list-item-subtitle>
                      {{ grocery.category }} <span aria-hidden="true">·</span> Qty {{ grocery.quantity }}
                    </v-list-item-subtitle>
                    <template #append>
                      <div class="d-flex align-center ga-1">
                        <span class="item-price">{{ grocery.price.toFixed(2) }}</span>
                        <v-btn
                          :aria-label="`Edit ${grocery.name}`"
                          icon="mdi-pencil-outline"
                          size="small"
                          variant="text"
                          @click="startEditing(grocery)"
                        />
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
                <v-card-title class="pa-0">{{ formTitle }}</v-card-title>
                <v-card-subtitle class="pa-0 mt-1">
                  {{ editingId === null ? 'Add something to your grocery list.' : 'Update the details below.' }}
                </v-card-subtitle>
              </v-card-item>
              <v-divider />
              <v-card-text class="pa-5 pa-md-6">
                <v-form class="grocery-form" @submit.prevent="saveGrocery">
                  <v-text-field
                    v-model="form.name"
                    autocomplete="off"
                    label="Item name"
                    maxlength="100"
                    name="name"
                    prepend-inner-icon="mdi-food-apple-outline"
                    required
                    variant="outlined"
                  />
                  <v-text-field
                    v-model="form.category"
                    autocomplete="off"
                    label="Category"
                    maxlength="50"
                    name="category"
                    prepend-inner-icon="mdi-tag-outline"
                    required
                    variant="outlined"
                  />
                  <v-row class="form-fields" density="compact">
                    <v-col cols="6">
                      <v-text-field
                        v-model.number="form.quantity"
                        label="Quantity"
                        min="1"
                        name="quantity"
                        prepend-inner-icon="mdi-counter"
                        required
                        step="1"
                        type="number"
                        variant="outlined"
                      />
                    </v-col>
                    <v-col cols="6">
                      <v-text-field
                        v-model.number="form.price"
                        label="Price"
                        min="0"
                        name="price"
                        prepend-inner-icon="mdi-cash-multiple"
                        required
                        step="0.01"
                        type="number"
                        variant="outlined"
                      />
                    </v-col>
                  </v-row>
                  <v-btn
                    block
                    color="primary"
                    :loading="saving"
                    :prepend-icon="editingId === null ? 'mdi-plus' : 'mdi-content-save-outline'"
                    size="large"
                    type="submit"
                  >
                    {{ editingId === null ? 'Add to my list' : 'Save changes' }}
                  </v-btn>
                  <v-btn
                    v-if="editingId !== null"
                    block
                    type="button"
                    variant="text"
                    @click="resetForm"
                  >
                    Cancel editing
                  </v-btn>
                </v-form>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>

        <footer class="page-footer d-flex justify-space-between text-caption text-medium-emphasis py-6">
          <span>Good things, gathered.</span>
          <span>Groceries made simple</span>
        </footer>
      </v-container>
    </v-main>
  </v-app>
</template>
