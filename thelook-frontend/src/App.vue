<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

import KpiCards from './components/KpiCards.vue'
import MonthlySalesChart from './components/MonthlySalesChart.vue'
import ProductCategories from './components/ProductCategories.vue'
import OrderStatusChart from './components/OrderStatusChart.vue'
import SalesSummary from './components/SalesSummary.vue'
import ProductSummary from './components/ProductSummary.vue'
import ProductCategoryTable from './components/ProductCategoryTable.vue'
import ProductContributionChart from './components/ProductContributionChart.vue'

const activePage = ref('Dashboard')
const isMobileMenuOpen = ref(false)
const refreshKey = ref(0)
const currentTime = ref('')

const menuItems = [
  {
    name: 'Dashboard',
    icon: 'M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 013 19.875v-6.75zM9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 01-1.125-1.125V8.625zM16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25C20.496 3 21 3.504 21 4.125v15.75c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 01-1.125-1.125V4.125z',
    desc: 'Executive summary & key metrics',
  },
  {
    name: 'Sales Analytics',
    icon: 'M2.25 18L9 11.25l4.306 4.307a11.95 11.95 0 015.814-5.519l2.74-1.22m0 0l-5.94-2.28m5.94 2.28l-2.28 5.941',
    desc: 'Revenue trends & gross volume',
  },
  {
    name: 'Products',
    icon: 'M20.25 7.5l-.625 10.632a2.25 2.25 0 01-2.247 2.118H6.622a2.25 2.25 0 01-2.247-2.118L3.75 7.5M10 11.25h4M3.375 7.5h17.25c.621 0 1.125-.504 1.125-1.125v-1.5c0-.621-.504-1.125-1.125-1.125H3.375c-.621 0-1.125.504-1.125 1.125v1.5c0 .621.504 1.125 1.125 1.125z',
    desc: 'Catalog, categories & contribution',
  },
  {
    name: 'Orders',
    icon: 'M15.75 10.5V6a3.75 3.75 0 10-7.5 0v4.5m11.356-1.993l1.263 12c.07.665-.45 1.243-1.119 1.243H4.25a1.125 1.125 0 01-1.12-1.243l1.264-12A1.125 1.125 0 015.513 7.5h12.974c.576 0 1.059.435 1.119 1.007z',
    desc: 'Fulfillment & status distribution',
  },
]

const changePage = (page) => {
  activePage.value = page
  isMobileMenuOpen.value = false
}

const refreshData = () => {
  refreshKey.value++
}

