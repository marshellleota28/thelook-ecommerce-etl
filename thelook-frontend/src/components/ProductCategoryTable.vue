
<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { getCategories } from '../services/api'

const categories = ref([])
const loading = ref(true)
const error = ref('')
const searchQuery = ref('')
const sortBy = ref('total_sales')
const sortDirection = ref('desc')

// Pagination
const currentPage = ref(1)
const pageSize = 10

const formatNumber = (value) =>
  Number(value || 0).toLocaleString('en-US')

const formatCurrency = (value) =>
  '$' + Number(value || 0).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })

const totalCategorySales = computed(() => {
  return categories.value.reduce(
    (sum, item) => sum + Number(item.total_sales || 0),
    0
  )
})

const getContribution = (sales) => {
  if (!totalCategorySales.value) return '0.00%'

  return (
    (Number(sales || 0) / totalCategorySales.value) * 100
  ).toFixed(2) + '%'
}

// Search dan sorting
const filteredCategories = computed(() => {
  const keyword = searchQuery.value.toLowerCase().trim()

  return categories.value
    .filter(item =>
      String(item.product_category || '')
        .toLowerCase()
        .includes(keyword)
    )
    .sort((a, b) => {
      const valueA = Number(a[sortBy.value] || 0)
      const valueB = Number(b[sortBy.value] || 0)

      return sortDirection.value === 'asc'
        ? valueA - valueB
        : valueB - valueA
    })
})

// Total halaman
const totalPages = computed(() =>
  Math.ceil(filteredCategories.value.length / pageSize)
)

// Data kategori pada halaman aktif
const paginatedCategories = computed(() => {
  const start = (currentPage.value - 1) * pageSize

  return filteredCategories.value.slice(
    start,
    start + pageSize
  )
})

// Nomor awal dan akhir data
const startItem = computed(() => {
  if (!filteredCategories.value.length) return 0
  return (currentPage.value - 1) * pageSize + 1
})

const endItem = computed(() =>
  Math.min(
    currentPage.value * pageSize,
    filteredCategories.value.length
  )
)

// Reset halaman ketika pencarian atau sorting berubah
watch([searchQuery, sortBy, sortDirection], () => {
  currentPage.value = 1
})

// Sorting
const toggleSort = (column) => {
  if (sortBy.value === column) {
    sortDirection.value =
      sortDirection.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortBy.value = column
    sortDirection.value = 'desc'
  }
}

const getSortIcon = (column) => {
  if (sortBy.value !== column) return '↕'

  return sortDirection.value === 'asc' ? '↑' : '↓'
}

// Navigasi halaman
const previousPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
  }
}

const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
  }
}

// Mengambil data kategori
onMounted(async () => {
  try {
    const response = await getCategories()

    if (
      response.status !== 'success' ||
      !Array.isArray(response.data)
    ) {
      throw new Error('Data kategori tidak valid')
    }

    categories.value = response.data

    console.log('Total kategori:', categories.value.length)

  } catch (err) {
    error.value = 'Gagal memuat tabel kategori produk.'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="rounded-xl border border-slate-700 bg-slate-900 p-6">

    <!-- Header -->
    <div class="mb-5 flex flex-wrap items-center justify-between gap-4">
      <div>
        <h3 class="text-lg font-semibold text-white">
          Product Category Details
        </h3>

        <p class="mt-1 text-sm text-slate-400">
          Detailed sales performance for all product categories
        </p>
      </div>

      <!-- Search -->
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Search category..."
        class="w-full rounded-lg border border-slate-700 bg-[#0b1120] px-4 py-2 text-sm text-white outline-none focus:border-blue-500 sm:w-64"
      />
    </div>

    <!-- Loading -->
    <div v-if="loading" class="py-10 text-center text-slate-400">
      Memuat data kategori...
    </div>

    <!-- Error -->
    <div v-else-if="error" class="py-10 text-center text-red-400">
      {{ error }}
    </div>

    <!-- Empty -->
    <div
      v-else-if="filteredCategories.length === 0"
      class="py-10 text-center text-slate-400"
    >
      Kategori tidak ditemukan.
    </div>

    <!-- Table -->
    <div v-else class="overflow-x-auto">
      <table class="w-full min-w-212.5 text-left text-sm">

        <thead class="border-b border-slate-700 text-slate-400">
          <tr>
            <th class="px-4 py-4">No</th>

            <th class="px-4 py-4">
              Product Category
            </th>

            <th class="px-4 py-4 text-right">
              <button
                @click="toggleSort('total_orders')"
                class="hover:text-blue-400"
              >
                Orders {{ getSortIcon('total_orders') }}
              </button>
            </th>

            <th class="px-4 py-4 text-right">
              <button
                @click="toggleSort('total_items_sold')"
                class="hover:text-blue-400"
              >
                Items Sold {{ getSortIcon('total_items_sold') }}
              </button>
            </th>

            <th class="px-4 py-4 text-right">
              <button
                @click="toggleSort('total_sales')"
                class="hover:text-blue-400"
              >
                Total Sales {{ getSortIcon('total_sales') }}
              </button>
            </th>

            <th class="px-4 py-4 text-right">
              Contribution
            </th>
          </tr>
        </thead>

        <tbody class="divide-y divide-slate-800 text-slate-300">
          <tr
            v-for="(item, index) in paginatedCategories"
            :key="item.product_category"
            class="transition hover:bg-slate-800/60"
          >
            <td class="px-4 py-4 text-slate-500">
              {{ (currentPage - 1) * pageSize + index + 1 }}
            </td>

            <td class="px-4 py-4 font-medium text-white">
              {{ item.product_category || 'Uncategorized' }}
            </td>

            <td class="px-4 py-4 text-right">
              {{ formatNumber(item.total_orders) }}
            </td>

            <td class="px-4 py-4 text-right">
              {{ formatNumber(item.total_items_sold) }}
            </td>

            <td class="px-4 py-4 text-right font-semibold text-emerald-400">
              {{ formatCurrency(item.total_sales) }}
            </td>

            <td class="px-4 py-4 text-right text-blue-400">
              {{ getContribution(item.total_sales) }}
            </td>
          </tr>
        </tbody>

      </table>
    </div>

    <!-- Footer dan Pagination -->
    <div
      v-if="!loading && !error"
      class="mt-5 flex flex-wrap items-center justify-between gap-4 border-t border-slate-800 pt-5"
    >
      <div class="text-sm text-slate-400">
        Showing
        <span class="font-semibold text-white">{{ startItem }}</span>
        -
        <span class="font-semibold text-white">{{ endItem }}</span>
        of
        <span class="font-semibold text-white">
          {{ filteredCategories.length }}
        </span>
        categories
      </div>

      <div class="flex items-center gap-3">
        <span class="text-sm text-slate-400">
          Page {{ currentPage }} of {{ totalPages }}
        </span>

        <button
          @click="previousPage"
          :disabled="currentPage === 1"
          class="rounded-lg border border-slate-700 px-3 py-2 text-sm text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Previous
        </button>

        <button
          @click="nextPage"
          :disabled="currentPage === totalPages || totalPages === 0"
          class="rounded-lg bg-blue-600 px-3 py-2 text-sm text-white transition hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Next
        </button>
      </div>
    </div>

  </div>
</template>
