<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
  createGroceryItem,
  deleteGroceryItem,
  getGrocery,
  getGroceryItems,
  updateGrocery,
  updateGroceryItem,
} from '../services/groceries'
import type { Grocery, GroceryItem } from '../types/grocery'
import { useNavigationStore } from '../stores/navigation'

const props = defineProps<{ groceryId: number }>()
const router = useRouter()
const navigation = useNavigationStore()
const grocery = ref<Grocery | null>(null)
const groceryName = ref('')
const groceryItems = ref<GroceryItem[]>([])
const newItemName = ref('')
const editingItemId = ref<number | null>(null)
const editedItemName = ref('')
const loading = ref(true)
const savingGrocery = ref(false)
const savingItem = ref(false)
const deletingItemId = ref<number | null>(null)
const error = ref('')

async function loadGrocery() {
  loading.value = true
  error.value = ''
  try {
    const [loadedGrocery, loadedItems] = await Promise.all([
      getGrocery(props.groceryId),
      getGroceryItems(props.groceryId),
    ])
    grocery.value = loadedGrocery
    groceryName.value = loadedGrocery.name
    groceryItems.value = loadedItems
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to load this grocery.'
  } finally {
    loading.value = false
  }
}

function returnToGroceries() {
  navigation.clearSelectedGrocery()
  void router.push({ name: 'groceries' })
}

async function saveGrocery() {
  const name = groceryName.value.trim()
  if (!name) {
    error.value = 'Grocery name is required.'
    return
  }

  savingGrocery.value = true
  error.value = ''
  try {
    const updatedGrocery = await updateGrocery(props.groceryId, { name })
    grocery.value = updatedGrocery
    groceryName.value = updatedGrocery.name
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to save this grocery.'
  } finally {
    savingGrocery.value = false
  }
}

async function addGroceryItem() {
  const name = newItemName.value.trim()
  if (!name) {
    error.value = 'Grocery item name is required.'
    return
  }

  savingItem.value = true
  error.value = ''
  try {
    const item = await createGroceryItem(props.groceryId, { name })
    groceryItems.value = [...groceryItems.value, item]
    newItemName.value = ''
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to add this grocery item.'
  } finally {
    savingItem.value = false
  }
}

function startEditingItem(item: GroceryItem) {
  editingItemId.value = item.id
  editedItemName.value = item.name
  error.value = ''
}

function cancelEditingItem() {
  editingItemId.value = null
  editedItemName.value = ''
}

async function saveGroceryItem(item: GroceryItem) {
  const name = editedItemName.value.trim()
  if (!name) {
    error.value = 'Grocery item name is required.'
    return
  }

  savingItem.value = true
  error.value = ''
  try {
    const updatedItem = await updateGroceryItem(props.groceryId, item.id, { name })
    groceryItems.value = groceryItems.value.map((currentItem) =>
      currentItem.id === updatedItem.id ? updatedItem : currentItem,
    )
    cancelEditingItem()
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to save this grocery item.'
  } finally {
    savingItem.value = false
  }
}

async function removeGroceryItem(item: GroceryItem) {
  deletingItemId.value = item.id
  error.value = ''
  try {
    await deleteGroceryItem(props.groceryId, item.id)
    groceryItems.value = groceryItems.value.filter(
      (currentItem) => currentItem.id !== item.id,
    )
    if (editingItemId.value === item.id) cancelEditingItem()
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to delete this grocery item.'
  } finally {
    deletingItemId.value = null
  }
}

watch(
  () => props.groceryId,
  (groceryId) => {
    navigation.selectGrocery(groceryId)
    void loadGrocery()
  },
  { immediate: true },
)
onBeforeUnmount(() => navigation.clearSelectedGrocery())
</script>