let timer
const updateClock = () => {
  const now = new Date()
  currentTime.value = now.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

onMounted(() => {
  updateClock()
  timer = setInterval(updateClock, 60000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<template>
  <div class="min-h-screen bg-[#0B1120] text-slate-100 selection:bg-blue-500 selection:text-white">

    <!-- Mobile Menu Backdrop -->
    <div
      v-if="isMobileMenuOpen"
      @click="isMobileMenuOpen = false"
      class="fixed inset-0 z-40 bg-black/60 backdrop-blur-xs transition-opacity lg:hidden"
    ></div>

    <!-- SIDEBAR -->
    <aside
      class="fixed top-0 bottom-0 left-0 z-50 flex w-72 flex-col border-r border-slate-800/80 bg-[#0E172A] p-6 shadow-2xl transition-transform duration-300 ease-in-out lg:translate-x-0"
      :class="isMobileMenuOpen ? 'translate-x-0' : '-translate-x-full'"
    >
      <!-- Brand Header -->
      <div class="flex items-center justify-between pb-6 border-b border-slate-800/80">
        <div class="flex items-center gap-3">
          <div class="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-tr from-blue-600 to-cyan-400 shadow-lg shadow-blue-500/25">
            <svg class="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
            </svg>
          </div>
          <div>
            <h1 class="text-lg font-bold tracking-tight text-white flex items-center gap-1.5">
              TheLook
              <span class="rounded-md bg-blue-500/20 px-1.5 py-0.5 text-[10px] font-semibold text-blue-400">
                PRO
              </span>
            </h1>
            <p class="text-xs font-medium text-slate-400">Ecommerce Analytics</p>
          </div>
        </div>

        <button
          @click="isMobileMenuOpen = false"
          class="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white lg:hidden"
        >
          <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <!-- Navigation -->
      <div class="mt-6">
        <p class="px-3 text-[11px] font-bold tracking-wider text-slate-400 uppercase">
          Navigation Menu
        </p>
      </div>

      <nav class="mt-3 flex-1 space-y-1.5 overflow-y-auto">
        <button
          v-for="item in menuItems"
          :key="item.name"
          @click="changePage(item.name)"
          class="group relative flex w-full items-center gap-3.5 rounded-xl px-4 py-3 text-left transition-all duration-200"
          :class="activePage === item.name
            ? 'bg-gradient-to-r from-blue-600/20 to-blue-500/5 text-blue-400 border border-blue-500/30 shadow-md shadow-blue-900/20'
            : 'text-slate-400 hover:bg-slate-800/60 hover:text-slate-200 border border-transparent'"
        >
          <div
            v-if="activePage === item.name"
            class="absolute left-0 top-2 bottom-2 w-1 rounded-r-full bg-blue-500 shadow-sm shadow-blue-400"
          ></div>

          <svg
            class="h-5 w-5 shrink-0 transition-colors"
            :class="activePage === item.name ? 'text-blue-400' : 'text-slate-400 group-hover:text-slate-300'"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            stroke-width="1.8"
          >
            <path stroke-linecap="round" stroke-linejoin="round" :d="item.icon" />
          </svg>

          <div class="flex flex-col">
            <span class="text-sm font-semibold tracking-wide">
              {{ item.name }}
            </span>
            <span class="text-[11px] text-slate-400">
              {{ item.desc }}
            </span>
          </div>
        </button>
      </nav>

      <!-- Data Warehouse Live Status Widget -->
      <div class="mt-auto pt-4 border-t border-slate-800/80">
        <div class="rounded-xl border border-slate-800/90 bg-[#111C32]/80 p-3.5 backdrop-blur-xs">
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-2">
              <span class="relative flex h-2.5 w-2.5">
                <span class="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75"></span>
                <span class="relative inline-flex h-2.5 w-2.5 rounded-full bg-emerald-500"></span>
              </span>
              <span class="text-xs font-semibold text-slate-300">Google BigQuery</span>
            </div>
            <span class="rounded bg-emerald-500/10 px-1.5 py-0.5 text-[10px] font-medium text-emerald-400 border border-emerald-500/20">
              Live
            </span>
          </div>
          <p class="mt-2 text-[11px] text-slate-400">Medallion Data Warehouse</p>
          <p class="text-[10px] text-slate-400 truncate">thelook_gold & thelook_silver</p>
        </div>

        <div class="mt-3 text-center text-[11px] text-slate-400">
          TheLook Analytics Platform © 2026
        </div>
      </div>
    </aside>

    <!-- MAIN CONTENT -->
    <main class="min-h-screen transition-all duration-300 lg:ml-72 p-5 sm:p-8">

      <!-- TOP NAVBAR -->
      <header class="mb-8 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between rounded-2xl border border-slate-800/80 bg-[#0E172A]/70 px-6 py-4.5 shadow-xl backdrop-blur-md">
        
        <div class="flex items-center gap-3">
          <!-- Mobile Menu Toggle Button -->
          <button
            @click="isMobileMenuOpen = true"
            class="flex h-10 w-10 items-center justify-center rounded-xl border border-slate-700 bg-slate-800/80 text-slate-300 hover:text-white lg:hidden"
          >
            <svg class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>

          <div>
            <div class="flex items-center gap-2">
              <span class="text-xs font-medium text-blue-400 uppercase tracking-wider">Analytics</span>
              <span class="text-xs text-slate-400">/</span>
              <span class="text-xs font-medium text-slate-400">{{ activePage }}</span>
            </div>
            <h2 class="text-2xl font-bold tracking-tight text-white mt-0.5">
              {{ activePage === 'Dashboard' ? 'Executive Dashboard' : activePage }}
            </h2>
          </div>
        </div>

        <!-- Quick Info & Action Chips -->
        <div class="flex flex-wrap items-center gap-3">
          <div class="hidden sm:flex items-center gap-2 rounded-xl border border-slate-800 bg-[#111C32] px-3.5 py-2 text-xs text-slate-300 shadow-xs">
            <svg class="h-4 w-4 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
            </svg>
            <span>{{ currentTime }}</span>
          </div>

          <div class="flex items-center gap-2 rounded-xl border border-emerald-500/20 bg-emerald-500/10 px-3.5 py-2 text-xs font-semibold text-emerald-400 shadow-xs">
            <span class="h-2 w-2 rounded-full bg-emerald-400"></span>
            <span>BigQuery Data Warehouse</span>
          </div>

          <button
            @click="refreshData"
            class="flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-800/80 px-3.5 py-2 text-xs font-semibold text-slate-200 hover:bg-slate-700 hover:text-white transition shadow-xs"
            title="Refresh Data"
          >
            <svg class="h-4 w-4 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
              <path stroke-linecap="round" stroke-linejoin="round" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            <span class="hidden sm:inline">Refresh</span>
          </button>
        </div>

      </header>

      <!-- CONTENT BODY WITH SMOOTH KEY-BASED REFRESH -->
      <div :key="refreshKey">

        <!-- ========================================== -->
        <!-- TAB 1: DASHBOARD -->
        <!-- ========================================== -->
        <template v-if="activePage === 'Dashboard'">

          <!-- KPI Section -->
          <section>
            <div class="mb-4 flex items-center justify-between">
              <div>
                <h3 class="text-lg font-bold tracking-tight text-white flex items-center gap-2">
                  <span class="h-2.5 w-2.5 rounded-full bg-blue-500"></span>
                  Key Performance Indicators
                </h3>
                <p class="text-xs text-slate-400 mt-0.5">High-level snapshot of business health across all channels</p>
              </div>
            </div>

            <KpiCards />
          </section>

          <!-- Middle Charts Grid -->
          <section class="mt-8 grid grid-cols-1 gap-6 xl:grid-cols-2">

            <!-- Card 1: Monthly Sales -->
            <div class="rounded-2xl border border-slate-800/80 bg-[#111C32] p-6 shadow-xl shadow-black/20 transition-all duration-300 hover:border-slate-700">
              <div class="flex items-center justify-between border-b border-slate-800/80 pb-4">
                <div>
                  <h3 class="text-base font-bold text-white flex items-center gap-2">
                    <span class="h-2 w-2 rounded-full bg-blue-400"></span>
                    Monthly Sales Trend
                  </h3>
                  <p class="text-xs text-slate-400 mt-0.5">Historical gross sales volume from gold monthly data mart</p>
                </div>
                <span class="rounded-full bg-blue-500/10 px-2.5 py-1 text-xs font-medium text-blue-400 border border-blue-500/20">
                  Revenue ($)
                </span>
              </div>

              <div class="mt-5">
                <MonthlySalesChart />
              </div>
            </div>

            <!-- Card 2: Product Categories (Line 110 Overhaul) -->
            <div class="rounded-2xl border border-slate-800/80 bg-[#111C32] p-6 shadow-xl shadow-black/20 transition-all duration-300 hover:border-slate-700">
              <div class="flex items-center justify-between border-b border-slate-800/80 pb-4">
                <div>
                  <h3 class="text-base font-bold text-white flex items-center gap-2">
                    <span class="h-2 w-2 rounded-full bg-emerald-400"></span>
                    Product Categories
                  </h3>
                  <p class="text-xs text-slate-400 mt-0.5">Top 10 product categories ranked by total sales</p>
                </div>
                <span class="rounded-full bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-400 border border-emerald-500/20">
                  Top 10
                </span>
              </div>

              <div class="mt-5">
                <ProductCategories
                  :chart-height="320"
                  :max-categories="10"
                />
              </div>
            </div>

          </section>

          <!-- Bottom: Order Status Analytics Card -->
          <section class="mt-8 rounded-2xl border border-slate-800/80 bg-[#111C32] p-6 shadow-xl shadow-black/20 transition-all duration-300 hover:border-slate-700">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between border-b border-slate-800/80 pb-4 gap-2">
              <div>
                <h3 class="text-base font-bold text-white flex items-center gap-2">
                  <span class="h-2 w-2 rounded-full bg-amber-400"></span>
                  Order Status Analytics
                </h3>
                <p class="text-xs text-slate-400 mt-0.5">
                  Distribution of customer orders based on current fulfillment status
                </p>
              </div>
              <span class="self-start sm:self-auto rounded-full bg-amber-500/10 px-2.5 py-1 text-xs font-medium text-amber-400 border border-amber-500/20">
                Fulfillment Health
              </span>
            </div>

            <div class="mt-5">
              <OrderStatusChart />
            </div>
          </section>

        </template>


        <!-- ========================================== -->
        <!-- TAB 2: SALES ANALYTICS -->
        <!-- ========================================== -->
        <template v-else-if="activePage === 'Sales Analytics'">

          <section>
            <div class="mb-4">
              <h3 class="text-lg font-bold tracking-tight text-white flex items-center gap-2">
                <span class="h-2.5 w-2.5 rounded-full bg-blue-500"></span>
                Sales Performance Overview
              </h3>
              <p class="text-xs text-slate-400 mt-0.5">Aggregated sales summary and average order performance</p>
            </div>

            <SalesSummary />
          </section>

          <section class="mt-8 rounded-2xl border border-slate-800/80 bg-[#111C32] p-6 shadow-xl shadow-black/20 transition-all duration-300 hover:border-slate-700">
            <div class="flex items-center justify-between border-b border-slate-800/80 pb-4">
              <div>
                <h3 class="text-base font-bold text-white flex items-center gap-2">
                  <span class="h-2 w-2 rounded-full bg-blue-400"></span>
                  Monthly Sales Trend
                </h3>
                <p class="text-xs text-slate-400 mt-0.5">Continuous timeline of monthly revenue across all stores</p>
              </div>
              <span class="rounded-full bg-blue-500/10 px-2.5 py-1 text-xs font-medium text-blue-400 border border-blue-500/20">
                Time Series
              </span>
            </div>

            <div class="mt-6">
              <MonthlySalesChart />
            </div>
          </section>

        </template>


        <!-- ========================================== -->
        <!-- TAB 3: PRODUCTS -->
        <!-- ========================================== -->
        <template v-else-if="activePage === 'Products'">

          <!-- Product KPI Summary -->
          <section>
            <div class="mb-4">
              <h3 class="text-lg font-bold tracking-tight text-white flex items-center gap-2">
                <span class="h-2.5 w-2.5 rounded-full bg-purple-500"></span>
                Product Performance Overview
              </h3>
              <p class="text-xs text-slate-400 mt-0.5">Catalog breadth, inventory volume and category count</p>
            </div>

            <ProductSummary />
          </section>

        <!-- Product Categories - Full Width -->
        <section class="mt-8 grid grid-cols-1 gap-6">

          <div class="w-full rounded-xl border border-slate-700 bg-slate-900 p-6 shadow-xl shadow-black/20 transition-all duration-300 hover:border-slate-600">

            <div class="flex items-center justify-between border-b border-slate-800/80 pb-4">
              <div>
                <h3 class="flex items-center gap-2 text-base font-bold text-white">
                  <span class="h-2 w-2 rounded-full bg-lime-400"></span>
                  Sales by Category
                </h3>
                <p class="mt-0.5 text-xs text-slate-400">
                  Breakdown of gross sales across product categories
                </p>
              </div>

              <span class="rounded-full border border-lime-500/20 bg-lime-500/10 px-2.5 py-1 text-xs font-medium text-lime-400">
                All Categories
              </span>
            </div>

            <div class="mt-5 w-full">
              <ProductCategories :chart-height="700" />
            </div>

          </div>
        </section>

          <section class="mt-8 grid grid-cols-1 gap-6">
            <!-- Product Sales Contribution Doughnut -->
            <div class="rounded-2xl border border-slate-800/80 bg-[#111C32] p-6 shadow-xl shadow-black/20 transition-all duration-300 hover:border-slate-700">
              <div class="flex items-center justify-between border-b border-slate-800/80 pb-4">
                <div>
                  <h3 class="text-base font-bold text-white flex items-center gap-2">
                    <span class="h-2 w-2 rounded-full bg-purple-400"></span>
                    Sales Contribution Share
                  </h3>
                  <p class="text-xs text-slate-400 mt-0.5">Proportional revenue share by category</p>
                </div>
                <span class="rounded-full bg-purple-500/10 px-2.5 py-1 text-xs font-medium text-purple-400 border border-purple-500/20">
                  Share (%)
                </span>
              </div>

              <div class="mt-5 flex items-center justify-center">
                <ProductContributionChart />
              </div>
            </div>
          </section>

          <!-- Detailed Category Table -->
          <section class="mt-8">
            <ProductCategoryTable />
          </section>

        </template>


        <!-- ========================================== -->
        <!-- TAB 4: ORDERS -->
        <!-- ========================================== -->
        <template v-else-if="activePage === 'Orders'">

          <section class="rounded-2xl border border-slate-800/80 bg-[#111C32] p-6 shadow-xl shadow-black/20 transition-all duration-300 hover:border-slate-700">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between border-b border-slate-800/80 pb-4 gap-2">
              <div>
                <h3 class="text-base font-bold text-white flex items-center gap-2">
                  <span class="h-2 w-2 rounded-full bg-amber-400"></span>
                  Order Status Analytics
                </h3>
                <p class="text-xs text-slate-400 mt-0.5">
                  Complete breakdown of order fulfillment pipeline
                </p>
              </div>
              <span class="self-start sm:self-auto rounded-full bg-amber-500/10 px-2.5 py-1 text-xs font-medium text-amber-400 border border-amber-500/20">
                Logistics & Orders
              </span>
            </div>

            <div class="mt-6">
              <OrderStatusChart />
            </div>
          </section>

          <!-- Order Status Explanatory Cards -->
          <section class="mt-6 grid grid-cols-1 sm:grid-cols-3 gap-5">
            <div class="rounded-xl border border-slate-800 bg-[#111C32]/70 p-4">
              <div class="flex items-center gap-2">
                <span class="h-2 w-2 rounded-full bg-emerald-400"></span>
                <span class="text-sm font-semibold text-slate-200">Complete & Shipped</span>
              </div>
              <p class="mt-2 text-xs text-slate-400 leading-relaxed">
                Orders successfully processed, dispatched, or delivered to customers.
              </p>
            </div>

            <div class="rounded-xl border border-slate-800 bg-[#111C32]/70 p-4">
              <div class="flex items-center gap-2">
                <span class="h-2 w-2 rounded-full bg-blue-400"></span>
                <span class="text-sm font-semibold text-slate-200">Processing</span>
              </div>
              <p class="mt-2 text-xs text-slate-400 leading-relaxed">
                Active orders currently undergoing fulfillment and distribution center packing.
              </p>
            </div>

            <div class="rounded-xl border border-slate-800 bg-[#111C32]/70 p-4">
              <div class="flex items-center gap-2">
                <span class="h-2 w-2 rounded-full bg-rose-400"></span>
                <span class="text-sm font-semibold text-slate-200">Cancelled & Returned</span>
              </div>
              <p class="mt-2 text-xs text-slate-400 leading-relaxed">
                Orders reversed prior to shipment or returned post-delivery.
              </p>
            </div>
          </section>

        </template>

      </div>

    </main>
  </div>
</template>
