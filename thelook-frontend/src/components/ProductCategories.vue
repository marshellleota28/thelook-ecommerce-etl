
<script setup>
import { ref, onMounted } from 'vue'
import { Bar } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js'

import { getCategories } from '../services/api'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
)

// Pengaturan tinggi dan jumlah kategori
const props = defineProps({
  chartHeight: {
    type: Number,
    default: 450,
  },
  maxCategories: {
    type: Number,
    default: 0,
  },
})

const loading = ref(true)
const error = ref('')

const chartData = ref({
  labels: [],
  datasets: [
    {
      label: 'Total Sales',
      data: [],
      backgroundColor: '#60A5FA',
      borderRadius: 5,
      barThickness: 14,
      maxBarThickness: 18,
    },
  ],
})

const chartOptions = {
  indexAxis: 'y',
  responsive: true,
  maintainAspectRatio: false,

  plugins: {
    legend: {
      position: 'top',
      labels: {
        color: '#cbd5e1',
      },
    },
    tooltip: {
      callbacks: {
        label: (context) =>
          ' $' + Number(context.raw).toLocaleString('en-US', {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
          }),
      },
    },
  },

  scales: {
    x: {
      beginAtZero: true,
      ticks: {
        color: '#94a3b8',
      },
      grid: {
        color: 'rgba(148, 163, 184, 0.1)',
      },
    },
    y: {
      ticks: {
        color: '#cbd5e1',
        autoSkip: false,
      },
      grid: {
        display: false,
      },
    },
  },
}

onMounted(async () => {
  try {
    const response = await getCategories()

    if (response.status !== 'success' || !Array.isArray(response.data)) {
      throw new Error('Data kategori tidak valid')
    }

    // Urutkan kategori berdasarkan total sales terbesar
    let categories = [...response.data].sort(
      (a, b) => Number(b.total_sales) - Number(a.total_sales)
    )

    // Batasi jumlah kategori jika maxCategories lebih dari 0
    if (props.maxCategories > 0) {
      categories = categories.slice(0, props.maxCategories)
    }

    // Masukkan data ke grafik
    chartData.value = {
      labels: categories.map(item => item.product_category),
      datasets: [
        {
          label: 'Total Sales',
          data: categories.map(item => Number(item.total_sales || 0)),
          backgroundColor: '#60A5FA',
          borderRadius: 5,
          barThickness: 14,
          maxBarThickness: 18,
        },
      ],
    }

    console.log('Jumlah kategori ditampilkan:', categories.length)
    console.log('Data grafik:', chartData.value)

  } catch (err) {
    error.value = 'Gagal memuat data Product Categories.'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div v-if="loading" class="py-10 text-center text-slate-400">
    Memuat data kategori produk...
  </div>

  <div v-else-if="error" class="py-10 text-center text-red-400">
    {{ error }}
  </div>

  <div
    v-else
    class="relative w-full"
    :style="{ height: `${props.chartHeight}px` }"
  >
    <Bar
      :key="chartData.labels.length"
      :data="chartData"
      :options="chartOptions"
    />
  </div>
</template>
