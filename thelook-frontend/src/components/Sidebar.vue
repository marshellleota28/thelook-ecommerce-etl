
<template>
  <aside class="w-64 min-h-screen bg-[#111C32] border-r border-slate-700/50 flex flex-col">
    <!-- Logo -->
    <div class="px-6 py-6 border-b border-slate-700/50">
      <h1 class="text-xl font-bold text-white">
        TheLook<span class="text-blue-400">.</span>
      </h1>
      <p class="text-xs text-slate-400 mt-1">Ecommerce Analytics</p>
    </div>

    <!-- Navigation -->
    <nav class="flex-1 px-4 py-6 space-y-2">
      <p class="text-xs font-semibold text-slate-500 uppercase mb-4 px-3">
        Menu
      </p>

      <a
        href="#"
        class="flex items-center gap-3 px-3 py-3 rounded-lg bg-blue-600/20 text-blue-400"
      >
        <span>▦</span>
        <span class="text-sm font-medium">Overview</span>
      </a>

      <a
        href="#sales"
        class="flex items-center gap-3 px-3 py-3 rounded-lg text-slate-400 hover:bg-slate-700/40 hover:text-white transition"
      >
        <span>↗</span>
        <span class="text-sm">Sales Analytics</span>
      </a>

      <a
        href="#categories"
        class="flex items-center gap-3 px-3 py-3 rounded-lg text-slate-400 hover:bg-slate-700/40 hover:text-white transition"
      >
        <span>▤</span>
        <span class="text-sm">Product Categories</span>
      </a>

      <a
        href="#orders"
        class="flex items-center gap-3 px-3 py-3 rounded-lg text-slate-400 hover:bg-slate-700/40 hover:text-white transition"
      >
        <span>◷</span>
        <span class="text-sm">Order Status</span>
      </a>
    </nav>

    <!-- Footer -->
    <div class="px-6 py-5 border-t border-slate-700/50">
      <p class="text-xs text-slate-500">Data Warehouse</p>
      <p class="text-sm text-slate-300 mt-1">Google BigQuery</p>
      <p class="text-xs text-slate-500 mt-2">TheLook Ecommerce</p>
    </div>
  </aside>
</template>
