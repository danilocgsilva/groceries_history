<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'

import { getFamily, updateFamily } from '../services/families'
import type { Family } from '../types/family'

const props = defineProps<{ familyId: number }>()
const router = useRouter()
const family = ref<Family | null>(null)
const familyName = ref('')
const loading = ref(true)
const saving = ref(false)
const error = ref('')

async function loadFamily() {
  loading.value = true
  error.value = ''
  try {
    family.value = await getFamily(props.familyId)
    familyName.value = family.value.name
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to load this family.'
  } finally {
    loading.value = false
  }
}

function returnToFamilies() {
  void router.push({ name: 'families' })
}

async function saveFamily() {
  const name = familyName.value.trim()
  if (!name) {
    error.value = 'Family name is required.'
    return
  }

  saving.value = true
  error.value = ''
  try {
    family.value = await updateFamily(props.familyId, { name })
    familyName.value = family.value.name
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to save this family.'
  } finally {
    saving.value = false
  }
}

watch(
  () => props.familyId,
  () => void loadFamily(),
  { immediate: true },
)
</script>

<template>
  <v-container class="page-container py-8 py-md-12">
    <div class="d-flex align-center ga-3 mb-6">
      <v-btn
        aria-label="Back to families"
        prepend-icon="mdi-arrow-left"
        variant="text"
        @click="returnToFamilies"
      >
        Families
      </v-btn>
      <h1 class="text-h4 font-weight-medium mb-0">
        {{ family?.name || 'Edit family' }}
      </h1>
    </div>

    <v-alert v-if="error" class="mb-6" type="error" variant="tonal" role="alert">
      {{ error }}
    </v-alert>

    <div v-if="loading" class="empty-state" role="status">
      <v-progress-circular color="primary" indeterminate size="32" width="3" />
      <p class="text-body-2 text-medium-emphasis mt-4 mb-0">Loading family…</p>
    </div>

    <v-card v-else-if="family" class="panel-card" max-width="560" rounded="xl">
      <v-card-title class="pa-5 pa-md-6">Family name</v-card-title>
      <v-divider />
      <v-card-text class="pa-5 pa-md-6">
        <v-form class="grocery-form" @submit.prevent="saveFamily">
          <v-text-field
            v-model="familyName"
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
            :loading="saving"
            prepend-icon="mdi-content-save-outline"
            size="large"
            type="submit"
          >
            Save family
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>
  </v-container>
</template>
