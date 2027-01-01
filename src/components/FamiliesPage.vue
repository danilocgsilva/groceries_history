<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { createFamily, deleteFamily, getFamilies } from '../services/families'
import type { Family, FamilyInput } from '../types/family'

const router = useRouter()
const families = ref<Family[]>([])
const loading = ref(true)
const saving = ref(false)
const deletingId = ref<number | null>(null)
const error = ref('')
const form = reactive<FamilyInput>({ name: '' })

async function loadFamilies() {
  loading.value = true
  error.value = ''
  try {
    families.value = await getFamilies()
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to load families.'
  } finally {
    loading.value = false
  }
}

async function saveFamily() {
  const name = form.name.trim()
  if (!name) {
    error.value = 'Family name is required.'
    return
  }

  saving.value = true
  error.value = ''
  try {
    const created = await createFamily({ name })
    families.value = [...families.value, created]
    form.name = ''
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to save this family.'
  } finally {
    saving.value = false
  }
}

async function openFamily(family: Family) {
  await router.push({ name: 'family-edit', params: { familyId: family.id } })
}

async function removeFamily(family: Family) {
  deletingId.value = family.id
  error.value = ''
  try {
    await deleteFamily(family.id)
    families.value = families.value.filter((current) => current.id !== family.id)
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to delete this family.'
  } finally {
    deletingId.value = null
  }
}

onMounted(loadFamilies)
</script>

<template>
  <v-container class="page-container py-8 py-md-12">
    <section class="hero">
      <div>
        <v-chip
          class="mb-5"
          color="primary"
          prepend-icon="mdi-account-group-outline"
          size="small"
          variant="tonal"
        >
          Household groups
        </v-chip>
        <h1 class="hero-title">Families,<br /><span class="text-primary">well gathered.</span></h1>
        <p class="text-body-1 text-medium-emphasis mb-0">
          Create and manage your families.
        </p>
      </div>
      <v-sheet class="hero-note pa-5 pa-md-6" color="secondary" rounded="xl">
        <v-avatar color="white" size="44" class="mb-4">
          <v-icon color="primary" icon="mdi-account-multiple-outline" />
        </v-avatar>
        <p class="text-subtitle-1 font-weight-medium mb-1">A place for every family</p>
        <p class="text-body-2 text-medium-emphasis mb-0">
          Family details can be updated at any time.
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
          @click="loadFamilies"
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
              <p class="text-overline text-medium-emphasis mb-1">Your groups</p>
              <div class="d-flex align-center ga-3">
                <span class="text-h5 font-weight-medium">Families</span>
                <v-chip color="primary" size="small" variant="tonal">{{ families.length }}</v-chip>
              </div>
            </div>
            <v-btn
              color="primary"
              :disabled="loading"
              prepend-icon="mdi-refresh"
              variant="text"
              @click="loadFamilies"
            >
              Refresh
            </v-btn>
          </v-card-title>
          <v-divider />
          <v-card-text class="pa-0">
            <div v-if="loading" class="empty-state" role="status">
              <v-progress-circular color="primary" indeterminate size="32" width="3" />
              <p class="text-body-2 text-medium-emphasis mt-4 mb-0">Loading families…</p>
            </div>
            <div v-else-if="families.length === 0" class="empty-state">
              <v-avatar class="mb-4" color="secondary" size="56">
                <v-icon color="primary" icon="mdi-account-group-outline" size="28" />
              </v-avatar>
              <h2 class="text-h6 mb-1">No families yet.</h2>
              <p class="text-body-2 text-medium-emphasis mb-0">
                Add a family to get started.
              </p>
            </div>
            <v-list v-else class="grocery-list py-0" bg-color="transparent">
              <v-list-item
                v-for="family in families"
                :key="family.id"
                class="grocery-row px-5 px-md-6"
              >
                <v-list-item-title class="font-weight-medium">{{ family.name }}</v-list-item-title>
                <template #append>
                  <div class="d-flex align-center ga-1">
                    <v-btn
                      :aria-label="`Edit ${family.name}`"
                      icon="mdi-pencil-outline"
                      size="small"
                      variant="text"
                      @click="openFamily(family)"
                    />
                    <v-btn
                      :aria-label="`Delete ${family.name}`"
                      :disabled="deletingId === family.id"
                      :loading="deletingId === family.id"
                      icon="mdi-delete-outline"
                      color="error"
                      size="small"
                      variant="text"
                      @click="removeFamily(family)"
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
                <v-icon color="primary" icon="mdi-account-plus-outline" />
              </v-avatar>
            </template>
            <v-card-title class="pa-0">Add a family</v-card-title>
            <v-card-subtitle class="pa-0 mt-1">
              Create a family record.
            </v-card-subtitle>
          </v-card-item>
          <v-divider />
          <v-card-text class="pa-5 pa-md-6">
            <v-form class="grocery-form" @submit.prevent="saveFamily">
              <v-text-field
                v-model="form.name"
                autocomplete="off"
                label="Family name"
                maxlength="100"
                name="name"
                prepend-inner-icon="mdi-account-group-outline"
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
                Add family
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <footer class="page-footer d-flex justify-space-between text-caption text-medium-emphasis py-6">
      <span>Good things, gathered.</span>
      <span>Families made simple</span>
    </footer>
  </v-container>
</template>
