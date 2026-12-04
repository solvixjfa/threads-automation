<template>
  <div class="space-y-5">
    <!-- TOP ACTION HEADER -->
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-xl md:text-2xl font-bold tracking-tight">Sales &amp; Product BI</h1>
          <span class="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded border theme-border theme-bg-sec theme-text-muted">
            Live Sync
          </span>
        </div>
        <p class="text-xs theme-text-muted mt-0.5">
          Atribusi CRM Leads, Riwayat Interaksi &amp; Billing User Ixiera • Semua grafik Chart.js ikut ter-export HD.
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
          <Filter class="w-3.5 h-3.5 theme-text-muted" />
          <span>Filter Cohort &amp; Laporan Harian</span>
        </div>
        <button
          v-if="hasActiveFilter"
          type="button"
          @click="resetFilters"
          class="text-[11px] font-bold underline theme-text-muted hover:opacity-80"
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
      <div class="card p-3.5 border-l-4 border-l-white flex flex-wrap items-center justify-between gap-2">
        <div>
          <div class="text-[10px] font-bold uppercase tracking-widest theme-text-muted">
            {{ periodLabel }} &bull; {{ platformLabel }}
          </div>
          <div class="text-sm font-bold mt-0.5">
            Cohort: {{ metrics.totalLeads }} Leads &bull; {{ metrics.contacted }} Contacted &bull; {{ metrics.registeredTotal }} Registered ({{ metrics.paidCount }} Paid)
            <span v-if="inboundEmailCount > 0" class="text-xs font-normal theme-text-muted">
              &bull; Web Inbound: {{ inboundEmailCount }} Email Leads
            </span>
          </div>
        </div>
        <div class="text-xs font-bold px-2.5 py-1 rounded border theme-border theme-bg-sec">
          Attributed MRR: Rp {{ metrics.attributedMrr.toLocaleString('id-ID') }}
        </div>
      </div>

      <!-- AUTO-CAPTION & COPYWRITING GENERATOR (0 TOKEN / RULE-BASED) -->
      <div class="card p-4 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <div class="flex items-center gap-2">
              <FileText class="w-4 h-4 theme-text-muted" />
              <h2 class="text-sm font-bold">Auto-Caption &amp; Copywriting Laporan</h2>
              <span class="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded border theme-border theme-bg-sec theme-text-muted">
                0 Token • Auto Data
              </span>
            </div>
            <p class="text-[11px] theme-text-muted mt-0.5">
              Caption otomatis mengikuti filter &amp; angka BI aktif. Siap tempel bareng gambar HD atau lempar ke Gemini/GPT.
            </p>
          </div>

          <div class="flex items-center gap-2">
            <button
              v-if="isCaptionEdited"
              type="button"
              @click="resetCaptionEdit"
              class="btn btn-secondary btn-sm text-xs"
            >
              Reset Teks
            </button>
            <button
              type="button"
              @click="copyCaption"
              class="btn btn-primary btn-sm flex items-center gap-1.5 font-bold"
            >
              <Check v-if="copiedCaption" class="w-3.5 h-3.5" />
              <Copy v-else class="w-3.5 h-3.5" />
              <span>{{ copiedCaption ? 'Tersalin' : 'Copy Teks' }}</span>
            </button>
          </div>
        </div>

        <!-- ANGLE TABS -->
        <div class="flex flex-wrap gap-1.5">
          <button
            v-for="tab in CAPTION_TABS"
            :key="tab.key"
            type="button"
            @click="selectCaptionAngle(tab.key)"
            class="px-2.5 py-1.5 rounded-lg text-xs font-bold border transition"
            :class="captionAngle === tab.key
              ? 'bg-white text-black border-white'
              : 'theme-bg-sec theme-border theme-text-muted hover:opacity-90'"
          >
            {{ tab.label }}
          </button>
        </div>

        <!-- EDITABLE OUTPUT BOX -->
        <div>
          <textarea
            v-model="displayedCaption"
            rows="7"
            class="input w-full text-xs leading-relaxed font-mono resize-y"
          ></textarea>
          <div class="flex items-center justify-between mt-1.5 text-[11px] theme-text-muted">
            <span>{{ captionHint }}</span>
            <span
              v-if="captionAngle !== 'ai_prompt'"
              class="font-bold"
              :class="displayedCaption.length > 500 ? 'text-white underline' : ''"
            >
              {{ displayedCaption.length }} / 500 karakter
            </span>
            <span v-else class="font-bold">
              {{ displayedCaption.length }} karakter
            </span>
          </div>
        </div>
      </div>

      <!-- ROW 1: 4 MONOCHROME KPI SCORECARDS -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <div class="card p-3.5 border-t-2 border-t-neutral-500">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted">Total Pipeline</span>
            <span class="w-2 h-2 rounded-full bg-neutral-500"></span>
          </div>
          <div class="text-2xl font-black mt-1">{{ metrics.totalLeads }}</div>
          <div class="text-[11px] theme-text-muted mt-0.5">
            {{ metrics.uncontacted }} Uncontacted ({{ metrics.uncontactedPct }}%)
          </div>
        </div>

        <div class="card p-3.5 border-t-2 border-t-white">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted">Outreach Coverage</span>
            <span class="w-2 h-2 rounded-full bg-white"></span>
          </div>
          <div class="text-2xl font-black mt-1">{{ metrics.coveragePct }}%</div>
          <div class="text-[11px] theme-text-muted mt-0.5">
            {{ metrics.contacted }} / {{ metrics.totalLeads }} Leads Contacted
          </div>
        </div>

        <div class="card p-3.5 border-t-2 border-t-neutral-400">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted">True Reply Rate</span>
            <span class="w-2 h-2 rounded-full bg-neutral-400"></span>
          </div>
          <div class="text-2xl font-black mt-1">{{ metrics.replyRatePct }}%</div>
          <div class="text-[11px] theme-text-muted mt-0.5">
            {{ metrics.replied }} Replied &bull; {{ metrics.interestedOrWarm }} Warm
          </div>
        </div>

        <div class="card p-3.5 border-t-2 border-t-white">
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-bold uppercase tracking-wider theme-text-muted">Paid Conversion</span>
            <span class="w-2 h-2 rounded-full bg-white"></span>
          </div>
          <div class="text-2xl font-black mt-1">{{ metrics.paidRatePct }}%</div>
          <div class="text-[11px] font-semibold mt-0.5">
            {{ metrics.paidCount }} Paid &bull; Rp {{ metrics.attributedMrr.toLocaleString('id-ID') }}
          </div>
        </div>
      </div>

      <!-- ROW 2: DAILY OUTREACH & REPLY TREND (CHART.JS LINE) -->
      <div class="card p-4">
        <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
          <div>
            <h2 class="text-sm font-bold flex items-center gap-1.5">
              <TrendingUp class="w-4 h-4 theme-text-muted" />
              <span>Daily Outreach &amp; Reply Momentum (14 Hari Terakhir)</span>
            </h2>
            <p class="text-[11px] theme-text-muted">
              Garis putih: Outreach Sent &bull; Garis abu-abu putus: Replies &amp; Conversions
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
              <BarChart3 class="w-4 h-4 theme-text-muted" />
              <span>Channel Volume vs. Reply Rate (%)</span>
            </h2>
            <p class="text-[11px] theme-text-muted">
              Abu-abu: Outreach Sent &bull; Putih: Reply Rate (%)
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
              <BarChart3 class="w-4 h-4 theme-text-muted" />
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
              <PieChart class="w-4 h-4 theme-text-muted" />
              <span>Follow-Up Cadence Audit (n = {{ cadence.n }})</span>
            </h2>
            <p class="text-[11px] theme-text-muted">
              Bottleneck: <span class="font-bold text-white">{{ cadence.stalledPct }}% ({{ cadence.stalledCount }} leads)</span> baru 1x kontak tanpa jadwal FU
            </p>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 items-center gap-3">
            <div class="h-52 w-full">
              <Doughnut :data="cadenceChartData" :options="doughnutOptions" />
            </div>
            <div class="space-y-2 text-xs">
              <div class="flex items-center justify-between p-2 rounded-lg theme-bg-sec border border-white/40">
                <span class="flex items-center gap-2 font-bold">
                  <span class="w-2.5 h-2.5 rounded-full bg-white"></span>
                  Single-Touch Stalled
                </span>
                <span class="font-black">{{ cadence.stalledCount }} ({{ cadence.stalledPct }}%)</span>
              </div>
              <div class="flex items-center justify-between p-2 rounded-lg theme-bg-sec border theme-border">
                <span class="flex items-center gap-2 font-semibold">
                  <span class="w-2.5 h-2.5 rounded-full bg-neutral-400"></span>
                  Scheduled / Multi-FU
                </span>
                <span class="font-bold">{{ cadence.scheduledOrMultiCount }} ({{ cadence.scheduledOrMultiPct }}%)</span>
              </div>
              <div class="flex items-center justify-between p-2 rounded-lg theme-bg-sec border theme-border">
                <span class="flex items-center gap-2 font-semibold">
                  <span class="w-2.5 h-2.5 rounded-full bg-neutral-600"></span>
                  Replied / Active
                </span>
                <span class="font-bold">{{ cadence.repliedCount }} ({{ cadence.repliedPct }}%)</span>
              </div>
              <div class="flex items-center justify-between p-2 rounded-lg theme-bg-sec border theme-border">
                <span class="flex items-center gap-2 font-semibold theme-text-muted">
                  <span class="w-2.5 h-2.5 rounded-full bg-neutral-800 border border-neutral-500"></span>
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
              <PieChart class="w-4 h-4 theme-text-muted" />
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
                  <span
                    class="w-2.5 h-2.5 rounded-full shrink-0 border border-neutral-500"
                    :style="{ backgroundColor: prod.monoColor }"
                  ></span>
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
          <span class="text-xs font-bold px-2.5 py-1 rounded theme-bg-sec border theme-border">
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
                  <span
                    class="w-2 h-2 rounded-full border border-neutral-500"
                    :style="{ backgroundColor: prod.monoColor }"
                  ></span>
                  <span>{{ prod.label }}</span>
                </td>
                <td class="py-2 px-2.5 theme-text-muted">{{ prod.stage }}</td>
                <td class="py-2 px-2.5 text-right font-bold">{{ prod.leadsCount }}</td>
                <td class="py-2 px-2.5 text-right theme-text-muted">{{ prod.sharePct }}%</td>
                <td class="py-2 px-2.5 text-right theme-text-muted">
                  {{ prod.unitPrice > 0 ? 'Rp ' + prod.unitPrice.toLocaleString('id-ID') : 'Rp 0' }}
                </td>
                <td class="py-2 px-2.5 text-right font-black">
                  Rp {{ prod.totalMrr.toLocaleString('id-ID') }}
                </td>
              </tr>
              <tr class="theme-bg-sec border-t-2 theme-border font-black">
                <td class="py-2 px-2.5">TOTAL REGISTERED &amp; PAID</td>
                <td class="py-2 px-2.5">All Tiers</td>
                <td class="py-2 px-2.5 text-right">{{ metrics.registeredTotal }}</td>
                <td class="py-2 px-2.5 text-right">100.0%</td>
                <td class="py-2 px-2.5 text-right">-</td>
                <td class="py-2 px-2.5 text-right">Rp {{ metrics.attributedMrr.toLocaleString('id-ID') }}</td>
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
                  <span class="text-[10px] font-bold px-2 py-0.5 rounded border theme-border theme-bg-sec theme-text-muted">
                    {{ row.platformLabel }}
                  </span>
                </td>
                <td class="py-2 px-2.5 text-right">{{ row.contacted }}</td>
                <td class="py-2 px-2.5 text-right theme-text-muted">{{ row.volumeSharePct }}%</td>
                <td class="py-2 px-2.5 text-right">{{ row.replied }}</td>
                <td class="py-2 px-2.5 text-right font-bold">{{ row.replyRatePct }}%</td>
                <td class="py-2 px-2.5 text-right">{{ row.registered }}</td>
                <td class="py-2 px-2.5 text-right font-bold">{{ row.paid }}</td>
                <td class="py-2 px-2.5 text-right">
                  <span
                    class="text-[10px] font-bold px-2 py-0.5 rounded border"
                    :class="row.yieldLabel.includes('Paid')
                      ? 'bg-white text-black border-white'
                      : row.yieldLabel.includes('Yield') && !row.yieldLabel.startsWith('0%')
                        ? 'theme-bg-sec border-neutral-400 font-extrabold'
                        : 'theme-bg-sec theme-border theme-text-muted'"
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
                <td class="py-2 px-2.5 text-right">{{ metrics.replyRatePct }}%</td>
                <td class="py-2 px-2.5 text-right">{{ metrics.registeredTotal }}</td>
                <td class="py-2 px-2.5 text-right">{{ metrics.paidCount }}</td>
                <td class="py-2 px-2.5 text-right">{{ metrics.paidRatePct }}% Conv</td>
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
                  {{ seg.total }} leads &bull; <span class="font-bold text-white">{{ seg.replied }} reply ({{ seg.replyRatePct }}%)</span>
                </span>
              </div>
              <div class="h-2 theme-bg-sec rounded-full overflow-hidden">
                <div class="h-full bg-white rounded-full" :style="{ width: seg.sharePct + '%' }"></div>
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
                  <td class="py-1.5 px-2.5 text-right font-bold">{{ tpl.replyRatePct }}%</td>
                  <td class="py-1.5 px-2.5 text-right font-bold">{{ tpl.registered }} ({{ tpl.paid }} paid)</td>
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
  type ChartConfiguration,
  type ChartData,
  type ChartOptions,
} from 'chart.js'
import { Bar, Doughnut, Line } from 'vue-chartjs'
import { supabase } from '../../lib/supabase'
import { useNotify } from '../../composables/useNotify'
import { RefreshCw, Download, Filter, TrendingUp, BarChart3, PieChart, Copy, Check, FileText } from 'lucide-vue-next'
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

