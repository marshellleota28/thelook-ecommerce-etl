
<script setup>
import { ref, onMounted } from 'vue'
import { getKPI } from '../services/api'

const kpi = ref(null)
const loading = ref(true)
const error = ref('')

const formatCurrency = (value) => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 2,
  }).format(value)
}

const formatNumber = (value) => {
  return new Intl.NumberFormat('en-US').format(value)
}

onMounted(async () => {
  try {
    const response = await getKPI()

    if (response.status !== 'success') {
      throw new Error('API KPI tidak berhasil')
    }

    kpi.value = response.data
  } catch (err) {
    error.value = 'Gagal mengambil data KPI dari backend.'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <section>
    <div v-if="loading" class="text-slate-400">
      Memuat data KPI...
    </div>

    <div v-else-if="error" class="text-red-400">
      {{ error }}
    </div>

    <div v-else class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
      <div class="rounded-xl border border-slate-700 bg-slate-900 p-5">
        <p class="text-sm text-slate-400">Total Revenue (Gross)</p>
        <h2 class="mt-3 text-2xl font-bold text-white">
          {{ formatCurrency(kpi.total_revenue_gross) }}
        </h2>
      </div>

      <div class="rounded-xl border border-slate-700 bg-slate-900 p-5">
        <p class="text-sm text-slate-400">Total Orders</p>
        <h2 class="mt-3 text-2xl font-bold text-white">
          {{ formatNumber(kpi.total_orders) }}
        </h2>
      </div>

      <div class="rounded-xl border border-slate-700 bg-slate-900 p-5">
        <p class="text-sm text-slate-400">Total Products</p>
        <h2 class="mt-3 text-2xl font-bold text-white">
          {{ formatNumber(kpi.total_products) }}
        </h2>
      </div>

      <div class="rounded-xl border border-slate-700 bg-slate-900 p-5">
        <p class="text-sm text-slate-400">Total Customers</p>
        <h2 class="mt-3 text-2xl font-bold text-white">
          {{ formatNumber(kpi.total_customers) }}
        </h2>
      </div>
    </div>
  </section>
</template>
