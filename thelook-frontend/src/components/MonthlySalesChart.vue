
<script setup>
import { ref, onMounted } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js'

import { getMonthlySales } from '../services/api'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const loading = ref(true)
const error = ref('')
const chartData = ref({
  labels: [],
  datasets: [
    {
      label: 'Gross Sales',
      data: [],
      borderColor: '#60A5FA',
      backgroundColor: 'rgba(96, 165, 250, 0.15)',
      fill: true,
      tension: 0.35,
      pointRadius: 2,
    },
  ],
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      labels: { color: '#CBD5E1' },
    },
    tooltip: {
      callbacks: {
        label: (context) =>
          'Sales: $' + Number(context.raw).toLocaleString('en-US'),
      },
    },
  },
  scales: {
    x: {
      ticks: { color: '#94A3B8' },
      grid: { color: 'rgba(148, 163, 184, 0.1)' },
    },
    y: {
      ticks: {
        color: '#94A3B8',
        callback: (value) =>
          '$' + Number(value).toLocaleString('en-US'),
      },
      grid: { color: 'rgba(148, 163, 184, 0.1)' },
    },
  },
}

onMounted(async () => {
  try {
    const response = await getMonthlySales()

    if (response.status !== 'success') {
      throw new Error('Gagal mengambil data penjualan')
    }

    chartData.value.labels = response.data.map(
      (item) => item.sales_month
    )

    chartData.value.datasets[0].data = response.data.map(
      (item) => Number(item.total_sales)
    )
  } catch (err) {
    error.value = 'Gagal memuat data Monthly Sales.'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div v-if="loading" class="text-slate-400">
    Memuat grafik penjualan...
  </div>

  <div v-else-if="error" class="text-red-400">
    {{ error }}
  </div>

  <div v-else class="h-80">
    <Line :data="chartData" :options="chartOptions" />
  </div>
</template>
