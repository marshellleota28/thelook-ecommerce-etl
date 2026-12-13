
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

import { getOrderStatus } from '../services/api'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend
)

const loading = ref(true)
const error = ref('')

const chartData = ref({
  labels: [],
  datasets: [
    {
      label: 'Total Orders',
      data: [],
      backgroundColor: '#60A5FA',
      borderRadius: 6,
      borderSkipped: false,
    },
  ],
})

const chartOptions = {
  indexAxis: 'y',
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      labels: {
        color: '#CBD5E1',
      },
    },
    tooltip: {
      callbacks: {
        label: (context) =>
          'Orders: ' + Number(context.raw).toLocaleString('en-US'),
      },
    },
  },
  scales: {
    x: {
      beginAtZero: true,
      ticks: {
        color: '#94A3B8',
        callback: (value) =>
          Number(value).toLocaleString('en-US'),
      },
      grid: {
        color: 'rgba(148, 163, 184, 0.1)',
      },
    },
    y: {
      ticks: {
        color: '#CBD5E1',
      },
      grid: {
        display: false,
      },
    },
  },
}

onMounted(async () => {
  try {
    const response = await getOrderStatus()

    if (response.status !== 'success') {
      throw new Error('Gagal mengambil data order status')
    }

    chartData.value.labels = response.data.map(
      (item) => item.order_status
    )

    chartData.value.datasets[0].data = response.data.map(
      (item) => Number(item.total_orders)
    )
  } catch (err) {
    error.value = 'Gagal memuat data Order Status.'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div v-if="loading" class="text-slate-400">
    Memuat grafik status pesanan...
  </div>

  <div v-else-if="error" class="text-red-400">
    {{ error }}
  </div>

  <div v-else class="h-80">
    <Bar :data="chartData" :options="chartOptions" />
  </div>
</template>
