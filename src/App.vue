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
  <main class="page-shell">
    <header class="topbar">
      <a class="brand" href="/" aria-label="Grocer home">
        <span class="brand-mark" aria-hidden="true">g</span>
        <span>grocer<span class="brand-period">.</span></span>
      </a>
      <span class="topbar-note">Your pantry, in good order</span>
    </header>

    <section class="intro">
      <p class="eyebrow">THE EVERYDAY LIST</p>
      <h1>A little more<br /><span>in order.</span></h1>
      <p class="intro-copy">Keep track of what you need, what you have, and what it costs.</p>
    </section>

    <p v-if="error" class="error-banner" role="alert">
      {{ error }}
      <button v-if="!loading" class="text-button" type="button" @click="loadGroceries">
        Try again
      </button>
    </p>

    <div class="workspace">
      <section class="list-panel" aria-labelledby="list-heading">
        <div class="section-heading">
          <div>
            <p class="eyebrow">YOUR INVENTORY</p>
            <h2 id="list-heading">Groceries <span class="item-count">{{ groceries.length }}</span></h2>
          </div>
          <button class="refresh-button" type="button" :disabled="loading" @click="loadGroceries">
            {{ loading ? 'Loading…' : 'Refresh' }}
          </button>
        </div>

        <div v-if="loading" class="empty-state" role="status">
          <span class="loader" aria-hidden="true"></span>
          <p>Gathering your list…</p>
        </div>
        <div v-else-if="groceries.length === 0" class="empty-state">
          <span class="empty-icon" aria-hidden="true">＋</span>
          <h3>Your list is clear.</h3>
          <p>Add your first grocery to get started.</p>
        </div>
        <ul v-else class="grocery-list">
          <li v-for="grocery in groceries" :key="grocery.id" class="grocery-row">
            <div class="item-symbol" aria-hidden="true">
              {{ grocery.name.trim().charAt(0).toUpperCase() || '?' }}
            </div>
            <div class="item-details">
              <h3>{{ grocery.name }}</h3>
              <p>{{ grocery.category }} <span aria-hidden="true">·</span> Qty {{ grocery.quantity }}</p>
            </div>
            <p class="item-price">{{ grocery.price.toFixed(2) }}</p>
            <div class="item-actions">
              <button
                class="icon-button"
                type="button"
                :aria-label="`Edit ${grocery.name}`"
                @click="startEditing(grocery)"
              >
                Edit
              </button>
              <button
                class="icon-button delete-button"
                type="button"
                :aria-label="`Delete ${grocery.name}`"
                :disabled="deletingId === grocery.id"
                @click="removeGrocery(grocery)"
              >
                {{ deletingId === grocery.id ? '…' : 'Delete' }}
              </button>
            </div>
          </li>
        </ul>
      </section>

      <aside class="form-panel" aria-labelledby="form-heading">
        <p class="eyebrow">{{ editingId === null ? 'MAKE A NOTE' : 'UPDATE YOUR LIST' }}</p>
        <h2 id="form-heading">{{ formTitle }}</h2>
        <form class="grocery-form" @submit.prevent="saveGrocery">
          <label>
            Item name
            <input v-model="form.name" name="name" autocomplete="off" maxlength="100" required />
          </label>
          <label>
            Category
            <input
              v-model="form.category"
              name="category"
              autocomplete="off"
              maxlength="50"
              required
            />
          </label>
          <div class="form-row">
            <label>
              Quantity
              <input
                v-model.number="form.quantity"
                name="quantity"
                type="number"
                min="1"
                step="1"
                required
              />
            </label>
            <label>
              Price
              <input
                v-model.number="form.price"
                name="price"
                type="number"
                min="0"
                step="0.01"
                required
              />
            </label>
          </div>
          <button class="submit-button" type="submit" :disabled="saving">
            {{ saving ? 'Saving…' : editingId === null ? 'Add to my list' : 'Save changes' }}
          </button>
          <button v-if="editingId !== null" class="cancel-button" type="button" @click="resetForm">
            Cancel editing
          </button>
        </form>
      </aside>
    </div>

    <footer class="page-footer">
      <span>Good things, gathered.</span>
      <span>Groceries made simple</span>
    </footer>
  </main>
</template>