<template>
  <v-container class="page-container py-8 py-md-12">
    <div class="d-flex align-center ga-3 mb-6">
      <v-btn
        aria-label="Back to groceries"
        prepend-icon="mdi-arrow-left"
        variant="text"
        @click="returnToGroceries"
      >
        Groceries
      </v-btn>
      <h1 class="text-h4 font-weight-medium mb-0">
        {{ grocery?.name || 'Edit grocery' }}
      </h1>
    </div>

    <v-alert v-if="error" class="mb-6" type="error" variant="tonal" role="alert">
      {{ error }}
    </v-alert>

    <div v-if="loading" class="empty-state" role="status">
      <v-progress-circular color="primary" indeterminate size="32" width="3" />
      <p class="text-body-2 text-medium-emphasis mt-4 mb-0">Loading grocery…</p>
    </div>

    <v-row v-else-if="grocery" align="start">
      <v-col cols="12" md="5">
        <v-card class="panel-card" rounded="xl">
          <v-card-title class="pa-5 pa-md-6">Grocery name</v-card-title>
          <v-divider />
          <v-card-text class="pa-5 pa-md-6">
            <v-form class="grocery-form" @submit.prevent="saveGrocery">
              <v-text-field
                v-model="groceryName"
                autocomplete="off"
                label="Name"
                maxlength="100"
                name="name"
                required
                variant="outlined"
              />
              <v-btn
                block
                color="primary"
                :loading="savingGrocery"
                prepend-icon="mdi-content-save-outline"
                size="large"
                type="submit"
              >
                Save name
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="7">
        <v-card class="panel-card" rounded="xl">
          <v-card-title class="pa-5 pa-md-6">Related grocery items</v-card-title>
          <v-divider />
          <v-card-text class="pa-5 pa-md-6">
            <v-form class="grocery-form" @submit.prevent="addGroceryItem">
              <v-text-field
                v-model="newItemName"
                autocomplete="off"
                label="Item name"
                maxlength="100"
                name="item-name"
                placeholder="For example, 1 liter of brand A"
                required
                variant="outlined"
              />
              <v-btn
                block
                color="primary"
                :loading="savingItem"
                prepend-icon="mdi-plus"
                size="large"
                type="submit"
              >
                Add item
              </v-btn>
            </v-form>

            <div v-if="groceryItems.length === 0" class="empty-state">
              <p class="text-body-2 text-medium-emphasis mb-0">
                No items for this grocery yet.
              </p>
            </div>
            <v-list v-else class="grocery-list py-0 mt-4" bg-color="transparent">
              <v-list-item
                v-for="item in groceryItems"
                :key="item.id"
                class="grocery-row px-0"
              >
                <v-list-item-title v-if="editingItemId !== item.id" class="font-weight-medium">
                  {{ item.name }}
                </v-list-item-title>
                <v-text-field
                  v-else
                  v-model="editedItemName"
                  autocomplete="off"
                  aria-label="Grocery item name"
                  density="compact"
                  hide-details
                  maxlength="100"
                  variant="outlined"
                  @keyup.enter="saveGroceryItem(item)"
                  @keyup.esc="cancelEditingItem"
                />
                <template #append>
                  <div class="d-flex align-center ga-1">
                    <template v-if="editingItemId === item.id">
                      <v-btn
                        :aria-label="`Save ${item.name}`"
                        :disabled="savingItem"
                        icon="mdi-content-save-outline"
                        size="small"
                        variant="text"
                        @click="saveGroceryItem(item)"
                      />
                      <v-btn
                        :aria-label="`Cancel editing ${item.name}`"
                        :disabled="savingItem"
                        icon="mdi-close"
                        size="small"
                        variant="text"
                        @click="cancelEditingItem"
                      />
                    </template>
                    <template v-else>
                      <v-btn
                        :aria-label="`Edit ${item.name}`"
                        icon="mdi-pencil-outline"
                        size="small"
                        variant="text"
                        @click="startEditingItem(item)"
                      />
                      <v-btn
                        :aria-label="`Delete ${item.name}`"
                        :disabled="deletingItemId === item.id"
                        :loading="deletingItemId === item.id"
                        icon="mdi-delete-outline"
                        color="error"
                        size="small"
                        variant="text"
                        @click="removeGroceryItem(item)"
                      />
                    </template>
                  </div>
                </template>
              </v-list-item>
            </v-list>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>
