
<script setup>
import { ref, onMounted } from 'vue'
import { getCategories, getKPI } from '../services/api'

const loading = ref(true)
const error = ref('')

const summary = ref({
  totalProducts: 0,
  totalCategories: 0,
  totalItemsSold: 0,
  totalSales: 0,
})

const formatNumber = (value) =>
  Number(value || 0).toLocaleString('en-US')

const formatCurrency = (value) =>
  '$' + Number(value || 0).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })

onMounted(async () => {
  try {
    const [categoryResponse, kpiResponse] = await Promise.all([
      getCategories(),
      getKPI(),
    ])

    if (
      categoryResponse.status !== 'success' ||
      kpiResponse.status !== 'success'
    ) {
      throw new Error('Gagal mengambil data produk')
    }

    const categories = categoryResponse.data
    const kpi = kpiResponse.data

    summary.value = {
      totalProducts: Number(kpi.total_products || 0),
      totalCategories: categories.length,
      totalItemsSold: categories.reduce(
        (sum, item) => sum + Number(item.total_items_sold || 0), 0
      ),
      totalSales: categories.reduce(
        (sum, item) => sum + Number(item.total_sales || 0), 0
      ),
    }
  } catch (err) {
    error.value = 'Gagal memuat ringkasan produk.'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div v-if="loading" class="text-slate-400">
    Memuat ringkasan produk...
  </div>

  <div v-else-if="error" class="text-red-400">
    {{ error }}
  </div>

  <div v-else class="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">

    <div class="rounded-xl border border-slate-700 bg-slate-900 p-5">
      <p class="text-sm text-slate-400">Total Products</p>
      <h3 class="mt-3 text-2xl font-bold text-blue-400">
        {{ formatNumber(summary.totalProducts) }}
      </h3>
    </div>

    <div class="rounded-xl border border-slate-700 bg-slate-900 p-5">
      <p class="text-sm text-slate-400">Total Categories</p>
      <h3 class="mt-3 text-2xl font-bold text-emerald-400">
        {{ formatNumber(summary.totalCategories) }}
      </h3>
    </div>

    <div class="rounded-xl border border-slate-700 bg-slate-900 p-5">
      <p class="text-sm text-slate-400">Total Items Sold</p>
      <h3 class="mt-3 text-2xl font-bold text-purple-400">
        {{ formatNumber(summary.totalItemsSold) }}
      </h3>
    </div>

    <div class="rounded-xl border border-slate-700 bg-slate-900 p-5">
      <p class="text-sm text-slate-400">Total Sales</p>
      <h3 class="mt-3 text-2xl font-bold text-amber-400">
        {{ formatCurrency(summary.totalSales) }}
      </h3>
    </div>

  </div>
</template>
