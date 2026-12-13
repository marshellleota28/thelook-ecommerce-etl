
<script setup>
import { ref, onMounted } from 'vue'
import { Doughnut } from 'vue-chartjs'
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
} from 'chart.js'

import { getCategories } from '../services/api'

ChartJS.register(
  ArcElement,
  Tooltip,
  Legend
)

const loading = ref(true)
const error = ref('')

const chartData = ref({
  labels: [],
  datasets: [
    {
      data: [],
      backgroundColor: [
        '#60A5FA',
        '#34D399',
        '#FBBF24',
        '#A78BFA',
        '#F87171',
        '#2DD4BF',
        '#FB923C',
        '#818CF8',
        '#E879F9',
        '#A3E635',
        '#64748B',
      ],
      borderColor: '#0f172a',
      borderWidth: 3,
      hoverOffset: 8,
    },
  ],
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  cutout: '65%',

  plugins: {
    legend: {
      position: 'right',
      labels: {
        color: '#cbd5e1',
        padding: 14,
        usePointStyle: true,
        pointStyle: 'circle',
      },
    },

    tooltip: {
      callbacks: {
        label: (context) => {
          const value = Number(context.raw || 0)
          const total = context.dataset.data.reduce(
            (sum, item) => sum + Number(item || 0),
            0
          )

          const percentage = total
            ? ((value / total) * 100).toFixed(2)
            : '0.00'

          return ` ${context.label}: $${value.toLocaleString(
            'en-US',
            { minimumFractionDigits: 2, maximumFractionDigits: 2 }
          )} (${percentage}%)`
        },
      },
    },
  },
}

onMounted(async () => {
  try {
    const response = await getCategories()

    if (
      response.status !== 'success' ||
      !Array.isArray(response.data)
    ) {
      throw new Error('Data kategori tidak valid')
    }

    const categories = [...response.data].sort(
      (a, b) => Number(b.total_sales) - Number(a.total_sales)
    )

    const topCategories = categories.slice(0, 10)
    const otherCategories = categories.slice(10)

    const labels = topCategories.map(
      item => item.product_category
    )

    const values = topCategories.map(
      item => Number(item.total_sales || 0)
    )

    if (otherCategories.length > 0) {
      labels.push('Other Categories')

      values.push(
        otherCategories.reduce(
          (sum, item) => sum + Number(item.total_sales || 0),
          0
        )
      )
    }

    chartData.value = {
      labels,
      datasets: [
        {
          ...chartData.value.datasets[0],
          data: values,
        },
      ],
    }

  } catch (err) {
    error.value = 'Gagal memuat kontribusi penjualan.'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div v-if="loading" class="py-10 text-center text-slate-400">
    Memuat kontribusi penjualan...
  </div>

  <div v-else-if="error" class="py-10 text-center text-red-400">
    {{ error }}
  </div>

  <div v-else class="relative h-[380px] w-full">
    <Doughnut
      :data="chartData"
      :options="chartOptions"
    />
  </div>
</template>
