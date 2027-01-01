<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { createMarket, deleteMarket, getMarkets } from '../services/markets'
import type { Market } from '../types/market'

const router = useRouter()
const markets = ref<Market[]>([])
const loading = ref(true)
const saving = ref(false)
const deletingId = ref<number | null>(null)
const error = ref('')
const form = reactive({ name: '', description: '' })

async function loadMarkets() {
  loading.value = true
  error.value = ''
  try {
    markets.value = await getMarkets()
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to load markets.'
  } finally {
    loading.value = false
  }
}

async function saveMarket() {
  const name = form.name.trim()
  if (!name) {
    error.value = 'Market name is required.'
    return
  }

  saving.value = true
  error.value = ''
  try {
    const description = form.description.trim() || null
    const created = await createMarket({ name, description })
    markets.value = [...markets.value, created]
    form.name = ''
    form.description = ''
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to save this market.'
  } finally {
    saving.value = false
  }
}

async function openMarket(market: Market) {
  await router.push({ name: 'market-edit', params: { marketId: market.id } })
}

async function removeMarket(market: Market) {
  deletingId.value = market.id
  error.value = ''
  try {
    await deleteMarket(market.id)
    markets.value = markets.value.filter((current) => current.id !== market.id)
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to delete this market.'
  } finally {
    deletingId.value = null
  }
}

onMounted(loadMarkets)
</script>

<template>
  <v-container class="page-container py-8 py-md-12">
    <section class="hero">
      <div>
        <v-chip
          class="mb-5"
          color="primary"
          prepend-icon="mdi-store-outline"
          size="small"
          variant="tonal"
        >
          Shopping places
        </v-chip>
        <h1 class="hero-title">Markets,<br /><span class="text-primary">all mapped out.</span></h1>
        <p class="text-body-1 text-medium-emphasis mb-0">
          Create and manage your markets.
        </p>
      </div>
      <v-sheet class="hero-note pa-5 pa-md-6" color="secondary" rounded="xl">
        <v-avatar color="white" size="44" class="mb-4">
          <v-icon color="primary" icon="mdi-storefront-outline" />
        </v-avatar>
        <p class="text-subtitle-1 font-weight-medium mb-1">A place for every market</p>
        <p class="text-body-2 text-medium-emphasis mb-0">
          Market details can be updated at any time.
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
          @click="loadMarkets"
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
              <p class="text-overline text-medium-emphasis mb-1">Your stores</p>
              <div class="d-flex align-center ga-3">
                <span class="text-h5 font-weight-medium">Markets</span>
                <v-chip color="primary" size="small" variant="tonal">{{ markets.length }}</v-chip>
              </div>
            </div>
            <v-btn
              color="primary"
              :disabled="loading"
              prepend-icon="mdi-refresh"
              variant="text"
              @click="loadMarkets"
            >
              Refresh
            </v-btn>
          </v-card-title>
          <v-divider />
          <v-card-text class="pa-0">
            <div v-if="loading" class="empty-state" role="status">
              <v-progress-circular color="primary" indeterminate size="32" width="3" />
              <p class="text-body-2 text-medium-emphasis mt-4 mb-0">Loading markets…</p>
            </div>
            <div v-else-if="markets.length === 0" class="empty-state">
              <v-avatar class="mb-4" color="secondary" size="56">
                <v-icon color="primary" icon="mdi-store-outline" size="28" />
              </v-avatar>
              <h2 class="text-h6 mb-1">No markets yet.</h2>
              <p class="text-body-2 text-medium-emphasis mb-0">
                Add a market to get started.
              </p>
            </div>
            <v-list v-else class="grocery-list py-0" bg-color="transparent">
              <v-list-item
                v-for="market in markets"
                :key="market.id"
                class="grocery-row px-5 px-md-6"
              >
                <v-list-item-title class="font-weight-medium">{{ market.name }}</v-list-item-title>
                <v-list-item-subtitle v-if="market.description">
                  {{ market.description }}
                </v-list-item-subtitle>
                <template #append>
                  <div class="d-flex align-center ga-1">
                    <v-btn
                      :aria-label="`Edit ${market.name}`"
                      icon="mdi-pencil-outline"
                      size="small"
                      variant="text"
                      @click="openMarket(market)"
                    />
                    <v-btn
                      :aria-label="`Delete ${market.name}`"
                      :disabled="deletingId === market.id"
                      :loading="deletingId === market.id"
                      icon="mdi-delete-outline"
                      color="error"
                      size="small"
                      variant="text"
                      @click="removeMarket(market)"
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
                <v-icon color="primary" icon="mdi-store-plus-outline" />
              </v-avatar>
            </template>
            <v-card-title class="pa-0">Add a market</v-card-title>
            <v-card-subtitle class="pa-0 mt-1">
              Create a market record.
            </v-card-subtitle>
          </v-card-item>
          <v-divider />
          <v-card-text class="pa-5 pa-md-6">
            <v-form class="grocery-form" @submit.prevent="saveMarket">
              <v-text-field
                v-model="form.name"
                autocomplete="off"
                label="Market name"
                maxlength="100"
                name="name"
                prepend-inner-icon="mdi-store-outline"
                required
                variant="outlined"
              />
              <v-textarea
                v-model="form.description"
                auto-grow
                label="Description (optional)"
                name="description"
                prepend-inner-icon="mdi-text-box-outline"
                rows="2"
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
                Add market
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>