const PRODUCT_CATALOG: Record<string, { label: string; price: number; stage: string; rank: number; monoColor: string; printColor: string }> = {
  agency:      { label: 'Agency BYOK',     price: 249000, stage: 'Paid Subscription', rank: 1, monoColor: '#FFFFFF', printColor: '#0A0A0A' },
  business:    { label: 'Business Plan',   price: 179000, stage: 'Paid Subscription', rank: 2, monoColor: '#E5E5E5', printColor: '#262626' },
  pro:         { label: 'Pro Plan',        price: 99000,  stage: 'Paid Subscription', rank: 3, monoColor: '#D4D4D4', printColor: '#404040' },
  starter:     { label: 'Starter Plan',    price: 59000,  stage: 'Paid Subscription', rank: 4, monoColor: '#A3A3A3', printColor: '#525252' },
  paid_credit: { label: 'Pro Token (100)', price: 29000,  stage: 'Paid Credit',       rank: 5, monoColor: '#737373', printColor: '#737373' },
  paid_byok:   { label: 'Pro BYOK',        price: 19000,  stage: 'Paid BYOK',         rank: 6, monoColor: '#525252', printColor: '#8A8A8A' },
  trial:       { label: 'Free Trial (7d)', price: 0,      stage: 'Active Trial',      rank: 7, monoColor: '#404040', printColor: '#A3A3A3' },
  none:        { label: 'Registered Free', price: 0,      stage: 'Account Created',   rank: 8, monoColor: '#262626', printColor: '#D4D4D4' },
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
    { label: '1. Captured', fullLabel: '1. Total Leads Captured', count: tot, monoColor: '#FAFAFA', printColor: '#0A0A0A' },
    { label: '2. Contacted', fullLabel: '2. Contacted / Outreach Sent', count: metrics.value.contacted, monoColor: '#D4D4D4', printColor: '#262626' },
    { label: '3. Replied / Warm', fullLabel: '3. Replied / Warm Conversation', count: metrics.value.interestedOrWarm, monoColor: '#A3A3A3', printColor: '#525252' },
    { label: '4. Trial / Reg', fullLabel: '4. Trial / Account Registered', count: metrics.value.registeredTotal, monoColor: '#737373', printColor: '#737373' },
    { label: '5. Paid Customer', fullLabel: '5. Paid Product Customer', count: metrics.value.paidCount, monoColor: '#FFFFFF', printColor: '#171717' },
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
    monoColor: string
    printColor: string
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
      monoColor: '#A3A3A3',
      printColor: '#404040',
    }
    if (!map.has(lead.productKey)) {
      map.set(lead.productKey, {
        key: lead.productKey,
        label: meta.label,
        stage: meta.stage,
        unitPrice: meta.price,
        rank: meta.rank,
        monoColor: meta.monoColor,
        printColor: meta.printColor,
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

      const platCounts: Record<string, { label: string; count: number }> = {}
      for (const g of group) {
        if (!platCounts[g.platform]) {
          platCounts[g.platform] = { label: g.platformLabel, count: 0 }
        }
        platCounts[g.platform].count++
      }
      const topPlat = Object.values(platCounts).sort((a, b) => b.count - a.count)[0] || { label: '-' }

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
// ZERO-TOKEN RULE-BASED CAPTION & COPYWRITING GENERATOR
// =========================================================================
type CaptionAngleKey = 'bip' | 'funnel' | 'short' | 'ai_prompt'

const CAPTION_TABS: { key: CaptionAngleKey; label: string }[] = [
  { key: 'bip', label: 'Build in Public' },
  { key: 'funnel', label: 'Funnel Breakdown' },
  { key: 'short', label: 'Singkat + Gambar' },
  { key: 'ai_prompt', label: 'Prompt Gemini / GPT' },
]

const captionAngle = ref<CaptionAngleKey>('bip')
const customCaption = ref('')
const isCaptionEdited = ref(false)
const copiedCaption = ref(false)

function selectCaptionAngle(key: CaptionAngleKey) {
  captionAngle.value = key
  isCaptionEdited.value = false
}

function resetCaptionEdit() {
  isCaptionEdited.value = false
}

const captionHint = computed(() => {
  if (captionAngle.value === 'ai_prompt') {
    return 'Copy & paste ke Gemini / ChatGPT untuk variasi hook lebih lanjut'
  }
  return 'Bisa langsung diedit di kotak ini sebelum di-copy ke Threads'
})

const autoCaptionText = computed(() => {
  const m = metrics.value
  const c = cadence.value
  const topCh = channelRows.value[0]
  const topChText = topCh ? `${topCh.channel} (${topCh.replyRatePct}% reply)` : 'Cold DM'
  const topProd = productRows.value[0]

  if (captionAngle.value === 'bip') {
    return `Update data outreach Ixiera (${periodLabel.value}):

• Total pipeline: ${m.totalLeads} leads
• Sudah dihubungi: ${m.contacted} (${m.coveragePct}%)
• Dibalas: ${m.replied} (${m.replyRatePct}% reply rate)
• Registrasi / Trial: ${m.registeredTotal} user (${m.paidCount} paid)

Channel paling responsif sejauh ini: ${topChText}.
PR terbesar sekarang: ${c.stalledPct}% (${c.stalledCount} leads) baru 1x kontak dan belum dijadwalkan follow-up.

Pelajarannya simpel: distribusi jauh lebih menentukan daripada nambah fitur terus.`
  }

  if (captionAngle.value === 'funnel') {
    const prodLine = topProd
      ? `Paket paling diminati: ${topProd.label} (${topProd.leadsCount} user).`
      : 'Fokus saat ini mendorong konversi dari trial ke paket berbayar.'
    return `Bedah angka konversi dari ${m.totalLeads} prospek (${platformLabel.value}):

1. Captured: ${m.totalLeads} leads
2. Contacted: ${m.contacted} (${m.coveragePct}%)
3. Warm / Replied: ${m.interestedOrWarm}
4. Daftar / Trial: ${m.registeredTotal}
5. Paid Customer: ${m.paidCount} (${m.paidRatePct}% dari total kontak)

${prodLine}
Detail grafiknya ada di gambar terlampir. Bagian mana yang biasanya paling bocor di funnel kalian?`
  }

  if (captionAngle.value === 'short') {
    return `Snapshot data (${periodLabel.value}):

${m.contacted} outreach terkirim → ${m.replied} balasan (${m.replyRatePct}%) → ${m.registeredTotal} akun terdaftar (${m.paidCount} paid).

Masih ada ${c.stalledCount} leads (${c.stalledPct}%) yang nyangkut di sentuhan pertama tanpa follow-up. Beresin eksekusi dulu sebelum ekspansi channel baru.`
  }

  const chSummary = channelRows.value
    .slice(0, 4)
    .map(ch => `- ${ch.channel} (${ch.platformLabel}): ${ch.contacted} sent, ${ch.replied} reply (${ch.replyRatePct}%), ${ch.paid} paid`)
    .join('\n') || '- Belum ada data channel'

  const prodSummary = productRows.value
    .slice(0, 4)
    .map(p => `- ${p.label}: ${p.leadsCount} user (${p.sharePct}%), MRR Rp ${p.totalMrr.toLocaleString('id-ID')}`)
    .join('\n') || '- Belum ada user terdaftar'

  return `Buatkan 3 opsi caption Threads (maksimal 450 karakter per opsi, gaya bahasa santai, jujur, tidak lebay, tanpa emoji berlebihan) untuk menemani gambar laporan BI berikut:

Periode: ${periodLabel.value} | Platform: ${platformLabel.value}
- Total Pipeline: ${m.totalLeads} leads (${m.uncontacted} belum dikontak)
- Contacted: ${m.contacted} (${m.coveragePct}%)
- Replied: ${m.replied} (${m.replyRatePct}%) | Warm: ${m.interestedOrWarm}
- Registered/Trial: ${m.registeredTotal} | Paid: ${m.paidCount} (${m.paidRatePct}%)
- Attributed MRR: Rp ${m.attributedMrr.toLocaleString('id-ID')}
- Bottleneck Follow-Up: ${c.stalledCount} leads (${c.stalledPct}%) baru 1x kontak tanpa jadwal follow-up

Performa Channel:
${chSummary}

Distribusi Produk:
${prodSummary}`
})

const displayedCaption = computed({
  get: () => (isCaptionEdited.value ? customCaption.value : autoCaptionText.value),
  set: (val: string) => {
    customCaption.value = val
    isCaptionEdited.value = true
  },
})

async function copyCaption() {
  const text = displayedCaption.value
  try {
    await navigator.clipboard.writeText(text)
  } catch {
    const ta = document.createElement('textarea')
    ta.value = text
    ta.style.position = 'fixed'
    ta.style.opacity = '0'
    document.body.appendChild(ta)
    ta.select()
    document.execCommand('copy')
    document.body.removeChild(ta)
  }
  copiedCaption.value = true
  showToast(
    captionAngle.value === 'ai_prompt'
      ? 'Prompt data BI disalin! Siap paste ke Gemini / GPT.'
      : 'Caption disalin! Siap paste ke Threads.',
    'success'
  )
  setTimeout(() => {
    copiedCaption.value = false
  }, 2000)
}

// =========================================================================
// CHART.JS CONFIGURATIONS (STRICT EDITORIAL MONOCHROME)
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
      borderColor: '#FAFAFA',
      backgroundColor: 'rgba(255, 255, 255, 0.12)',
      pointBackgroundColor: '#FAFAFA',
      pointBorderColor: '#0A0A0A',
      pointRadius: 3.5,
      borderWidth: 2,
      tension: 0.3,
      fill: true,
    },
    {
      label: 'Replies & Conversions',
      data: dailyTrendData.value.map(d => d.replies),
      borderColor: '#737373',
      backgroundColor: 'rgba(115, 115, 115, 0.16)',
      pointBackgroundColor: '#A3A3A3',
      pointRadius: 3.5,
      borderWidth: 2,
      borderDash: [5, 4],
      tension: 0.3,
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
      labels: { color: '#A3A3A3', boxWidth: 12, font: { size: 11, weight: 'bold' } },
    },
  },
  scales: {
    x: {
      grid: { color: 'rgba(255, 255, 255, 0.06)' },
      ticks: { color: '#A3A3A3', font: { size: 10 } },
    },
    y: {
      beginAtZero: true,
      grid: { color: 'rgba(255, 255, 255, 0.06)' },
      ticks: { color: '#A3A3A3', font: { size: 10 }, precision: 0 },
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
        backgroundColor: '#525252',
        borderColor: '#737373',
        borderWidth: 1,
        borderRadius: 4,
        yAxisID: 'y',
      },
      {
        label: 'Reply Rate (%)',
        data: top.map(c => Number(c.replyRatePct)),
        backgroundColor: '#FAFAFA',
        borderRadius: 4,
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
      labels: { color: '#A3A3A3', boxWidth: 12, font: { size: 11, weight: 'bold' } },
    },
  },
  scales: {
    x: {
      grid: { display: false },
      ticks: { color: '#A3A3A3', font: { size: 10 } },
    },
    y: {
      type: 'linear',
      position: 'left',
      beginAtZero: true,
      grid: { color: 'rgba(255, 255, 255, 0.06)' },
      ticks: { color: '#A3A3A3', font: { size: 10 }, precision: 0 },
    },
    y1: {
      type: 'linear',
      position: 'right',
      beginAtZero: true,
      grid: { drawOnChartArea: false },
      ticks: { color: '#FAFAFA', font: { size: 10 } },
    },
  },
}

