<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'

import { getMarket, updateMarket } from '../services/markets'
import type { Market } from '../types/market'

const props = defineProps<{ marketId: number }>()
const router = useRouter()
const market = ref<Market | null>(null)
const marketName = ref('')
const marketDescription = ref('')
const loading = ref(true)
const saving = ref(false)
const error = ref('')

async function loadMarket() {
  loading.value = true
  error.value = ''
  try {
    market.value = await getMarket(props.marketId)
    marketName.value = market.value.name
    marketDescription.value = market.value.description ?? ''
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to load this market.'
  } finally {
    loading.value = false
  }
}

function returnToMarkets() {
  void router.push({ name: 'markets' })
}

async function saveMarket() {
  const name = marketName.value.trim()
  if (!name) {
    error.value = 'Market name is required.'
    return
  }

  saving.value = true
  error.value = ''
  try {
    const description = marketDescription.value.trim() || null
    market.value = await updateMarket(props.marketId, { name, description })
    marketName.value = market.value.name
    marketDescription.value = market.value.description ?? ''
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : 'Unable to save this market.'
  } finally {
    saving.value = false
  }
}

watch(
  () => props.marketId,
  () => void loadMarket(),
  { immediate: true },
)
</script>

<template>
  <v-container class="page-container py-8 py-md-12">
    <div class="d-flex align-center ga-3 mb-6">
      <v-btn
        aria-label="Back to markets"
        prepend-icon="mdi-arrow-left"
        variant="text"
        @click="returnToMarkets"
      >
        Markets
      </v-btn>
      <h1 class="text-h4 font-weight-medium mb-0">
        {{ market?.name || 'Edit market' }}
      </h1>
    </div>

    <v-alert v-if="error" class="mb-6" type="error" variant="tonal" role="alert">
      {{ error }}
    </v-alert>

    <div v-if="loading" class="empty-state" role="status">
      <v-progress-circular color="primary" indeterminate size="32" width="3" />
      <p class="text-body-2 text-medium-emphasis mt-4 mb-0">Loading market…</p>
    </div>

    <v-card v-else-if="market" class="panel-card" max-width="560" rounded="xl">
      <v-card-title class="pa-5 pa-md-6">Market details</v-card-title>
      <v-divider />
      <v-card-text class="pa-5 pa-md-6">
        <v-form class="grocery-form" @submit.prevent="saveMarket">
          <v-text-field
            v-model="marketName"
            autocomplete="off"
            label="Name"
            maxlength="100"
            name="name"
            required
            variant="outlined"
          />
          <v-textarea
            v-model="marketDescription"
            auto-grow
            label="Description (optional)"
            name="description"
            rows="3"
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
            Save market
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>
  </v-container>
</template>
