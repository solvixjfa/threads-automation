<template>
  <div class="space-y-5">
    <!-- TOP ACTION HEADER -->
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-xl md:text-2xl font-bold tracking-tight">Sales &amp; Product BI</h1>
          <span class="text-[10px] font-bold uppercase px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
            Chart.js Live
          </span>
        </div>
        <p class="text-xs theme-text-muted mt-0.5">
          Atribusi CRM Leads, Riwayat Interaksi &amp; Billing User Ixiera • Interaktif &amp; siap export HD.
        </p>
      </div>

      <div class="flex items-center gap-2">
        <button
          type="button"
          @click="fetchAnalytics"
          :disabled="loading"
          class="btn btn-secondary btn-sm flex items-center gap-1.5"
        >
          <RefreshCw class="w-3.5 h-3.5" :class="{ 'animate-spin': loading }" />
          <span>Refresh</span>
        </button>

        <button
          type="button"
          @click="downloadHdReport"
          :disabled="loading || exporting"
          class="btn btn-primary btn-sm flex items-center gap-1.5 font-bold"
        >
          <Download class="w-3.5 h-3.5" />
          <span>{{ exporting ? 'Rendering...' : 'Download BI (HD)' }}</span>
        </button>
      </div>
    </div>

    <!-- BI FILTER BAR -->
    <div class="card p-3.5 space-y-2.5">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="flex items-center gap-1.5 text-xs font-bold">
          <Filter class="w-3.5 h-3.5 text-indigo-400" />
          <span>Filter Cohort &amp; Laporan Harian</span>
        </div>
        <button
          v-if="hasActiveFilter"
          type="button"
          @click="resetFilters"
          class="text-[11px] font-bold text-indigo-400 hover:underline"
        >
          Reset Filter
        </button>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
        <div>
          <label class="block text-[10px] font-bold uppercase theme-text-muted mb-1">Periode Waktu</label>
          <select v-model="periodFilter" class="input w-full text-xs font-bold">
            <option value="all">Semua Waktu (All-Time)</option>
            <option value="today">Hari Ini (Daily Snapshot)</option>
            <option value="7d">7 Hari Terakhir</option>
            <option value="30d">30 Hari Terakhir</option>
          </select>
        </div>

        <div>
          <label class="block text-[10px] font-bold uppercase theme-text-muted mb-1">Platform</label>
          <select v-model="platformFilter" class="input w-full text-xs font-bold">
            <option value="all">Semua Platform</option>
            <option v-for="pl in PLATFORMS" :key="pl.key" :value="pl.key">{{ pl.label }}</option>
          </select>
        </div>

        <div>
          <label class="block text-[10px] font-bold uppercase theme-text-muted mb-1">Segmen / Produk</label>
          <select v-model="productFilter" class="input w-full text-xs font-bold">
            <option value="all">Semua Status &amp; Produk</option>
            <option value="paid">Paid Customers Only</option>
            <option value="registered">Semua Terdaftar Ixiera (Trial + Free + Paid)</option>
            <option value="replied">Replied / Warm Leads</option>
            <option value="stalled">Stalled (1-Touch Tanpa Jadwal FU)</option>
          </select>
        </div>
      </div>
    </div>

    <div v-if="loading" class="p-10 text-center text-sm theme-text-muted animate-pulse">
      Memuat grafik BI, interaksi CRM &amp; atribusi produk...
    </div>

    <template v-else>
      <!-- SUMMARY CONTEXT STRIP -->
      <div class="card p-3.5 border-l-4 border-l-indigo-500 flex flex-wrap items-center justify-between gap-2">
        <div>
          <div class="text-[10px] font-bold uppercase tracking-wider text-indigo-400">
            {{ periodLabel }} &bull; {{ platformLabel }}
          </div>
          <div class="text-sm font-bold mt-0.5">
            Cohort: {{ metrics.totalLeads }} Leads &bull; {{ metrics.contacted }} Contacted &bull; {{ metrics.registeredTotal }} Registered ({{ metrics.paidCount }} Paid)
            <span v-if="inboundEmailCount > 0" class="text-xs font-normal theme-text-muted">
              &bull; Web Inbound: {{ inboundEmailCount }} Email Leads
            </span>
          </div>
        </div>
        <div class="text-xs font-bold px-2.5 py-1 rounded-lg bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
          Attributed MRR: Rp {{ metrics.attributedMrr.toLocaleString('id-ID') }}
        </div>
      </div>

      <!-- ROW 1: 4 COLOR-CODED KPI SCORECARDS -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <div class="card p-3.5 border-t-2 border-t-indigo-500">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted">Total Pipeline</span>
            <span class="w-2 h-2 rounded-full bg-indigo-500"></span>
          </div>
          <div class="text-2xl font-black text-indigo-400 mt-1">{{ metrics.totalLeads }}</div>
          <div class="text-[11px] theme-text-muted mt-0.5">
            {{ metrics.uncontacted }} Uncontacted ({{ metrics.uncontactedPct }}%)
          </div>
        </div>

        <div class="card p-3.5 border-t-2 border-t-sky-500">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted">Outreach Coverage</span>
            <span class="w-2 h-2 rounded-full bg-sky-500"></span>
          </div>
          <div class="text-2xl font-black text-sky-400 mt-1">{{ metrics.coveragePct }}%</div>
          <div class="text-[11px] theme-text-muted mt-0.5">
            {{ metrics.contacted }} / {{ metrics.totalLeads }} Leads Contacted
          </div>
        </div>

        <div class="card p-3.5 border-t-2 border-t-teal-500">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted">True Reply Rate</span>
            <span class="w-2 h-2 rounded-full bg-teal-500"></span>
          </div>
          <div class="text-2xl font-black text-teal-400 mt-1">{{ metrics.replyRatePct }}%</div>
          <div class="text-[11px] theme-text-muted mt-0.5">
            {{ metrics.replied }} Replied &bull; {{ metrics.interestedOrWarm }} Warm
          </div>
        </div>

        <div class="card p-3.5 border-t-2 border-t-emerald-500">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted">Paid Conversion</span>
            <span class="w-2 h-2 rounded-full bg-emerald-500"></span>
          </div>
          <div class="text-2xl font-black text-emerald-400 mt-1">{{ metrics.paidRatePct }}%</div>
          <div class="text-[11px] font-semibold text-emerald-300 mt-0.5">
            {{ metrics.paidCount }} Paid &bull; Rp {{ metrics.attributedMrr.toLocaleString('id-ID') }}
          </div>
        </div>
      </div>

      <!-- ROW 2: DAILY OUTREACH & REPLY TREND (CHART.JS LINE) -->
      <div class="card p-4">
        <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
          <div>
            <h2 class="text-sm font-bold flex items-center gap-1.5">
              <TrendingUp class="w-4 h-4 text-indigo-400" />
              <span>Daily Outreach &amp; Reply Momentum (14 Hari Terakhir)</span>
            </h2>
            <p class="text-[11px] theme-text-muted">
              Tren harian aktivitas outreach terkirim vs prospek yang merespons / konversi
            </p>
          </div>
        </div>
        <div class="h-56 w-full">
          <Line :data="dailyTrendChartData" :options="dailyTrendChartOptions" />
        </div>
      </div>

      <!-- ROW 3: 2-COLUMN CHART.JS VISUALS -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <!-- LEFT: CHANNEL VOLUME VS REPLY RATE (GROUPED BAR) -->
        <div class="card p-4">
          <div class="mb-3">
            <h2 class="text-sm font-bold flex items-center gap-1.5">
              <BarChart3 class="w-4 h-4 text-sky-400" />
              <span>Channel Volume vs. Reply Rate (%)</span>
            </h2>
            <p class="text-[11px] theme-text-muted">
              Perbandingan jumlah outreach terkirim (biru) dan rasio balasan (hijau)
            </p>
          </div>
          <div v-if="channelRows.length === 0" class="h-64 flex items-center justify-center text-xs theme-text-muted">
            Belum ada data channel pada filter ini.
          </div>
          <div v-else class="h-64 w-full">
            <Bar :data="channelChartData" :options="channelChartOptions" />
          </div>
        </div>

        <!-- RIGHT: PIPELINE CONVERSION FUNNEL (HORIZONTAL BAR) -->
        <div class="card p-4">
          <div class="mb-3">
            <h2 class="text-sm font-bold flex items-center gap-1.5">
              <BarChart3 class="w-4 h-4 text-emerald-400" />
              <span>Pipeline Conversion Funnel (N = {{ metrics.totalLeads }})</span>
            </h2>
            <p class="text-[11px] theme-text-muted">
              Tahapan konversi dari lead masuk hingga menjadi pelanggan berbayar
            </p>
          </div>
          <div class="h-64 w-full">
            <Bar :data="funnelChartData" :options="funnelChartOptions" />
          </div>
        </div>
      </div>

      <!-- ROW 4: DOUGHNUT CHARTS (FOLLOW-UP CADENCE + PRODUCT TIER MIX) -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <!-- LEFT: FOLLOW-UP CADENCE DOUGHNUT -->
        <div class="card p-4">
          <div class="mb-2">
            <h2 class="text-sm font-bold flex items-center gap-1.5">
              <PieChart class="w-4 h-4 text-rose-400" />
              <span>Follow-Up Cadence Audit (n = {{ cadence.n }})</span>
            </h2>
            <p class="text-[11px] theme-text-muted">
              Bottleneck: <span class="text-rose-400 font-bold">{{ cadence.stalledPct }}% ({{ cadence.stalledCount }} leads)</span> baru 1x kontak tanpa jadwal FU
            </p>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 items-center gap-3">
            <div class="h-52 w-full">
              <Doughnut :data="cadenceChartData" :options="doughnutOptions" />
            </div>
            <div class="space-y-2 text-xs">
              <div class="flex items-center justify-between p-2 rounded-lg bg-rose-500/10 border border-rose-500/20">
                <span class="flex items-center gap-2 font-semibold text-rose-300">
                  <span class="w-2.5 h-2.5 rounded-full bg-rose-500"></span>
                  Single-Touch Stalled
                </span>
                <span class="font-bold text-rose-300">{{ cadence.stalledCount }} ({{ cadence.stalledPct }}%)</span>
              </div>
              <div class="flex items-center justify-between p-2 rounded-lg bg-amber-500/10 border border-amber-500/20">
                <span class="flex items-center gap-2 font-semibold text-amber-300">
                  <span class="w-2.5 h-2.5 rounded-full bg-amber-500"></span>
                  Scheduled / Multi-FU
                </span>
                <span class="font-bold text-amber-300">{{ cadence.scheduledOrMultiCount }} ({{ cadence.scheduledOrMultiPct }}%)</span>
              </div>
              <div class="flex items-center justify-between p-2 rounded-lg bg-emerald-500/10 border border-emerald-500/20">
                <span class="flex items-center gap-2 font-semibold text-emerald-300">
                  <span class="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
                  Replied / Active
                </span>
                <span class="font-bold text-emerald-300">{{ cadence.repliedCount }} ({{ cadence.repliedPct }}%)</span>
              </div>
              <div class="flex items-center justify-between p-2 rounded-lg theme-bg-sec border theme-border">
                <span class="flex items-center gap-2 font-semibold theme-text-muted">
                  <span class="w-2.5 h-2.5 rounded-full bg-slate-500"></span>
                  Closed / No Response
                </span>
                <span class="font-bold">{{ cadence.closedCount }} ({{ cadence.closedPct }}%)</span>
              </div>
            </div>
          </div>
        </div>

        <!-- RIGHT: PRODUCT & PLAN MIX DOUGHNUT -->
        <div class="card p-4">
          <div class="mb-2">
            <h2 class="text-sm font-bold flex items-center gap-1.5">
              <PieChart class="w-4 h-4 text-violet-400" />
              <span>Product &amp; Plan Tier Mix</span>
            </h2>
            <p class="text-[11px] theme-text-muted">
              Distribusi paket Ixiera dari prospek yang sudah registrasi / upgrade
            </p>
          </div>
          <div v-if="productRows.length === 0" class="h-52 flex items-center justify-center text-xs theme-text-muted">
            Belum ada prospek yang terdaftar di periode/filter ini.
          </div>
          <div v-else class="grid grid-cols-1 sm:grid-cols-2 items-center gap-3">
            <div class="h-52 w-full">
              <Doughnut :data="productChartData" :options="doughnutOptions" />
            </div>
            <div class="space-y-1.5 text-xs max-h-52 overflow-y-auto pr-1">
              <div
                v-for="prod in productRows"
                :key="prod.key"
                class="flex items-center justify-between p-2 rounded-lg theme-bg-sec border theme-border"
              >
                <span class="flex items-center gap-2 font-bold truncate pr-2">
                  <span class="w-2.5 h-2.5 rounded-full shrink-0" :style="{ backgroundColor: prod.color }"></span>
                  <span class="truncate">{{ prod.label }}</span>
                </span>
                <span class="font-bold shrink-0">
                  {{ prod.leadsCount }} <span class="theme-text-muted font-normal">({{ prod.sharePct }}%)</span>
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- ROW 5: PRODUCT & PLAN ATTRIBUTION TABLE -->
      <div class="card p-4">
        <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
          <div>
            <h2 class="text-sm font-bold">Product &amp; Plan Attribution Matrix</h2>
            <p class="text-[11px] theme-text-muted">
              Labeling produk Ixiera hasil konversi prospek (auto-matched dengan database user)
            </p>
          </div>
          <span class="text-xs font-bold px-2.5 py-1 rounded bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
            Total MRR: Rp {{ metrics.attributedMrr.toLocaleString('id-ID') }}
          </span>
        </div>

        <div class="overflow-x-auto">
          <table class="w-full text-xs border-collapse">
            <thead>
              <tr class="theme-bg-sec border-b theme-border text-[10px] font-bold uppercase tracking-wider theme-text-muted">
                <th class="py-2 px-2.5 text-left">Product / Plan Tier</th>
                <th class="py-2 px-2.5 text-left">Stage</th>
                <th class="py-2 px-2.5 text-right">Leads</th>
                <th class="py-2 px-2.5 text-right">Share</th>
                <th class="py-2 px-2.5 text-right">Unit Price</th>
                <th class="py-2 px-2.5 text-right">Attributed MRR</th>
              </tr>
            </thead>
            <tbody class="divide-y theme-border">
              <tr v-for="prod in productRows" :key="prod.key">
                <td class="py-2 px-2.5 font-bold flex items-center gap-2">
                  <span class="w-2 h-2 rounded-full" :style="{ backgroundColor: prod.color }"></span>
                  <span>{{ prod.label }}</span>
                </td>
                <td class="py-2 px-2.5 theme-text-muted">{{ prod.stage }}</td>
                <td class="py-2 px-2.5 text-right font-bold">{{ prod.leadsCount }}</td>
                <td class="py-2 px-2.5 text-right theme-text-muted">{{ prod.sharePct }}%</td>
                <td class="py-2 px-2.5 text-right theme-text-muted">
                  {{ prod.unitPrice > 0 ? 'Rp ' + prod.unitPrice.toLocaleString('id-ID') : 'Rp 0' }}
                </td>
                <td class="py-2 px-2.5 text-right font-black text-emerald-400">
                  Rp {{ prod.totalMrr.toLocaleString('id-ID') }}
                </td>
              </tr>
              <tr class="theme-bg-sec border-t-2 theme-border font-black">
                <td class="py-2 px-2.5">TOTAL REGISTERED &amp; PAID</td>
                <td class="py-2 px-2.5">All Tiers</td>
                <td class="py-2 px-2.5 text-right">{{ metrics.registeredTotal }}</td>
                <td class="py-2 px-2.5 text-right">100.0%</td>
                <td class="py-2 px-2.5 text-right">-</td>
                <td class="py-2 px-2.5 text-right text-emerald-400">Rp {{ metrics.attributedMrr.toLocaleString('id-ID') }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- ROW 6: CHANNEL EFFICIENCY MATRIX -->
      <div class="card p-4">
        <div class="mb-3">
          <h2 class="text-sm font-bold">Channel Attribution &amp; Conversion Efficiency Matrix</h2>
          <p class="text-[11px] theme-text-muted">
            Perbandingan volume pengiriman, rasio balasan, registrasi akun, dan yield relatif terhadap rata-rata
          </p>
        </div>

        <div class="overflow-x-auto">
          <table class="w-full text-xs border-collapse">
            <thead>
              <tr class="theme-bg-sec border-b theme-border text-[10px] font-bold uppercase tracking-wider theme-text-muted">
                <th class="py-2 px-2.5 text-left">Channel / Segment</th>
                <th class="py-2 px-2.5 text-left">Platform</th>
                <th class="py-2 px-2.5 text-right">Sent</th>
                <th class="py-2 px-2.5 text-right">Share</th>
                <th class="py-2 px-2.5 text-right">Replies</th>
                <th class="py-2 px-2.5 text-right">Reply %</th>
                <th class="py-2 px-2.5 text-right">Reg / Trial</th>
                <th class="py-2 px-2.5 text-right">Paid</th>
                <th class="py-2 px-2.5 text-right">Relative Yield</th>
              </tr>
            </thead>
            <tbody class="divide-y theme-border">
              <tr v-for="row in channelRows" :key="row.channel">
                <td class="py-2 px-2.5 font-bold">{{ row.channel }}</td>
                <td class="py-2 px-2.5">
                  <span class="text-[10px] font-bold px-2 py-0.5 rounded-full border" :class="row.badgeClass">
                    {{ row.platformLabel }}
                  </span>
                </td>
                <td class="py-2 px-2.5 text-right">{{ row.contacted }}</td>
                <td class="py-2 px-2.5 text-right theme-text-muted">{{ row.volumeSharePct }}%</td>
                <td class="py-2 px-2.5 text-right">{{ row.replied }}</td>
                <td class="py-2 px-2.5 text-right font-bold text-sky-400">{{ row.replyRatePct }}%</td>
                <td class="py-2 px-2.5 text-right">{{ row.registered }}</td>
                <td class="py-2 px-2.5 text-right font-bold text-emerald-400">{{ row.paid }}</td>
                <td class="py-2 px-2.5 text-right">
                  <span
                    class="text-[10px] font-bold px-2 py-0.5 rounded"
                    :class="row.yieldLabel.includes('Paid')
                      ? 'bg-emerald-500/15 text-emerald-400'
                      : row.yieldLabel.includes('Yield') && !row.yieldLabel.startsWith('0%')
                        ? 'bg-sky-500/15 text-sky-400'
                        : 'theme-bg-sec theme-text-muted'"
                  >
                    {{ row.yieldLabel }}
                  </span>
                </td>
              </tr>
              <tr class="theme-bg-sec border-t-2 theme-border font-black">
                <td class="py-2 px-2.5">TOTAL / BLENDED</td>
                <td class="py-2 px-2.5">All</td>
                <td class="py-2 px-2.5 text-right">{{ metrics.contacted }}</td>
                <td class="py-2 px-2.5 text-right">100.0%</td>
                <td class="py-2 px-2.5 text-right">{{ metrics.replied }}</td>
                <td class="py-2 px-2.5 text-right text-sky-400">{{ metrics.replyRatePct }}%</td>
                <td class="py-2 px-2.5 text-right">{{ metrics.registeredTotal }}</td>
                <td class="py-2 px-2.5 text-right text-emerald-400">{{ metrics.paidCount }}</td>
                <td class="py-2 px-2.5 text-right text-emerald-400">{{ metrics.paidRatePct }}% Conv</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- ROW 7: NICHE LABELS & 1-TAP TEMPLATE ATTRIBUTION -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div class="card p-4">
          <h2 class="text-sm font-bold mb-0.5">Lead Segment &amp; Feature Interest</h2>
          <p class="text-[11px] theme-text-muted mb-3">
            Distribusi label niche &amp; kebutuhan fitur prospek
          </p>
          <div class="space-y-2.5">
            <div v-for="seg in segmentRows.slice(0, 6)" :key="seg.label" class="space-y-1">
              <div class="flex justify-between text-xs">
                <span class="font-bold truncate pr-2">{{ seg.label }}</span>
                <span class="theme-text-muted shrink-0">
                  {{ seg.total }} leads &bull; <span class="text-emerald-400 font-semibold">{{ seg.replied }} reply ({{ seg.replyRatePct }}%)</span>
                </span>
              </div>
              <div class="h-2 theme-bg-sec rounded-full overflow-hidden">
                <div class="h-full bg-gradient-to-r from-indigo-500 to-sky-400 rounded-full" :style="{ width: seg.sharePct + '%' }"></div>
              </div>
            </div>
          </div>
        </div>

        <div class="card p-4">
          <h2 class="text-sm font-bold mb-0.5">1-Tap Outreach Template Attribution</h2>
          <p class="text-[11px] theme-text-muted mb-3">
            Performa copywriting template berdasarkan log interaksi aktual
          </p>
          <div v-if="templateRows.length === 0" class="py-8 text-center text-xs theme-text-muted">
            Belum ada log interaksi 1-Tap Outreach pada filter ini.
          </div>
          <div v-else class="overflow-x-auto">
            <table class="w-full text-xs border-collapse">
              <thead>
                <tr class="theme-bg-sec border-b theme-border text-[10px] font-bold uppercase tracking-wider theme-text-muted">
                  <th class="py-1.5 px-2.5 text-left">Template</th>
                  <th class="py-1.5 px-2.5 text-right">Sent</th>
                  <th class="py-1.5 px-2.5 text-right">Reply %</th>
                  <th class="py-1.5 px-2.5 text-right">Reg / Paid</th>
                </tr>
              </thead>
              <tbody class="divide-y theme-border">
                <tr v-for="tpl in templateRows" :key="tpl.name">
                  <td class="py-1.5 px-2.5 font-bold">{{ tpl.name }}</td>
                  <td class="py-1.5 px-2.5 text-right">{{ tpl.used }}</td>
                  <td class="py-1.5 px-2.5 text-right font-bold text-sky-400">{{ tpl.replyRatePct }}%</td>
                  <td class="py-1.5 px-2.5 text-right font-bold text-emerald-400">{{ tpl.registered }} ({{ tpl.paid }} paid)</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import {
  Chart as ChartJS,
  Title,
  Tooltip,
  Legend,
  BarElement,
  LineElement,
  PointElement,
  ArcElement,
  CategoryScale,
  LinearScale,
  Filler,
  type ChartData,
  type ChartOptions,
} from 'chart.js'
import { Bar, Doughnut, Line } from 'vue-chartjs'
import { supabase } from '../../lib/supabase'
import { useNotify } from '../../composables/useNotify'
import { RefreshCw, Download, Filter, TrendingUp, BarChart3, PieChart } from 'lucide-vue-next'
import {
  type PlatformKey,
  type CrmLead,
  type IxieraAccountMatch,
  PLATFORMS,
  CHANNEL_OPTIONS,
  detectLeadPlatform,
  getPlatformConfig,
  formatIxieraPlan,
} from './crm/crmPlatforms'

ChartJS.register(
  Title,
  Tooltip,
  Legend,
  BarElement,
  LineElement,
  PointElement,
  ArcElement,
  CategoryScale,
  LinearScale,
  Filler
)

interface InteractionLog {
  id: string
  lead_id: string
  interaction_date: string
  interaction_type: string
  prospect_response: string | null
  outcome_notes: string | null
}

interface EnrichedLead extends CrmLead {
  platform: PlatformKey
  platformLabel: string
  badgeClass: string
  matchedUser: IxieraAccountMatch | null
  effectiveComm: string
  effectiveConv: 'Potential' | 'Interested' | 'Registered' | 'Trial Started' | 'Paid'
  productKey: string
  productLabel: string
  productPrice: number
  segmentLabel: string
  touchCount: number
}

const ADMIN_API_BASE = 'https://api.ixiera.online/api/v1/admin'
const CHAT_ADMIN_API_BASE = 'https://api.ixiera.online/api/v1/chat/admin'

const PRODUCT_CATALOG: Record<string, { label: string; price: number; stage: string; rank: number; color: string }> = {
  agency:      { label: 'Agency BYOK',     price: 249000, stage: 'Paid Subscription', rank: 1, color: '#8B5CF6' },
  business:    { label: 'Business Plan',   price: 179000, stage: 'Paid Subscription', rank: 2, color: '#6366F1' },
  pro:         { label: 'Pro Plan',        price: 99000,  stage: 'Paid Subscription', rank: 3, color: '#0EA5E9' },
  starter:     { label: 'Starter Plan',    price: 59000,  stage: 'Paid Subscription', rank: 4, color: '#14B8A6' },
  paid_credit: { label: 'Pro Token (100)', price: 29000,  stage: 'Paid Credit',       rank: 5, color: '#10B981' },
  paid_byok:   { label: 'Pro BYOK',        price: 19000,  stage: 'Paid BYOK',         rank: 6, color: '#22C55E' },
  trial:       { label: 'Free Trial (7d)', price: 0,      stage: 'Active Trial',      rank: 7, color: '#F59E0B' },
  none:        { label: 'Registered Free', price: 0,      stage: 'Account Created',   rank: 8, color: '#94A3B8' },
}

const { showToast } = useNotify()

const rawLeads = ref<CrmLead[]>([])
const rawInteractions = ref<InteractionLog[]>([])
const ixieraUserMap = ref<Record<string, IxieraAccountMatch>>({})
const inboundEmailCount = ref(0)

const loading = ref(true)
const exporting = ref(false)

const periodFilter = ref<'all' | 'today' | '7d' | '30d'>('all')
const platformFilter = ref<'all' | PlatformKey>('all')
const productFilter = ref<'all' | 'paid' | 'registered' | 'replied' | 'stalled'>('all')

const hasActiveFilter = computed(() =>
  periodFilter.value !== 'all' || platformFilter.value !== 'all' || productFilter.value !== 'all'
)

function resetFilters() {
  periodFilter.value = 'all'
  platformFilter.value = 'all'
  productFilter.value = 'all'
}

const todayFormatted = computed(() =>
  new Date().toLocaleDateString('en-US', { day: '2-digit', month: 'short', year: 'numeric' })
)

const periodLabel = computed(() => {
  if (periodFilter.value === 'today') return 'Today'
  if (periodFilter.value === '7d') return 'Last 7 Days'
  if (periodFilter.value === '30d') return 'Last 30 Days'
  return 'All-Time Cohort'
})

const platformLabel = computed(() =>
  platformFilter.value === 'all' ? 'All Platforms' : getPlatformConfig(platformFilter.value).label
)

function detectSegmentTag(lead: CrmLead): string {
  const cleanNiche = (lead.niche || '').trim()
  if (cleanNiche) {
    return cleanNiche.charAt(0).toUpperCase() + cleanNiche.slice(1)
  }
  const blob = `${lead.pain_point || ''} ${lead.notes || ''}`.toLowerCase()
  if (blob.includes('reply') || blob.includes('balas') || blob.includes('komentar')) return 'AI Reply & Comments'
  if (blob.includes('ide') || blob.includes('konten') || blob.includes('hook') || blob.includes('writer')) return 'AI Content Planner'
  if (blob.includes('jadwal') || blob.includes('schedule') || blob.includes('konsisten')) return 'Auto Scheduler'
  if (blob.includes('agency') || blob.includes('klien') || blob.includes('multi')) return 'Multi-Account / Agency'
  return 'General Creator / Untagged'
}

const interactionsByLead = computed(() => {
  const map = new Map<string, InteractionLog[]>()
  for (const item of rawInteractions.value) {
    const arr = map.get(item.lead_id) || []
    arr.push(item)
    map.set(item.lead_id, arr)
  }
  return map
})

const enrichedLeads = computed<EnrichedLead[]>(() => {
  return rawLeads.value.map(lead => {
    const handleKey = (lead.threads_handle || '').toLowerCase().replace(/^@/, '')
    const matchedUser = handleKey ? ixieraUserMap.value[handleKey] || null : null
    const logs = interactionsByLead.value.get(lead.id) || []
    const platform = detectLeadPlatform(lead)
    const platformCfg = getPlatformConfig(platform)

    const isPaidPlan = matchedUser && ['agency', 'business', 'pro', 'starter', 'paid_credit', 'paid_byok'].includes(matchedUser.plan)
    let effectiveConv: EnrichedLead['effectiveConv'] = 'Potential'
    if (isPaidPlan || lead.conversion_status === 'Paid') {
      effectiveConv = 'Paid'
    } else if (matchedUser?.plan === 'trial' || lead.conversion_status === 'Trial Started') {
      effectiveConv = 'Trial Started'
    } else if (matchedUser || lead.conversion_status === 'Activated') {
      effectiveConv = 'Registered'
    } else if (lead.conversion_status === 'Interested') {
      effectiveConv = 'Interested'
    }

    let productKey = 'unregistered'
    let productLabel = 'Unregistered Lead'
    let productPrice = 0
    if (matchedUser) {
      productKey = matchedUser.plan || 'none'
      const info = PRODUCT_CATALOG[productKey]
      productLabel = info ? info.label : formatIxieraPlan(productKey)
      productPrice = info ? info.price : 0
    } else if (effectiveConv === 'Paid') {
      productKey = 'manual_paid'
      productLabel = 'Paid (Manual CRM)'
    } else if (effectiveConv === 'Trial Started') {
      productKey = 'manual_trial'
      productLabel = 'Trial (Manual CRM)'
    }

    const hasResponseLog = logs.some(l => !!(l.prospect_response && l.prospect_response.trim()))
    const touchCount = logs.length > 0 ? logs.length : (lead.comm_status !== 'Not Contacted' ? 1 : 0)

    let effectiveComm = lead.comm_status || 'Not Contacted'
    if (
      effectiveComm === 'Replied' ||
      hasResponseLog ||
      ['Registered', 'Trial Started', 'Paid'].includes(effectiveConv)
    ) {
      effectiveComm = 'Replied'
    } else if (effectiveComm === 'Not Contacted' && touchCount > 0) {
      effectiveComm = 'Contacted'
    }

    return {
      ...lead,
      platform,
      platformLabel: platformCfg.label,
      badgeClass: platformCfg.badgeClass,
      matchedUser,
      effectiveComm,
      effectiveConv,
      productKey,
      productLabel,
      productPrice,
      segmentLabel: detectSegmentTag(lead),
      touchCount,
    }
  })
})

const scopedLeads = computed(() => {
  const now = new Date()
  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime()
  const sevenDaysAgo = now.getTime() - 7 * 86400000
  const thirtyDaysAgo = now.getTime() - 30 * 86400000

  return enrichedLeads.value.filter(lead => {
    if (platformFilter.value !== 'all' && lead.platform !== platformFilter.value) return false

    if (periodFilter.value !== 'all') {
      const refIso = lead.last_contacted_at || lead.created_at
      const ts = refIso ? new Date(refIso).getTime() : 0
      if (periodFilter.value === 'today' && ts < startOfToday) return false
      if (periodFilter.value === '7d' && ts < sevenDaysAgo) return false
      if (periodFilter.value === '30d' && ts < thirtyDaysAgo) return false
    }

    if (productFilter.value === 'paid' && lead.effectiveConv !== 'Paid') return false
    if (productFilter.value === 'registered' && !['Registered', 'Trial Started', 'Paid'].includes(lead.effectiveConv)) return false
    if (productFilter.value === 'replied' && lead.effectiveComm !== 'Replied') return false
    if (productFilter.value === 'stalled') {
      const isStalled =
        lead.effectiveComm !== 'Not Contacted' &&
        lead.effectiveComm !== 'Replied' &&
        lead.effectiveComm !== 'Not Interested' &&
        lead.touchCount <= 1 &&
        !lead.next_followup_at
      if (!isStalled) return false
    }

    return true
  })
})

function fmtPct(num: number, den: number): string {
  if (den <= 0) return '0.00'
  return ((num / den) * 100).toFixed(2)
}

const metrics = computed(() => {
  const totalLeads = scopedLeads.value.length
  const contactedList = scopedLeads.value.filter(l => l.effectiveComm !== 'Not Contacted')
  const contacted = contactedList.length
  const uncontacted = Math.max(0, totalLeads - contacted)
  const replied = scopedLeads.value.filter(l => l.effectiveComm === 'Replied').length
  const interestedOrWarm = scopedLeads.value.filter(
    l => l.effectiveComm === 'Replied' || ['Interested', 'Trial Started', 'Registered', 'Paid'].includes(l.effectiveConv)
  ).length
  const registeredTotal = scopedLeads.value.filter(
    l => ['Registered', 'Trial Started', 'Paid'].includes(l.effectiveConv)
  ).length
  const paidLeads = scopedLeads.value.filter(l => l.effectiveConv === 'Paid')
  const paidCount = paidLeads.length

  const seenUserIds = new Set<string>()
  let attributedMrr = 0
  for (const lead of paidLeads) {
    if (lead.matchedUser?.user_id) {
      if (!seenUserIds.has(lead.matchedUser.user_id)) {
        seenUserIds.add(lead.matchedUser.user_id)
        attributedMrr += lead.productPrice
      }
    } else {
      attributedMrr += lead.productPrice
    }
  }

  return {
    totalLeads,
    contacted,
    uncontacted,
    uncontactedPct: fmtPct(uncontacted, totalLeads),
    coveragePct: fmtPct(contacted, totalLeads),
    replied,
    interestedOrWarm,
    replyRatePct: fmtPct(replied, contacted),
    registeredTotal,
    paidCount,
    paidRatePct: fmtPct(paidCount, contacted),
    attributedMrr,
  }
})

const funnelStages = computed(() => {
  const tot = metrics.value.totalLeads
  const items = [
    { label: '1. Captured', fullLabel: '1. Total Leads Captured', count: tot, color: '#6366F1' },
    { label: '2. Contacted', fullLabel: '2. Contacted / Outreach Sent', count: metrics.value.contacted, color: '#0EA5E9' },
    { label: '3. Replied / Warm', fullLabel: '3. Replied / Warm Conversation', count: metrics.value.interestedOrWarm, color: '#14B8A6' },
    { label: '4. Trial / Reg', fullLabel: '4. Trial / Account Registered', count: metrics.value.registeredTotal, color: '#F59E0B' },
    { label: '5. Paid Customer', fullLabel: '5. Paid Product Customer', count: metrics.value.paidCount, color: '#10B981' },
  ]
  return items.map(item => ({
    ...item,
    pct: fmtPct(item.count, tot),
  }))
})

const productRows = computed(() => {
  const regLeads = scopedLeads.value.filter(l => ['Registered', 'Trial Started', 'Paid'].includes(l.effectiveConv))
  const totalReg = regLeads.length
  const map = new Map<string, {
    key: string
    label: string
    stage: string
    unitPrice: number
    rank: number
    color: string
    leadsCount: number
    seenUsers: Set<string>
    totalMrr: number
  }>()

  for (const lead of regLeads) {
    const meta = PRODUCT_CATALOG[lead.productKey] || {
      label: lead.productLabel,
      price: lead.productPrice,
      stage: lead.effectiveConv,
      rank: 99,
      color: '#6366F1',
    }
    if (!map.has(lead.productKey)) {
      map.set(lead.productKey, {
        key: lead.productKey,
        label: meta.label,
        stage: meta.stage,
        unitPrice: meta.price,
        rank: meta.rank,
        color: meta.color,
        leadsCount: 0,
        seenUsers: new Set<string>(),
        totalMrr: 0,
      })
    }
    const bucket = map.get(lead.productKey)!
    bucket.leadsCount += 1
    if (lead.matchedUser?.user_id) {
      if (!bucket.seenUsers.has(lead.matchedUser.user_id)) {
        bucket.seenUsers.add(lead.matchedUser.user_id)
        bucket.totalMrr += meta.price
      }
    } else {
      bucket.totalMrr += meta.price
    }
  }

  return Array.from(map.values())
    .sort((a, b) => a.rank - b.rank || b.leadsCount - a.leadsCount)
    .map(r => ({
      ...r,
      sharePct: fmtPct(r.leadsCount, totalReg),
    }))
})

const channelRows = computed(() => {
  const totalContacted = metrics.value.contacted
  const blendedReplyRate = totalContacted > 0 ? metrics.value.replied / totalContacted : 0

  const discovered = Array.from(
    new Set(scopedLeads.value.map(l => (l.outreach_channel || 'Cold DM').trim() || 'Cold DM'))
  )
  const channels = [...CHANNEL_OPTIONS, ...discovered.filter(c => !CHANNEL_OPTIONS.includes(c))]

  return channels
    .map(ch => {
      const group = scopedLeads.value.filter(l => ((l.outreach_channel || 'Cold DM').trim() || 'Cold DM') === ch)
      const contactedGroup = group.filter(l => l.effectiveComm !== 'Not Contacted')
      const contacted = contactedGroup.length
      const replied = contactedGroup.filter(l => l.effectiveComm === 'Replied').length
      const registered = group.filter(l => ['Registered', 'Trial Started', 'Paid'].includes(l.effectiveConv)).length
      const paid = group.filter(l => l.effectiveConv === 'Paid').length

      const platCounts: Record<string, { label: string; badgeClass: string; count: number }> = {}
      for (const g of group) {
        if (!platCounts[g.platform]) {
          platCounts[g.platform] = { label: g.platformLabel, badgeClass: g.badgeClass, count: 0 }
        }
        platCounts[g.platform].count++
      }
      const topPlat = Object.values(platCounts).sort((a, b) => b.count - a.count)[0] || {
        label: '-',
        badgeClass: 'theme-bg-sec theme-border theme-text-muted',
      }

      const chReplyRate = contacted > 0 ? replied / contacted : 0
      let yieldLabel = '0% Yield'
      if (paid > 0 && blendedReplyRate > 0) {
        const mult = (chReplyRate / blendedReplyRate).toFixed(1)
        yieldLabel = `${mult}x + Paid`
      } else if (replied > 0 && blendedReplyRate > 0) {
        const mult = (chReplyRate / blendedReplyRate).toFixed(1)
        yieldLabel = `${mult}x Yield`
      }

      return {
        channel: ch,
        platformLabel: topPlat.label,
        badgeClass: topPlat.badgeClass,
        total: group.length,
        contacted,
        volumeSharePct: fmtPct(contacted, totalContacted),
        replied,
        replyRatePct: fmtPct(replied, contacted),
        registered,
        paid,
        yieldLabel,
      }
    })
    .filter(r => r.contacted > 0)
    .sort((a, b) => b.contacted - a.contacted)
})

const cadence = computed(() => {
  const contactedLeads = scopedLeads.value.filter(l => l.effectiveComm !== 'Not Contacted')
  const n = contactedLeads.length

  let repliedCount = 0
  let closedCount = 0
  let scheduledOrMultiCount = 0
  let stalledCount = 0

  for (const lead of contactedLeads) {
    if (lead.effectiveComm === 'Replied') {
      repliedCount++
    } else if (lead.effectiveComm === 'No Response' || lead.effectiveComm === 'Not Interested') {
      closedCount++
    } else if (lead.touchCount > 1 || !!lead.next_followup_at) {
      scheduledOrMultiCount++
    } else {
      stalledCount++
    }
  }

  return {
    n,
    stalledCount,
    stalledPct: fmtPct(stalledCount, n),
    scheduledOrMultiCount,
    scheduledOrMultiPct: fmtPct(scheduledOrMultiCount, n),
    closedCount,
    closedPct: fmtPct(closedCount, n),
    repliedCount,
    repliedPct: fmtPct(repliedCount, n),
  }
})

const segmentRows = computed(() => {
  const tot = scopedLeads.value.length
  const map = new Map<string, { label: string; total: number; replied: number; paid: number }>()
  for (const lead of scopedLeads.value) {
    const key = lead.segmentLabel
    if (!map.has(key)) map.set(key, { label: key, total: 0, replied: 0, paid: 0 })
    const item = map.get(key)!
    item.total++
    if (lead.effectiveComm === 'Replied') item.replied++
    if (lead.effectiveConv === 'Paid') item.paid++
  }
  return Array.from(map.values())
    .sort((a, b) => b.total - a.total)
    .map(r => ({
      ...r,
      sharePct: fmtPct(r.total, tot),
      replyRatePct: fmtPct(r.replied, r.total),
    }))
})

const templateRows = computed(() => {
  const leadMap = new Map(scopedLeads.value.map(l => [l.id, l]))
  const buckets = new Map<string, { name: string; leadIds: Set<string> }>()

  for (const log of rawInteractions.value) {
    if (!leadMap.has(log.lead_id)) continue
    const note = (log.outcome_notes || '').trim()
    if (!note.startsWith('1-Tap Outreach')) continue
    const m = note.match(/^1-Tap Outreach \((.+)\)$/)
    const tplName = m?.[1] || 'Default: Sapaan Kenalan'
    if (!buckets.has(tplName)) buckets.set(tplName, { name: tplName, leadIds: new Set() })
    buckets.get(tplName)!.leadIds.add(log.lead_id)
  }

  return Array.from(buckets.values())
    .map(b => {
      const leadsInTpl = Array.from(b.leadIds).map(id => leadMap.get(id)!).filter(Boolean)
      const used = leadsInTpl.length
      const replied = leadsInTpl.filter(l => l.effectiveComm === 'Replied').length
      const registered = leadsInTpl.filter(l => ['Registered', 'Trial Started', 'Paid'].includes(l.effectiveConv)).length
      const paid = leadsInTpl.filter(l => l.effectiveConv === 'Paid').length
      return {
        name: b.name,
        used,
        replied,
        replyRatePct: fmtPct(replied, used),
        registered,
        paid,
      }
    })
    .filter(r => r.used > 0)
    .sort((a, b) => b.used - a.used)
})

// =========================================================================
// CHART.JS CONFIGURATIONS (COLORFUL & INTERACTIVE)
// =========================================================================
const dailyTrendData = computed(() => {
  const days: { key: string; label: string; outreach: number; replies: number }[] = []
  const now = new Date()
  for (let i = 13; i >= 0; i--) {
    const d = new Date(now.getFullYear(), now.getMonth(), now.getDate() - i)
    const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
    const label = d.toLocaleDateString('id-ID', { day: '2-digit', month: 'short' })
    days.push({ key, label, outreach: 0, replies: 0 })
  }
  const dayMap = new Map(days.map(d => [d.key, d]))

  for (const lead of scopedLeads.value) {
    const refIso = lead.last_contacted_at || lead.created_at
    if (!refIso) continue
    const dt = new Date(refIso)
    if (isNaN(dt.getTime())) continue
    const k = `${dt.getFullYear()}-${String(dt.getMonth() + 1).padStart(2, '0')}-${String(dt.getDate()).padStart(2, '0')}`
    const bucket = dayMap.get(k)
    if (!bucket) continue
    if (lead.effectiveComm !== 'Not Contacted') bucket.outreach++
    if (lead.effectiveComm === 'Replied' || ['Registered', 'Trial Started', 'Paid'].includes(lead.effectiveConv)) {
      bucket.replies++
    }
  }
  return days
})

const dailyTrendChartData = computed<ChartData<'line'>>(() => ({
  labels: dailyTrendData.value.map(d => d.label),
  datasets: [
    {
      label: 'Outreach Sent',
      data: dailyTrendData.value.map(d => d.outreach),
      borderColor: '#6366F1',
      backgroundColor: 'rgba(99, 102, 241, 0.16)',
      pointBackgroundColor: '#6366F1',
      pointRadius: 3.5,
      tension: 0.35,
      fill: true,
    },
    {
      label: 'Replies & Conversions',
      data: dailyTrendData.value.map(d => d.replies),
      borderColor: '#10B981',
      backgroundColor: 'rgba(16, 185, 129, 0.18)',
      pointBackgroundColor: '#10B981',
      pointRadius: 4,
      tension: 0.35,
      fill: true,
    },
  ],
}))

const dailyTrendChartOptions: ChartOptions<'line'> = {
  responsive: true,
  maintainAspectRatio: false,
  interaction: { mode: 'index', intersect: false },
  plugins: {
    legend: {
      position: 'top',
      labels: { color: '#94A3B8', boxWidth: 12, font: { size: 11, weight: 'bold' } },
    },
  },
  scales: {
    x: {
      grid: { color: 'rgba(148, 163, 184, 0.1)' },
      ticks: { color: '#94A3B8', font: { size: 10 } },
    },
    y: {
      beginAtZero: true,
      grid: { color: 'rgba(148, 163, 184, 0.1)' },
      ticks: { color: '#94A3B8', font: { size: 10 }, precision: 0 },
    },
  },
}

const channelChartData = computed<ChartData<'bar'>>(() => {
  const top = channelRows.value.slice(0, 6)
  return {
    labels: top.map(c => c.channel),
    datasets: [
      {
        label: 'Outreach Sent',
        data: top.map(c => c.contacted),
        backgroundColor: '#3B82F6',
        borderRadius: 6,
        yAxisID: 'y',
      },
      {
        label: 'Reply Rate (%)',
        data: top.map(c => Number(c.replyRatePct)),
        backgroundColor: '#10B981',
        borderRadius: 6,
        yAxisID: 'y1',
      },
    ],
  }
})

const channelChartOptions: ChartOptions<'bar'> = {
  responsive: true,
  maintainAspectRatio: false,
  interaction: { mode: 'index', intersect: false },
  plugins: {
    legend: {
      position: 'top',
      labels: { color: '#94A3B8', boxWidth: 12, font: { size: 11, weight: 'bold' } },
    },
  },
  scales: {
    x: {
      grid: { display: false },
      ticks: { color: '#94A3B8', font: { size: 10 } },
    },
    y: {
      type: 'linear',
      position: 'left',
      beginAtZero: true,
      grid: { color: 'rgba(148, 163, 184, 0.1)' },
      ticks: { color: '#60A5FA', font: { size: 10 }, precision: 0 },
    },
    y1: {
      type: 'linear',
      position: 'right',
      beginAtZero: true,
      grid: { drawOnChartArea: false },
      ticks: { color: '#34D399', font: { size: 10 } },
    },
  },
}

const funnelChartData = computed<ChartData<'bar'>>(() => ({
  labels: funnelStages.value.map(s => `${s.label} (${s.pct}%)`),
  datasets: [
    {
      label: 'Leads',
      data: funnelStages.value.map(s => s.count),
      backgroundColor: funnelStages.value.map(s => s.color),
      borderRadius: 6,
    },
  ],
}))

const funnelChartOptions: ChartOptions<'bar'> = {
  indexAxis: 'y',
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false },
  },
  scales: {
    x: {
      beginAtZero: true,
      grid: { color: 'rgba(148, 163, 184, 0.1)' },
      ticks: { color: '#94A3B8', font: { size: 10 }, precision: 0 },
    },
    y: {
      grid: { display: false },
      ticks: { color: '#CBD5E1', font: { size: 11, weight: 'bold' } },
    },
  },
}