const funnelChartData = computed<ChartData<'bar'>>(() => ({
  labels: funnelStages.value.map(s => `${s.label} (${s.pct}%)`),
  datasets: [
    {
      label: 'Leads',
      data: funnelStages.value.map(s => s.count),
      backgroundColor: funnelStages.value.map(s => s.monoColor),
      borderColor: '#404040',
      borderWidth: 1,
      borderRadius: 4,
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
      grid: { color: 'rgba(255, 255, 255, 0.06)' },
      ticks: { color: '#A3A3A3', font: { size: 10 }, precision: 0 },
    },
    y: {
      grid: { display: false },
      ticks: { color: '#E5E5E5', font: { size: 11, weight: 'bold' } },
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
      backgroundColor: ['#FAFAFA', '#A3A3A3', '#525252', '#262626'],
      borderColor: '#0A0A0A',
      borderWidth: 2,
    },
  ],
}))

const productChartData = computed<ChartData<'doughnut'>>(() => ({
  labels: productRows.value.map(p => p.label),
  datasets: [
    {
      data: productRows.value.map(p => p.leadsCount),
      backgroundColor: productRows.value.map(p => p.monoColor),
      borderColor: '#0A0A0A',
      borderWidth: 2,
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
// OFFSCREEN CHART.JS RENDERER FOR 2K HD EXPORT
// =========================================================================
function renderOffscreenChart(width: number, height: number, config: ChartConfiguration): HTMLCanvasElement {
  const off = document.createElement('canvas')
  off.width = width
  off.height = height
  off.style.width = `${width}px`
  off.style.height = `${height}px`
  const chart = new ChartJS(off, {
    ...config,
    options: {
      ...(config.options || {}),
      responsive: false,
      animation: false,
      devicePixelRatio: 1,
    },
  })
  const snap = document.createElement('canvas')
  snap.width = width
  snap.height = height
  snap.getContext('2d')!.drawImage(off, 0, 0)
  chart.destroy()
  return snap
}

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

    ctx.fillStyle = '#FFFFFF'
    ctx.fillRect(0, 0, W, H)

    const M = 100
    const CW = W - M * 2

    ctx.fillStyle = '#0A0A0A'
    ctx.fillRect(M, 70, CW, 8)

    ctx.font = `700 20px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.textAlign = 'left'
    ctx.fillText(`IXIERA BUSINESS INTELLIGENCE   |   ${periodLabel.value.toUpperCase()} (${platformLabel.value.toUpperCase()})`, M, 116)

    ctx.font = `800 48px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('Outbound Funnel & Product Conversion Audit', M, 176)

    ctx.font = `600 23px ${fontStack}`
    ctx.fillStyle = '#404040'
    ctx.fillText(
      `Cohort: ${metrics.value.totalLeads} Leads  •  Contacted: ${metrics.value.contacted} DMs  •  Registered: ${metrics.value.registeredTotal} (${metrics.value.paidCount} Paid)  •  MRR: Rp ${metrics.value.attributedMrr.toLocaleString('id-ID')}`,
      M,
      218
    )

    // ROW 1: 4 MONOCHROME KPI CARDS
    const kpiCards = [
      {
        title: 'TOTAL PIPELINE',
        val: String(metrics.value.totalLeads),
        sub: `${metrics.value.uncontacted} Uncontacted (${metrics.value.uncontactedPct}%)`,
        accent: '#737373',
      },
      {
        title: 'OUTREACH COVERAGE',
        val: `${metrics.value.coveragePct}%`,
        sub: `${metrics.value.contacted} / ${metrics.value.totalLeads} Leads Sent`,
        accent: '#0A0A0A',
      },
      {
        title: 'TRUE REPLY RATE',
        val: `${metrics.value.replyRatePct}%`,
        sub: `${metrics.value.replied} Replied • ${metrics.value.interestedOrWarm} Warm`,
        accent: '#737373',
      },
      {
        title: 'PAID CONVERSION',
        val: `${metrics.value.paidRatePct}%`,
        sub: `${metrics.value.paidCount} Paid • Rp ${metrics.value.attributedMrr.toLocaleString('id-ID')}`,
        accent: '#0A0A0A',
      },
    ]

    const kpiGap = 24
    const kpiW = (CW - kpiGap * 3) / 4
    kpiCards.forEach((k, i) => {
      const kx = M + i * (kpiW + kpiGap)
      const ky = 248
      const kh = 175
      drawRoundRect(ctx, kx, ky, kpiW, kh, 14, '#FAFAFA', '#D4D4D4', 2)
      ctx.fillStyle = k.accent
      ctx.fillRect(kx, ky + 10, 8, kh - 20)

      ctx.textAlign = 'left'
      ctx.font = `700 18px ${fontStack}`
      ctx.fillStyle = '#525252'
      ctx.fillText(k.title, kx + 26, ky + 42)

      ctx.font = `800 46px ${fontStack}`
      ctx.fillStyle = '#0A0A0A'
      ctx.fillText(k.val, kx + 26, ky + 104)

      ctx.font = `600 19px ${fontStack}`
      ctx.fillStyle = '#404040'
      ctx.fillText(fitText(ctx, k.sub, kpiW - 40), kx + 26, ky + 148)
    })

    // ROW 2: CHART.JS LINE CHART — 14-DAY MOMENTUM
    const row2Y = 445
    const row2H = 410
    drawRoundRect(ctx, M, row2Y, CW, row2H, 16, '#FFFFFF', '#D4D4D4', 2)

    ctx.textAlign = 'left'
    ctx.font = `800 22px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('DAILY OUTREACH & REPLY MOMENTUM (14 HARI TERAKHIR)', M + 30, row2Y + 44)

    ctx.font = `500 18px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.fillText('Garis hitam solid: Outreach Sent  •  Garis abu-abu putus: Replies & Conversions', M + 30, row2Y + 74)

    const lineSnap = renderOffscreenChart(CW - 60, 305, {
      type: 'line',
      data: {
        labels: dailyTrendData.value.map(d => d.label),
        datasets: [
          {
            label: 'Outreach Sent',
            data: dailyTrendData.value.map(d => d.outreach),
            borderColor: '#0A0A0A',
            backgroundColor: 'rgba(10, 10, 10, 0.08)',
            pointBackgroundColor: '#0A0A0A',
            pointRadius: 5,
            borderWidth: 3.5,
            tension: 0.3,
            fill: true,
          },
          {
            label: 'Replies & Conversions',
            data: dailyTrendData.value.map(d => d.replies),
            borderColor: '#737373',
            backgroundColor: 'rgba(115, 115, 115, 0.14)',
            pointBackgroundColor: '#525252',
            pointRadius: 5,
            borderWidth: 3.5,
            borderDash: [8, 6],
            tension: 0.3,
            fill: true,
          },
        ],
      },
      options: {
        plugins: {
          legend: {
            position: 'top',
            align: 'end',
            labels: { color: '#171717', boxWidth: 18, font: { size: 17, weight: 'bold', family: fontStack } },
          },
        },
        scales: {
          x: {
            grid: { color: '#F0F0F0' },
            ticks: { color: '#404040', font: { size: 16, weight: 'bold', family: fontStack } },
          },
          y: {
            beginAtZero: true,
            grid: { color: '#E5E5E5' },
            ticks: { color: '#404040', font: { size: 16, weight: 'bold', family: fontStack }, precision: 0 },
          },
        },
      },
    })
    ctx.drawImage(lineSnap, M + 30, row2Y + 90)

    // ROW 3: 2-COLUMN CHART.JS BAR CHARTS
    const colGap = 24
    const colW = (CW - colGap) / 2
    const row3Y = 877
    const row3H = 470

    drawRoundRect(ctx, M, row3Y, colW, row3H, 16, '#FFFFFF', '#D4D4D4', 2)
    ctx.textAlign = 'left'
    ctx.font = `800 22px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('CHANNEL VOLUME VS. REPLY RATE (%)', M + 28, row3Y + 44)

    ctx.font = `500 18px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.fillText('Abu-abu: Outreach Sent  •  Hitam: Reply Rate (%)', M + 28, row3Y + 74)

    const topCh = channelRows.value.slice(0, 5)
    const chBarSnap = renderOffscreenChart(colW - 56, 360, {
      type: 'bar',
      data: {
        labels: topCh.map(c => c.channel),
        datasets: [
          {
            label: 'Outreach Sent',
            data: topCh.map(c => c.contacted),
            backgroundColor: '#A3A3A3',
            borderColor: '#737373',
            borderWidth: 1.5,
            borderRadius: 6,
            yAxisID: 'y',
          },
          {
            label: 'Reply Rate (%)',
            data: topCh.map(c => Number(c.replyRatePct)),
            backgroundColor: '#0A0A0A',
            borderRadius: 6,
            yAxisID: 'y1',
          },
        ],
      },
      options: {
        plugins: {
          legend: {
            position: 'top',
            labels: { color: '#171717', boxWidth: 16, font: { size: 16, weight: 'bold', family: fontStack } },
          },
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: { color: '#171717', font: { size: 15, weight: 'bold', family: fontStack } },
          },
          y: {
            type: 'linear',
            position: 'left',
            beginAtZero: true,
            grid: { color: '#E5E5E5' },
            ticks: { color: '#525252', font: { size: 15, weight: 'bold', family: fontStack }, precision: 0 },
          },
          y1: {
            type: 'linear',
            position: 'right',
            beginAtZero: true,
            grid: { drawOnChartArea: false },
            ticks: { color: '#0A0A0A', font: { size: 15, weight: 'bold', family: fontStack } },
          },
        },
      },
    })
    ctx.drawImage(chBarSnap, M + 28, row3Y + 92)

    const rx = M + colW + colGap
    drawRoundRect(ctx, rx, row3Y, colW, row3H, 16, '#FFFFFF', '#D4D4D4', 2)
    ctx.textAlign = 'left'
    ctx.font = `800 22px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText(`PIPELINE CONVERSION FUNNEL (N = ${metrics.value.totalLeads})`, rx + 28, row3Y + 44)

    ctx.font = `500 18px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.fillText('Tahapan konversi dari lead masuk hingga pelanggan berbayar', rx + 28, row3Y + 74)

    const funnelSnap = renderOffscreenChart(colW - 56, 360, {
      type: 'bar',
      data: {
        labels: funnelStages.value.map(s => `${s.label} (${s.pct}%)`),
        datasets: [
          {
            label: 'Leads',
            data: funnelStages.value.map(s => s.count),
            backgroundColor: funnelStages.value.map(s => s.printColor),
            borderRadius: 6,
          },
        ],
      },
      options: {
        indexAxis: 'y',
        plugins: {
          legend: { display: false },
        },
        scales: {
          x: {
            beginAtZero: true,
            grid: { color: '#E5E5E5' },
            ticks: { color: '#404040', font: { size: 15, weight: 'bold', family: fontStack }, precision: 0 },
          },
          y: {
            grid: { display: false },
            ticks: { color: '#0A0A0A', font: { size: 16, weight: 'bold', family: fontStack } },
          },
        },
      },
    })
    ctx.drawImage(funnelSnap, rx + 28, row3Y + 92)

    // ROW 4: 2-COLUMN CHART.JS DOUGHNUT CHARTS
    const row4Y = 1369
    const row4H = 420

    drawRoundRect(ctx, M, row4Y, colW, row4H, 16, '#FFFFFF', '#D4D4D4', 2)
    ctx.textAlign = 'left'
    ctx.font = `800 22px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText(`FOLLOW-UP CADENCE AUDIT (n = ${cadence.value.n})`, M + 28, row4Y + 44)

    ctx.font = `600 18px ${fontStack}`
    ctx.fillStyle = '#404040'
    ctx.fillText(
      `Bottleneck: ${cadence.value.stalledPct}% (${cadence.value.stalledCount} leads) single-touch tanpa jadwal FU`,
      M + 28,
      row4Y + 74
    )

    const cadenceDoughnutSnap = renderOffscreenChart(310, 300, {
      type: 'doughnut',
      data: {
        labels: ['Single-Touch Stalled', 'Scheduled / Multi-FU', 'Replied / Active', 'Closed / No Response'],
        datasets: [
          {
            data: [
              cadence.value.stalledCount,
              cadence.value.scheduledOrMultiCount,
              cadence.value.repliedCount,
              cadence.value.closedCount,
            ],
            backgroundColor: ['#0A0A0A', '#737373', '#A3A3A3', '#E5E5E5'],
            borderColor: '#FFFFFF',
            borderWidth: 3,
          },
        ],
      },
      options: {
        cutout: '62%',
        plugins: { legend: { display: false } },
      },
    })
    ctx.drawImage(cadenceDoughnutSnap, M + 24, row4Y + 98)

    const cadLegends = [
      { col: '#0A0A0A', label: 'Single-Touch Stalled', val: `${cadence.value.stalledCount} (${cadence.value.stalledPct}%)` },
      { col: '#737373', label: 'Scheduled / Multi-FU', val: `${cadence.value.scheduledOrMultiCount} (${cadence.value.scheduledOrMultiPct}%)` },
      { col: '#A3A3A3', label: 'Replied / Active', val: `${cadence.value.repliedCount} (${cadence.value.repliedPct}%)` },
      { col: '#E5E5E5', label: 'Closed / No Response', val: `${cadence.value.closedCount} (${cadence.value.closedPct}%)` },
    ]
    cadLegends.forEach((leg, idx) => {
      const ly = row4Y + 124 + idx * 66
      const lx = M + 360
      drawRoundRect(ctx, lx, ly - 24, colW - 388, 52, 10, '#FAFAFA', '#E5E5E5', 1.5)
      ctx.fillStyle = leg.col
      ctx.beginPath()
      ctx.arc(lx + 24, ly + 2, 10, 0, Math.PI * 2)
      ctx.fill()
      ctx.strokeStyle = '#737373'
      ctx.lineWidth = 1
      ctx.stroke()

      ctx.textAlign = 'left'
      ctx.font = `700 18px ${fontStack}`
      ctx.fillStyle = '#171717'
      ctx.fillText(leg.label, lx + 46, ly + 8)

      ctx.textAlign = 'right'
      ctx.font = `800 18px ${fontStack}`
      ctx.fillStyle = '#0A0A0A'
      ctx.fillText(leg.val, lx + colW - 404, ly + 8)
    })

    drawRoundRect(ctx, rx, row4Y, colW, row4H, 16, '#FFFFFF', '#D4D4D4', 2)
    ctx.textAlign = 'left'
    ctx.font = `800 22px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('PRODUCT & PLAN TIER MIX', rx + 28, row4Y + 44)

    ctx.font = `500 18px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.fillText('Distribusi paket Ixiera dari prospek yang terdaftar / upgrade', rx + 28, row4Y + 74)

    if (productRows.value.length > 0) {
      const prodDoughnutSnap = renderOffscreenChart(310, 300, {
        type: 'doughnut',
        data: {
          labels: productRows.value.map(p => p.label),
          datasets: [
            {
              data: productRows.value.map(p => p.leadsCount),
              backgroundColor: productRows.value.map(p => p.printColor),
              borderColor: '#FFFFFF',
              borderWidth: 3,
            },
          ],
        },
        options: {
          cutout: '62%',
          plugins: { legend: { display: false } },
        },
      })
      ctx.drawImage(prodDoughnutSnap, rx + 24, row4Y + 98)

      productRows.value.slice(0, 4).forEach((pr, idx) => {
        const ly = row4Y + 124 + idx * 66
        const lx = rx + 360
        drawRoundRect(ctx, lx, ly - 24, colW - 388, 52, 10, '#FAFAFA', '#E5E5E5', 1.5)
        ctx.fillStyle = pr.printColor
        ctx.beginPath()
        ctx.arc(lx + 24, ly + 2, 10, 0, Math.PI * 2)
        ctx.fill()

        ctx.textAlign = 'left'
        ctx.font = `700 18px ${fontStack}`
        ctx.fillStyle = '#171717'
        ctx.fillText(fitText(ctx, pr.label, 290), lx + 46, ly + 8)

        ctx.textAlign = 'right'
        ctx.font = `800 18px ${fontStack}`
        ctx.fillStyle = '#0A0A0A'
        ctx.fillText(`${pr.leadsCount} (${pr.sharePct}%)`, lx + colW - 404, ly + 8)
      })
    } else {
      ctx.textAlign = 'center'
      ctx.font = `600 20px ${fontStack}`
      ctx.fillStyle = '#737373'
      ctx.fillText('Belum ada prospek yang terdaftar pada filter ini.', rx + colW / 2, row4Y + 240)
    }

    // ROW 5: PRODUCT & PLAN ATTRIBUTION MATRIX
    const row5Y = 1811
    const row5H = 370
    drawRoundRect(ctx, M, row5Y, CW, row5H, 16, '#FFFFFF', '#D4D4D4', 2)

    ctx.textAlign = 'left'
    ctx.font = `800 22px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('PRODUCT & PLAN ATTRIBUTION MATRIX', M + 30, row5Y + 44)

    ctx.textAlign = 'right'
    ctx.font = `800 20px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText(`Attributed MRR: Rp ${metrics.value.attributedMrr.toLocaleString('id-ID')}`, M + CW - 30, row5Y + 44)

    ctx.fillStyle = '#F5F5F5'
    ctx.fillRect(M + 20, row5Y + 64, CW - 40, 42)

    const pCols = [M + 36, M + 560, M + 1040, M + 1280, M + 1600, M + CW - 36]
    const pHeaders = ['Product / Plan Tier', 'Stage', 'Leads', 'Share', 'Unit Price', 'Attributed MRR']
    const pAligns: CanvasTextAlign[] = ['left', 'left', 'right', 'right', 'right', 'right']

    pHeaders.forEach((h, i) => {
      ctx.textAlign = pAligns[i]
      ctx.font = `700 17px ${fontStack}`
      ctx.fillStyle = '#404040'
      ctx.fillText(h, pCols[i], row5Y + 91)
    })

    productRows.value.slice(0, 4).forEach((pr, idx) => {
      const py = row5Y + 138 + idx * 45
      ctx.strokeStyle = '#EFEFEF'
      ctx.lineWidth = 1.5
      ctx.beginPath()
      ctx.moveTo(M + 20, py + 14)
      ctx.lineTo(M + CW - 20, py + 14)
      ctx.stroke()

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
        ctx.font = ci === 0 || ci === 5 ? `800 18px ${fontStack}` : `500 18px ${fontStack}`
        ctx.fillStyle = ci === 0 || ci === 5 ? '#0A0A0A' : '#404040'
        ctx.fillText(v, pCols[ci], py)
      })
    })

    const pTotY = row5Y + 340
    ctx.strokeStyle = '#737373'
    ctx.lineWidth = 2
    ctx.beginPath()
    ctx.moveTo(M + 20, pTotY - 24)
    ctx.lineTo(M + CW - 20, pTotY - 24)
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
      ctx.font = `800 18px ${fontStack}`
      ctx.fillStyle = '#0A0A0A'
      ctx.fillText(v, pCols[ci], pTotY)
    })

    // ROW 6: CHANNEL EFFICIENCY MATRIX
    const row6Y = 2203
    const row6H = 395
    drawRoundRect(ctx, M, row6Y, CW, row6H, 16, '#FFFFFF', '#D4D4D4', 2)

    ctx.textAlign = 'left'
    ctx.font = `800 22px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('CHANNEL ATTRIBUTION & CONVERSION EFFICIENCY MATRIX', M + 30, row6Y + 44)

    ctx.fillStyle = '#F5F5F5'
    ctx.fillRect(M + 20, row6Y + 64, CW - 40, 42)

    const cCols = [M + 36, M + 520, M + 800, M + 1010, M + 1220, M + 1440, M + 1660, M + CW - 36]
    const cHeaders = ['Channel / Segment', 'Platform', 'Sent', 'Share', 'Replies', 'Reply %', 'Paid', 'Yield']
    const cAligns: CanvasTextAlign[] = ['left', 'left', 'right', 'right', 'right', 'right', 'right', 'right']

    cHeaders.forEach((h, i) => {
      ctx.textAlign = cAligns[i]
      ctx.font = `700 17px ${fontStack}`
      ctx.fillStyle = '#404040'
      ctx.fillText(h, cCols[i], row6Y + 91)
    })

    channelRows.value.slice(0, 5).forEach((cr, idx) => {
      const cy = row6Y + 138 + idx * 43
      ctx.strokeStyle = '#EFEFEF'
      ctx.lineWidth = 1.5
      ctx.beginPath()
      ctx.moveTo(M + 20, cy + 14)
      ctx.lineTo(M + CW - 20, cy + 14)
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
        ctx.font = [0, 5, 7].includes(ci) ? `800 18px ${fontStack}` : `500 18px ${fontStack}`
        ctx.fillStyle = [0, 5, 7].includes(ci) ? '#0A0A0A' : '#404040'
        ctx.fillText(v, cCols[ci], cy)
      })
    })

    const cTotY = row6Y + 368
    ctx.strokeStyle = '#737373'
    ctx.lineWidth = 2
    ctx.beginPath()
    ctx.moveTo(M + 20, cTotY - 24)
    ctx.lineTo(M + CW - 20, cTotY - 24)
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
      ctx.font = `800 18px ${fontStack}`
      ctx.fillStyle = '#0A0A0A'
      ctx.fillText(v, cCols[ci], cTotY)
    })

    // FOOTER
    ctx.textAlign = 'left'
    ctx.font = `600 19px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.fillText(`Source: Internal CRM & Product Billing Dataset (N = ${metrics.value.totalLeads} Leads)`, M, 2642)

    ctx.textAlign = 'right'
    ctx.fillText(`Generated ${todayFormatted.value}  •  ixiera.online`, M + CW, 2642)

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

    showToast('BI Report HD (2160×2700) dengan seluruh grafik berhasil diunduh!', 'success')
  } catch (err: any) {
    showToast('Gagal export BI Report: ' + err.message, 'error')
  } finally {
    exporting.value = false
  }
}

onMounted(fetchAnalytics)
</script>
