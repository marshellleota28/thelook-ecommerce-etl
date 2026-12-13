
<script setup>
import { ref, onMounted } from 'vue'
import { getSalesSummary } from '../services/api'

const loading = ref(true)
const error = ref('')
const summary = ref({
  total_revenue: 0,
  total_orders: 0,
  total_items_sold: 0,
  average_order_value: 0,
})

const formatNumber = (value) => {
  return Number(value || 0).toLocaleString('en-US')
}

const formatCurrency = (value) => {
  return '$' + Number(value || 0).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
}

const cards = [
  {
    key: 'total_revenue',
    label: 'Total Revenue (Gross)',
    format: formatCurrency,
    color: 'text-blue-400',
  },
  {
    key: 'total_orders',
    label: 'Total Orders',
    format: formatNumber,
    color: 'text-emerald-400',
  },
  {
    key: 'total_items_sold',
    label: 'Total Items Sold',
    format: formatNumber,
    color: 'text-purple-400',
  },
  {
    key: 'average_order_value',
    label: 'Average Order Value',
    format: formatCurrency,
    color: 'text-amber-400',
  },
]

onMounted(async () => {
  try {
    const response = await getSalesSummary()

    if (response.status !== 'success') {
      throw new Error('Gagal mengambil ringkasan penjualan')
    }

    summary.value = response.data
  } catch (err) {
    error.value = 'Gagal memuat ringkasan penjualan.'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div v-if="loading" class="text-slate-400">
    Memuat ringkasan penjualan...
  </div>

  <div v-else-if="error" class="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-red-400">
    {{ error }}
  </div>

  <div v-else class="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
    <div
      v-for="card in cards"
      :key="card.key"
      class="rounded-xl border border-slate-700 bg-slate-900 p-5"
    >
      <p class="text-sm text-slate-400">
        {{ card.label }}
      </p>

      <h3 class="mt-3 text-2xl font-bold" :class="card.color">
        {{ card.format(summary[card.key]) }}
      </h3>
    </div>
  </div>
</template>