const cadenceChartData = computed<ChartData<'doughnut'>>(() => ({
  labels: ['Single-Touch Stalled', 'Scheduled / Multi-FU', 'Replied / Active', 'Closed / No Response'],
  datasets: [
    {
      data: [
        cadence.value.stalledCount,
        cadence.value.scheduledOrMultiCount,
        cadence.value.repliedCount,
        cadence.value.closedCount,
      ],
      backgroundColor: ['#F43F5E', '#F59E0B', '#10B981', '#64748B'],
      borderWidth: 0,
    },
  ],
}))

const productChartData = computed<ChartData<'doughnut'>>(() => ({
  labels: productRows.value.map(p => p.label),
  datasets: [
    {
      data: productRows.value.map(p => p.leadsCount),
      backgroundColor: productRows.value.map(p => p.color),
      borderWidth: 0,
    },
  ],
}))

const doughnutOptions: ChartOptions<'doughnut'> = {
  responsive: true,
  maintainAspectRatio: false,
  cutout: '64%',
  plugins: {
    legend: { display: false },
  },
}

async function fetchAnalytics() {
  loading.value = true
  try {
    const { data: { session } } = await supabase.auth.getSession()
    const headers: Record<string, string> = session?.access_token
      ? { Authorization: `Bearer ${session.access_token}` }
      : {}

    const [leadsRes, intRes, usersRes, emailRes] = await Promise.all([
      supabase
        .from('crm_leads')
        .select('id, threads_handle, threads_url, status, notes, niche, outreach_channel, pain_point, interest_level, comm_status, conversion_status, last_contacted_at, next_followup_at, created_at'),
      supabase
        .from('crm_interactions')
        .select('id, lead_id, interaction_date, interaction_type, prospect_response, outcome_notes'),
      headers.Authorization
        ? fetch(`${ADMIN_API_BASE}/users`, { headers }).then(r => (r.ok ? r.json() : null)).catch(() => null)
        : Promise.resolve(null),
      headers.Authorization
        ? fetch(`${CHAT_ADMIN_API_BASE}/email-leads`, { headers }).then(r => (r.ok ? r.json() : null)).catch(() => null)
        : Promise.resolve(null),
    ])

    if (leadsRes.error) throw leadsRes.error
    rawLeads.value = (leadsRes.data || []) as CrmLead[]
    rawInteractions.value = (intRes.data || []) as InteractionLog[]

    if (usersRes?.success && Array.isArray(usersRes.users)) {
      const byUserId: Record<string, string[]> = {}
      for (const u of usersRes.users) {
        const uname = (u.username || '').toLowerCase().replace(/^@/, '')
        if (!uname || uname === '-') continue
        if (!byUserId[u.user_id]) byUserId[u.user_id] = []
        byUserId[u.user_id].push(uname)
      }

      const map: Record<string, IxieraAccountMatch> = {}
      for (const u of usersRes.users) {
        const uname = (u.username || '').toLowerCase().replace(/^@/, '')
        if (!uname || uname === '-') continue
        const allHandles = byUserId[u.user_id] || [uname]
        map[uname] = {
          user_id: u.user_id,
          email: u.email || '',
          username: uname,
          plan: u.plan || 'none',
          role: u.role || 'user',
          credit_balance: u.credit_balance || 0,
          account_count: u.account_count || allHandles.length,
          sibling_handles: allHandles.filter(h => h !== uname),
        }
      }
      ixieraUserMap.value = map
    }

    if (Array.isArray(emailRes?.leads)) {
      inboundEmailCount.value = emailRes.leads.length
    }
  } catch (err: any) {
    showToast('Gagal memuat BI Analytics: ' + err.message, 'error')
  } finally {
    loading.value = false
  }
}

// =========================================================================
// 2K HD FULL-COLOR BI REPORT GENERATOR (2160 x 2700 PX, 4:5 PORTRAIT)
// =========================================================================
function drawRoundRect(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  r: number,
  fill: string,
  stroke?: string,
  lineWidth = 2
) {
  ctx.beginPath()
  ctx.moveTo(x + r, y)
  ctx.arcTo(x + w, y, x + w, y + h, r)
  ctx.arcTo(x + w, y + h, x, y + h, r)
  ctx.arcTo(x, y + h, x, y, r)
  ctx.arcTo(x, y, x + w, y, r)
  ctx.closePath()
  ctx.fillStyle = fill
  ctx.fill()
  if (stroke) {
    ctx.lineWidth = lineWidth
    ctx.strokeStyle = stroke
    ctx.stroke()
  }
}

function fitText(ctx: CanvasRenderingContext2D, text: string, maxWidth: number): string {
  if (ctx.measureText(text).width <= maxWidth) return text
  let trimmed = text
  while (trimmed.length > 1 && ctx.measureText(trimmed + '...').width > maxWidth) {
    trimmed = trimmed.slice(0, -1)
  }
  return trimmed + '...'
}

async function downloadHdReport() {
  if (exporting.value) return
  exporting.value = true

  try {
    const W = 2160
    const H = 2700
    const canvas = document.createElement('canvas')
    canvas.width = W
    canvas.height = H
    const ctx = canvas.getContext('2d')!
    const fontStack = '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'

    // Clean Light-Slate Background
    ctx.fillStyle = '#F8FAFC'
    ctx.fillRect(0, 0, W, H)

    const M = 110
    const CW = W - M * 2 // 1940

    // Executive Dark-Navy Header Banner
    drawRoundRect(ctx, M, 80, CW, 210, 22, '#0F172A')
    ctx.fillStyle = '#6366F1'
    ctx.fillRect(M, 80, 14, 210)

    ctx.textAlign = 'left'
    ctx.font = `700 22px ${fontStack}`
    ctx.fillStyle = '#38BDF8'
    ctx.fillText(`IXIERA BUSINESS INTELLIGENCE   |   ${periodLabel.value.toUpperCase()} (${platformLabel.value.toUpperCase()})`, M + 44, 134)

    ctx.font = `800 50px ${fontStack}`
    ctx.fillStyle = '#FFFFFF'
    ctx.fillText('Outbound Funnel & Product Conversion Audit', M + 44, 200)

    ctx.font = `500 25px ${fontStack}`
    ctx.fillStyle = '#94A3B8'
    ctx.fillText(
      `Cohort: ${metrics.value.totalLeads} Leads  •  Active Outreach: ${metrics.value.contacted} DMs  •  Registered: ${metrics.value.registeredTotal} (${metrics.value.paidCount} Paid)`,
      M + 44,
      250
    )

    // ROW 1: 4 COLORFUL KPI CARDS (y = 322, h = 220)
    const kpiCards = [
      {
        title: 'TOTAL PIPELINE',
        val: String(metrics.value.totalLeads),
        sub: `${metrics.value.uncontacted} Uncontacted (${metrics.value.uncontactedPct}%)`,
        accent: '#6366F1',
        valColor: '#312E81',
      },
      {
        title: 'OUTREACH COVERAGE',
        val: `${metrics.value.coveragePct}%`,
        sub: `${metrics.value.contacted} / ${metrics.value.totalLeads} Leads Sent`,
        accent: '#0EA5E9',
        valColor: '#0C4A6E',
      },
      {
        title: 'TRUE REPLY RATE',
        val: `${metrics.value.replyRatePct}%`,
        sub: `${metrics.value.replied} Replied • ${metrics.value.interestedOrWarm} Warm`,
        accent: '#14B8A6',
        valColor: '#134E4A',
      },
      {
        title: 'PAID & ATTRIBUTED MRR',
        val: `${metrics.value.paidRatePct}%`,
        sub: `${metrics.value.paidCount} Paid • Rp ${metrics.value.attributedMrr.toLocaleString('id-ID')}`,
        accent: '#10B981',
        valColor: '#065F46',
      },
    ]

    const kpiGap = 28
    const kpiW = (CW - kpiGap * 3) / 4
    kpiCards.forEach((k, i) => {
      const kx = M + i * (kpiW + kpiGap)
      const ky = 322
      const kh = 220
      drawRoundRect(ctx, kx, ky, kpiW, kh, 18, '#FFFFFF', '#E2E8F0', 2)
      ctx.fillStyle = k.accent
      ctx.fillRect(kx, ky, kpiW, 10)

      ctx.textAlign = 'left'
      ctx.font = `700 20px ${fontStack}`
      ctx.fillStyle = '#64748B'
      ctx.fillText(k.title, kx + 28, ky + 52)

      ctx.font = `800 54px ${fontStack}`
      ctx.fillStyle = k.valColor
      ctx.fillText(k.val, kx + 28, ky + 126)

      ctx.font = `600 21px ${fontStack}`
      ctx.fillStyle = '#334155'
      ctx.fillText(fitText(ctx, k.sub, kpiW - 44), kx + 28, ky + 178)
    })

    // ROW 2: 2-COLUMN ANALYTICAL CHARTS (y = 574, h = 545)
    const colGap = 28
    const colW = (CW - colGap) / 2
    const row2Y = 574
    const row2H = 545

    // Left Card: Channel Volume vs Reply Rate
    drawRoundRect(ctx, M, row2Y, colW, row2H, 18, '#FFFFFF', '#E2E8F0', 2)
    ctx.textAlign = 'left'
    ctx.font = `800 24px ${fontStack}`
    ctx.fillStyle = '#0F172A'
    ctx.fillText('CHANNEL VOLUME VS. REPLY RATE', M + 34, row2Y + 50)

    ctx.font = `500 20px ${fontStack}`
    ctx.fillStyle = '#64748B'
    ctx.fillText('Blue: Outreach Share (%)  •  Emerald: Reply Conversion (%)', M + 34, row2Y + 84)

    const topChannels = channelRows.value.slice(0, 4)
    topChannels.forEach((ch, idx) => {
      const ry = row2Y + 132 + idx * 96
      ctx.textAlign = 'left'
      ctx.font = `700 21px ${fontStack}`
      ctx.fillStyle = '#0F172A'
      ctx.fillText(fitText(ctx, `${ch.channel} (n=${ch.contacted})`, colW - 220), M + 34, ry)

      ctx.textAlign = 'right'
      ctx.font = `700 18px ${fontStack}`
      ctx.fillStyle = '#6366F1'
      ctx.fillText(ch.platformLabel, M + colW - 34, ry)

      const barX = M + 135
      const barMaxW = colW - 285
      ctx.textAlign = 'left'
      ctx.font = `600 18px ${fontStack}`
      ctx.fillStyle = '#475569'
      ctx.fillText('Volume', M + 34, ry + 32)
      ctx.fillStyle = '#EFF6FF'
      ctx.fillRect(barX, ry + 16, barMaxW, 18)
      ctx.fillStyle = '#3B82F6'
      ctx.fillRect(barX, ry + 16, Math.max(6, (Number(ch.volumeSharePct) / 100) * barMaxW), 18)
      ctx.textAlign = 'right'
      ctx.font = `700 19px ${fontStack}`
      ctx.fillStyle = '#1D4ED8'
      ctx.fillText(`${ch.volumeSharePct}%`, M + colW - 34, ry + 32)

      ctx.textAlign = 'left'
      ctx.font = `700 18px ${fontStack}`
      ctx.fillStyle = '#065F46'
      ctx.fillText('Reply', M + 34, ry + 62)
      ctx.fillStyle = '#ECFDF5'
      ctx.fillRect(barX, ry + 46, barMaxW, 18)
      const repScale = Math.min(1, Number(ch.replyRatePct) / 15)
      ctx.fillStyle = Number(ch.replyRatePct) > 0 ? '#10B981' : '#CBD5E1'
      ctx.fillRect(barX, ry + 46, Number(ch.replyRatePct) > 0 ? Math.max(14, repScale * barMaxW) : 6, 18)
      ctx.textAlign = 'right'
      ctx.font = `800 19px ${fontStack}`
      ctx.fillStyle = '#047857'
      ctx.fillText(`${ch.replyRatePct}%`, M + colW - 34, ry + 62)
    })

    // Right Card: Pipeline Conversion Funnel
    const rx = M + colW + colGap
    drawRoundRect(ctx, rx, row2Y, colW, row2H, 18, '#FFFFFF', '#E2E8F0', 2)
    ctx.textAlign = 'left'
    ctx.font = `800 24px ${fontStack}`
    ctx.fillStyle = '#0F172A'
    ctx.fillText('PIPELINE CONVERSION FUNNEL', rx + 34, row2Y + 50)

    ctx.font = `500 20px ${fontStack}`
    ctx.fillStyle = '#64748B'
    ctx.fillText(`Lead progression from capture to paid (N = ${metrics.value.totalLeads})`, rx + 34, row2Y + 84)

    const tot = metrics.value.totalLeads
    funnelStages.value.forEach((st, idx) => {
      const fy = row2Y + 132 + idx * 78
      ctx.textAlign = 'left'
      ctx.font = `700 20px ${fontStack}`
      ctx.fillStyle = '#0F172A'
      ctx.fillText(st.fullLabel, rx + 34, fy)

      ctx.textAlign = 'right'
      ctx.font = `800 20px ${fontStack}`
      ctx.fillStyle = st.color
      ctx.fillText(`${st.count} (${st.pct}%)`, rx + colW - 34, fy)

      const trackW = colW - 68
      const rawW = tot > 0 ? (st.count / tot) * trackW : 0
      const barW = idx === 0 ? (tot > 0 ? trackW : 0) : (st.count > 0 ? Math.max(24, rawW) : 0)
      ctx.fillStyle = '#F1F5F9'
      ctx.fillRect(rx + 34, fy + 14, trackW, 28)
      ctx.fillStyle = st.color
      ctx.fillRect(rx + 34, fy + 14, barW, 28)
    })

    // ROW 3: PRODUCT & PLAN ATTRIBUTION TABLE (y = 1150, h = 445)
    const row3Y = 1150
    const row3H = 445
    drawRoundRect(ctx, M, row3Y, CW, row3H, 18, '#FFFFFF', '#E2E8F0', 2)

    ctx.textAlign = 'left'
    ctx.font = `800 24px ${fontStack}`
    ctx.fillStyle = '#0F172A'
    ctx.fillText('PRODUCT & PLAN ATTRIBUTION MATRIX', M + 34, row3Y + 50)

    ctx.textAlign = 'right'
    ctx.font = `800 22px ${fontStack}`
    ctx.fillStyle = '#059669'
    ctx.fillText(`Attributed MRR: Rp ${metrics.value.attributedMrr.toLocaleString('id-ID')}`, M + CW - 34, row3Y + 50)

    ctx.fillStyle = '#F1F5F9'
    ctx.fillRect(M + 24, row3Y + 74, CW - 48, 48)

    const pCols = [M + 42, M + 560, M + 1020, M + 1260, M + 1580, M + CW - 42]
    const pHeaders = ['Product / Plan Tier', 'Stage', 'Leads', 'Share', 'Unit Price', 'Attributed MRR']
    const pAligns: CanvasTextAlign[] = ['left', 'left', 'right', 'right', 'right', 'right']

    pHeaders.forEach((h, i) => {
      ctx.textAlign = pAligns[i]
      ctx.font = `700 19px ${fontStack}`
      ctx.fillStyle = '#475569'
      ctx.fillText(h, pCols[i], row3Y + 105)
    })

    const displayProds = productRows.value.slice(0, 4)
    displayProds.forEach((pr, idx) => {
      const py = row3Y + 162 + idx * 54
      ctx.strokeStyle = '#F1F5F9'
      ctx.lineWidth = 1.5
      ctx.beginPath()
      ctx.moveTo(M + 24, py + 18)
      ctx.lineTo(M + CW - 24, py + 18)
      ctx.stroke()

      ctx.fillStyle = pr.color
      ctx.beginPath()
      ctx.arc(pCols[0] + 8, py - 7, 7, 0, Math.PI * 2)
      ctx.fill()

      const vals = [
        pr.label,
        pr.stage,
        String(pr.leadsCount),
        `${pr.sharePct}%`,
        pr.unitPrice > 0 ? `Rp ${pr.unitPrice.toLocaleString('id-ID')}` : 'Rp 0',
        `Rp ${pr.totalMrr.toLocaleString('id-ID')}`,
      ]
      vals.forEach((v, ci) => {
        ctx.textAlign = pAligns[ci]
        ctx.font = ci === 0 || ci === 5 ? `800 20px ${fontStack}` : `500 20px ${fontStack}`
        ctx.fillStyle = ci === 5 ? '#059669' : ci === 0 ? '#0F172A' : '#475569'
        ctx.fillText(v, ci === 0 ? pCols[ci] + 24 : pCols[ci], py)
      })
    })

    const pTotY = row3Y + 398
    ctx.strokeStyle = '#CBD5E1'
    ctx.lineWidth = 2.5
    ctx.beginPath()
    ctx.moveTo(M + 24, pTotY - 28)
    ctx.lineTo(M + CW - 24, pTotY - 28)
    ctx.stroke()

    const pTotVals = [
      'TOTAL REGISTERED & PAID',
      'All Tiers',
      String(metrics.value.registeredTotal),
      '100.0%',
      '-',
      `Rp ${metrics.value.attributedMrr.toLocaleString('id-ID')}`,
    ]
    pTotVals.forEach((v, ci) => {
      ctx.textAlign = pAligns[ci]
      ctx.font = `800 20px ${fontStack}`
      ctx.fillStyle = ci === 5 ? '#059669' : '#0F172A'
      ctx.fillText(v, pCols[ci], pTotY)
    })

    // ROW 4: CHANNEL ATTRIBUTION & YIELD MATRIX (y = 1626, h = 510)
    const row4Y = 1626
    const row4H = 510
    drawRoundRect(ctx, M, row4Y, CW, row4H, 18, '#FFFFFF', '#E2E8F0', 2)

    ctx.textAlign = 'left'
    ctx.font = `800 24px ${fontStack}`
    ctx.fillStyle = '#0F172A'
    ctx.fillText('CHANNEL ATTRIBUTION & CONVERSION EFFICIENCY MATRIX', M + 34, row4Y + 50)

    ctx.fillStyle = '#F1F5F9'
    ctx.fillRect(M + 24, row4Y + 74, CW - 48, 48)

    const cCols = [M + 42, M + 520, M + 790, M + 990, M + 1190, M + 1410, M + 1620, M + CW - 42]
    const cHeaders = ['Channel / Segment', 'Platform', 'Sent', 'Share', 'Replies', 'Reply %', 'Paid', 'Yield']
    const cAligns: CanvasTextAlign[] = ['left', 'left', 'right', 'right', 'right', 'right', 'right', 'right']

    cHeaders.forEach((h, i) => {
      ctx.textAlign = cAligns[i]
      ctx.font = `700 19px ${fontStack}`
      ctx.fillStyle = '#475569'
      ctx.fillText(h, cCols[i], row4Y + 105)
    })

    const displayChRows = channelRows.value.slice(0, 5)
    displayChRows.forEach((cr, idx) => {
      const cy = row4Y + 162 + idx * 54
      ctx.strokeStyle = '#F1F5F9'
      ctx.lineWidth = 1.5
      ctx.beginPath()
      ctx.moveTo(M + 24, cy + 18)
      ctx.lineTo(M + CW - 24, cy + 18)
      ctx.stroke()

      const vals = [
        fitText(ctx, cr.channel, 440),
        cr.platformLabel,
        String(cr.contacted),
        `${cr.volumeSharePct}%`,
        String(cr.replied),
        `${cr.replyRatePct}%`,
        String(cr.paid),
        cr.yieldLabel,
      ]
      vals.forEach((v, ci) => {
        ctx.textAlign = cAligns[ci]
        ctx.font = [0, 5, 6, 7].includes(ci) ? `800 20px ${fontStack}` : `500 20px ${fontStack}`
        ctx.fillStyle = ci === 5 ? '#0284C7' : ci === 6 || ci === 7 ? '#059669' : ci === 0 ? '#0F172A' : '#475569'
        ctx.fillText(v, cCols[ci], cy)
      })
    })

    const cTotY = row4Y + 462
    ctx.strokeStyle = '#CBD5E1'
    ctx.lineWidth = 2.5
    ctx.beginPath()
    ctx.moveTo(M + 24, cTotY - 28)
    ctx.lineTo(M + CW - 24, cTotY - 28)
    ctx.stroke()

    const cTotVals = [
      'TOTAL / BLENDED',
      'All',
      String(metrics.value.contacted),
      '100.0%',
      String(metrics.value.replied),
      `${metrics.value.replyRatePct}%`,
      String(metrics.value.paidCount),
      `${metrics.value.paidRatePct}% Conv`,
    ]
    cTotVals.forEach((v, ci) => {
      ctx.textAlign = cAligns[ci]
      ctx.font = `800 20px ${fontStack}`
      ctx.fillStyle = ci === 5 ? '#0284C7' : ci === 6 || ci === 7 ? '#059669' : '#0F172A'
      ctx.fillText(v, cCols[ci], cTotY)
    })

    // ROW 5: FOLLOW-UP CADENCE AUDIT (y = 2168, h = 365)
    const row5Y = 2168
    const row5H = 365
    drawRoundRect(ctx, M, row5Y, CW, row5H, 18, '#FFFFFF', '#E2E8F0', 2)

    ctx.textAlign = 'left'
    ctx.font = `800 24px ${fontStack}`
    ctx.fillStyle = '#0F172A'
    ctx.fillText(`FOLLOW-UP CADENCE AUDIT (n = ${cadence.value.n} CONTACTED LEADS)`, M + 34, row5Y + 52)

    ctx.font = `600 21px ${fontStack}`
    ctx.fillStyle = '#E11D48'
    ctx.fillText(
      `Pipeline bottleneck: ${cadence.value.stalledPct}% (${cadence.value.stalledCount} leads) contacted once with zero follow-up scheduled`,
      M + 34,
      row5Y + 88
    )

    const barX = M + 34
    const barY = row5Y + 120
    const barW = CW - 68
    const barH = 74

    ctx.fillStyle = '#F1F5F9'
    ctx.fillRect(barX, barY, barW, barH)

    const segs = [
      { count: cadence.value.stalledCount, pct: Number(cadence.value.stalledPct), col: '#F43F5E', label: `${cadence.value.stalledPct}% (${cadence.value.stalledCount} leads) — Single-Touch, Zero Follow-Up` },
      { count: cadence.value.scheduledOrMultiCount, pct: Number(cadence.value.scheduledOrMultiPct), col: '#F59E0B', label: '' },
      { count: cadence.value.repliedCount, pct: Number(cadence.value.repliedPct), col: '#10B981', label: '' },
      { count: cadence.value.closedCount, pct: Number(cadence.value.closedPct), col: '#94A3B8', label: '' },
    ]

    let curX = barX
    for (const s of segs) {
      if (s.count <= 0) continue
      const sw = (s.pct / 100) * barW
      ctx.fillStyle = s.col
      ctx.fillRect(curX, barY, sw, barH)
      if (s.label && sw > 520) {
        ctx.textAlign = 'center'
        ctx.font = `800 22px ${fontStack}`
        ctx.fillStyle = '#FFFFFF'
        ctx.fillText(s.label, curX + sw / 2, barY + 45)
      }
      curX += sw
    }

    const legendItems = [
      { col: '#F43F5E', txt: `${cadence.value.stalledCount} Single-Touch Stalled (${cadence.value.stalledPct}%)` },
      { col: '#F59E0B', txt: `${cadence.value.scheduledOrMultiCount} Multi-Touch / Scheduled FU (${cadence.value.scheduledOrMultiPct}%)` },
      { col: '#10B981', txt: `${cadence.value.repliedCount} Replied / Active (${cadence.value.repliedPct}%)` },
      { col: '#94A3B8', txt: `${cadence.value.closedCount} Closed / No Response (${cadence.value.closedPct}%)` },
    ]

    legendItems.forEach((leg, idx) => {
      const colIdx = idx % 2
      const rowIdx = Math.floor(idx / 2)
      const lx = M + 34 + colIdx * 930
      const ly = row5Y + 242 + rowIdx * 48

      ctx.fillStyle = leg.col
      ctx.beginPath()
      ctx.arc(lx + 11, ly - 7, 11, 0, Math.PI * 2)
      ctx.fill()

      ctx.textAlign = 'left'
      ctx.font = `700 21px ${fontStack}`
      ctx.fillStyle = '#1E293B'
      ctx.fillText(leg.txt, lx + 34, ly)
    })

    // FOOTER
    ctx.textAlign = 'left'
    ctx.font = `600 20px ${fontStack}`
    ctx.fillStyle = '#64748B'
    ctx.fillText(`Source: Ixiera CRM & Product Billing Dataset (N = ${metrics.value.totalLeads} Leads)`, M, 2605)

    ctx.textAlign = 'right'
    ctx.fillText(`Generated ${todayFormatted.value}  •  ixiera.online`, M + CW, 2605)

    const blob: Blob | null = await new Promise(resolve => canvas.toBlob(resolve, 'image/jpeg', 0.96))
    if (!blob) throw new Error('Gagal merender canvas')

    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    const stamp = new Date().toISOString().slice(0, 10)
    a.href = url
    a.download = `ixiera-bi-report-${periodFilter.value}-${stamp}.jpg`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)

    showToast('BI Report HD (2160×2700) berhasil diunduh!', 'success')
  } catch (err: any) {
    showToast('Gagal export BI Report: ' + err.message, 'error')
  } finally {
    exporting.value = false
  }
}

onMounted(fetchAnalytics)
</script>
