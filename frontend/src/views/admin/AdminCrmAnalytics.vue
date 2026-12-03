<template>
  <div class="space-y-5">
    <!-- TOP ACTION HEADER -->
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-xl md:text-2xl font-bold tracking-tight">Sales &amp; Product BI</h1>
          <span class="text-[10px] font-bold uppercase px-2 py-0.5 rounded border theme-border theme-bg-sec">
            Live Sync
          </span>
        </div>
        <p class="text-xs theme-text-muted mt-0.5">
          Auto-join CRM Leads, Riwayat Interaksi &amp; Billing User Ixiera • Siap export HD untuk sosmed.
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
    <div class="card p-3 space-y-2.5">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="flex items-center gap-1.5 text-xs font-bold">
          <Filter class="w-3.5 h-3.5 theme-text-muted" />
          <span>Filter Cohort &amp; Laporan Harian</span>
        </div>
        <button
          v-if="hasActiveFilter"
          type="button"
          @click="resetFilters"
          class="text-[11px] font-bold underline theme-text-muted hover:theme-text"
        >
          Reset Filter
        </button>
      </div>

      <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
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
      Menghitung atribusi CRM, interaksi &amp; produk user...
    </div>

    <template v-else>
      <!-- MONOCHROME BI REPORT SURFACE -->
      <div class="bg-white text-neutral-950 border border-neutral-300 rounded-xl p-4 md:p-6 space-y-5 shadow-sm">
        <!-- EDITORIAL TOP HEADER -->
        <div class="border-t-[3px] border-neutral-950 pt-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="text-[10px] font-bold uppercase tracking-widest text-neutral-500">
              BUSINESS INTELLIGENCE REPORT &nbsp;|&nbsp; OUTBOUND &amp; PRODUCT ATTRIBUTION
            </span>
            <span class="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 bg-neutral-100 border border-neutral-300 rounded text-neutral-700">
              {{ periodLabel }} &bull; {{ platformLabel }}
            </span>
          </div>
          <h2 class="text-lg md:text-2xl font-black tracking-tight text-neutral-950 mt-1">
            Outbound Funnel &amp; Product Conversion Audit
          </h2>
          <p class="text-xs text-neutral-600 mt-0.5">
            Cohort: {{ metrics.totalLeads }} Leads &bull; Contacted: {{ metrics.contacted }} DMs &bull; Terdaftar Ixiera: {{ metrics.registeredTotal }} Akun ({{ metrics.paidCount }} Paid)
            <span v-if="inboundEmailCount > 0"> &bull; Web Inbound: {{ inboundEmailCount }} Email Leads</span>
          </p>
        </div>

        <!-- ROW 1: 4 EXECUTIVE KPI SCORECARDS -->
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-2.5">
          <div class="bg-neutral-50 border border-neutral-300 border-l-4 border-l-neutral-500 rounded-lg p-3">
            <div class="text-[10px] font-bold uppercase tracking-wider text-neutral-500">Total Pipeline</div>
            <div class="text-2xl font-black text-neutral-950 mt-1">{{ metrics.totalLeads }}</div>
            <div class="text-[11px] text-neutral-600 mt-0.5">
              {{ metrics.uncontacted }} Uncontacted ({{ metrics.uncontactedPct }}%)
            </div>
          </div>

          <div class="bg-neutral-50 border border-neutral-300 border-l-4 border-l-neutral-950 rounded-lg p-3">
            <div class="text-[10px] font-bold uppercase tracking-wider text-neutral-500">Outreach Coverage</div>
            <div class="text-2xl font-black text-neutral-950 mt-1">{{ metrics.coveragePct }}%</div>
            <div class="text-[11px] text-neutral-600 mt-0.5">
              {{ metrics.contacted }} / {{ metrics.totalLeads }} Leads Contacted
            </div>
          </div>

          <div class="bg-neutral-50 border border-neutral-300 border-l-4 border-l-neutral-500 rounded-lg p-3">
            <div class="text-[10px] font-bold uppercase tracking-wider text-neutral-500">True Reply Rate</div>
            <div class="text-2xl font-black text-neutral-950 mt-1">{{ metrics.replyRatePct }}%</div>
            <div class="text-[11px] text-neutral-600 mt-0.5">
              {{ metrics.replied }} Replied &bull; {{ metrics.interestedOrWarm }} Warm
            </div>
          </div>

          <div class="bg-neutral-50 border border-neutral-300 border-l-4 border-l-neutral-950 rounded-lg p-3">
            <div class="text-[10px] font-bold uppercase tracking-wider text-neutral-500">Paid &amp; Attributed MRR</div>
            <div class="text-2xl font-black text-neutral-950 mt-1">{{ metrics.paidRatePct }}%</div>
            <div class="text-[11px] font-semibold text-neutral-700 mt-0.5">
              {{ metrics.paidCount }} Paid &bull; Rp {{ metrics.attributedMrr.toLocaleString('id-ID') }}
            </div>
          </div>
        </div>

        <!-- ROW 2: 2-COLUMN ANALYTICAL CHARTS -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-3.5">
          <!-- LEFT: CHANNEL VOLUME VS REPLY RATE -->
          <div class="border border-neutral-300 rounded-lg p-3.5 bg-white">
            <div class="text-xs font-black uppercase tracking-wider text-neutral-950">
              Channel Volume vs. Reply Rate
            </div>
            <div class="text-[11px] text-neutral-500 mb-3">
              Share of outreach volume (%) vs. verified reply conversion (%)
            </div>

            <div v-if="channelRows.length === 0" class="py-6 text-center text-xs text-neutral-400">
              Belum ada data channel pada filter ini.
            </div>

            <div v-else class="space-y-3">
              <div v-for="ch in channelRows.slice(0, 5)" :key="ch.channel" class="space-y-1">
                <div class="flex items-center justify-between text-xs">
                  <span class="font-bold text-neutral-900">{{ ch.channel }} (n = {{ ch.contacted }})</span>
                  <span class="text-[11px] text-neutral-500">{{ ch.platformLabel }}</span>
                </div>
                <div class="grid grid-cols-[48px_1fr_54px] items-center gap-2">
                  <span class="text-[10px] font-semibold text-neutral-500">Volume</span>
                  <div class="h-2.5 bg-neutral-100 rounded-sm overflow-hidden">
                    <div class="h-full bg-neutral-400" :style="{ width: ch.volumeSharePct + '%' }"></div>
                  </div>
                  <span class="text-[11px] font-bold text-right text-neutral-700">{{ ch.volumeSharePct }}%</span>
                </div>
                <div class="grid grid-cols-[48px_1fr_54px] items-center gap-2">
                  <span class="text-[10px] font-semibold text-neutral-900">Reply</span>
                  <div class="h-2.5 bg-neutral-100 rounded-sm overflow-hidden">
                    <div
                      class="h-full bg-neutral-950"
                      :style="{ width: Math.min(100, Math.max(Number(ch.replyRatePct) > 0 ? 5 : 0, Number(ch.replyRatePct) * 6)) + '%' }"
                    ></div>
                  </div>
                  <span class="text-[11px] font-black text-right text-neutral-950">{{ ch.replyRatePct }}%</span>
                </div>
              </div>
            </div>
          </div>

          <!-- RIGHT: PIPELINE CONVERSION FUNNEL -->
          <div class="border border-neutral-300 rounded-lg p-3.5 bg-white">
            <div class="text-xs font-black uppercase tracking-wider text-neutral-950">
              Pipeline Conversion Funnel
            </div>
            <div class="text-[11px] text-neutral-500 mb-3">
              End-to-end progression from lead capture to paid product (N = {{ metrics.totalLeads }})
            </div>

            <div class="space-y-2.5">
              <div v-for="st in funnelStages" :key="st.label" class="space-y-1">
                <div class="flex justify-between text-xs font-bold text-neutral-900">
                  <span>{{ st.label }}</span>
                  <span>{{ st.count }} ({{ st.pct }}%)</span>
                </div>
                <div class="h-4 bg-neutral-100 rounded-sm overflow-hidden">
                  <div
                    class="h-full transition-all"
                    :style="{ width: st.barWidth + '%', backgroundColor: st.color }"
                  ></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ROW 3: PRODUCT & PLAN ATTRIBUTION MATRIX -->
        <div class="border border-neutral-300 rounded-lg p-3.5 bg-white">
          <div class="flex flex-wrap items-center justify-between gap-2 mb-2.5">
            <div>
              <div class="text-xs font-black uppercase tracking-wider text-neutral-950">
                Product &amp; Plan Attribution Matrix
              </div>
              <div class="text-[11px] text-neutral-500">
                Labeling produk Ixiera hasil konversi prospek (auto-matched dengan database user)
              </div>
            </div>
            <span class="text-[11px] font-bold px-2 py-0.5 bg-neutral-100 border border-neutral-300 rounded text-neutral-800">
              Est. MRR: Rp {{ metrics.attributedMrr.toLocaleString('id-ID') }}
            </span>
          </div>

          <div class="overflow-x-auto">
            <table class="w-full text-xs border-collapse">
              <thead>
                <tr class="bg-neutral-100 border-b border-neutral-300 text-[10px] font-bold uppercase tracking-wider text-neutral-600">
                  <th class="py-2 px-2.5 text-left">Product / Plan Tier</th>
                  <th class="py-2 px-2.5 text-left">Stage</th>
                  <th class="py-2 px-2.5 text-right">Leads</th>
                  <th class="py-2 px-2.5 text-right">Share</th>
                  <th class="py-2 px-2.5 text-right">Unit Price</th>
                  <th class="py-2 px-2.5 text-right">Attributed MRR</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-neutral-200">
                <tr v-for="prod in productRows" :key="prod.key">
                  <td class="py-2 px-2.5 font-bold text-neutral-950">{{ prod.label }}</td>
                  <td class="py-2 px-2.5 text-neutral-600">{{ prod.stage }}</td>
                  <td class="py-2 px-2.5 text-right font-bold">{{ prod.leadsCount }}</td>
                  <td class="py-2 px-2.5 text-right text-neutral-600">{{ prod.sharePct }}%</td>
                  <td class="py-2 px-2.5 text-right text-neutral-600">
                    {{ prod.unitPrice > 0 ? 'Rp ' + prod.unitPrice.toLocaleString('id-ID') : 'Rp 0' }}
                  </td>
                  <td class="py-2 px-2.5 text-right font-black text-neutral-950">
                    Rp {{ prod.totalMrr.toLocaleString('id-ID') }}
                  </td>
                </tr>
                <tr class="bg-neutral-50 border-t-2 border-neutral-500 font-black">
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

        <!-- ROW 4: CHANNEL EFFICIENCY MATRIX -->
        <div class="border border-neutral-300 rounded-lg p-3.5 bg-white">
          <div class="text-xs font-black uppercase tracking-wider text-neutral-950 mb-0.5">
            Channel Attribution &amp; Conversion Efficiency Matrix
          </div>
          <div class="text-[11px] text-neutral-500 mb-2.5">
            Perbandingan volume pengiriman, rasio balasan, registrasi akun, dan yield relatif terhadap rata-rata
          </div>

          <div class="overflow-x-auto">
            <table class="w-full text-xs border-collapse">
              <thead>
                <tr class="bg-neutral-100 border-b border-neutral-300 text-[10px] font-bold uppercase tracking-wider text-neutral-600">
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
              <tbody class="divide-y divide-neutral-200">
                <tr v-for="row in channelRows" :key="row.channel">
                  <td class="py-2 px-2.5 font-bold text-neutral-950">{{ row.channel }}</td>
                  <td class="py-2 px-2.5 text-neutral-600">{{ row.platformLabel }}</td>
                  <td class="py-2 px-2.5 text-right">{{ row.contacted }}</td>
                  <td class="py-2 px-2.5 text-right text-neutral-600">{{ row.volumeSharePct }}%</td>
                  <td class="py-2 px-2.5 text-right">{{ row.replied }}</td>
                  <td class="py-2 px-2.5 text-right font-bold">{{ row.replyRatePct }}%</td>
                  <td class="py-2 px-2.5 text-right">{{ row.registered }}</td>
                  <td class="py-2 px-2.5 text-right font-bold">{{ row.paid }}</td>
                  <td class="py-2 px-2.5 text-right font-black text-neutral-950">{{ row.yieldLabel }}</td>
                </tr>
                <tr class="bg-neutral-50 border-t-2 border-neutral-500 font-black">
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

        <!-- ROW 5: FOLLOW-UP CADENCE & NICHE TAGS -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-3.5">
          <!-- FOLLOW-UP AUDIT (7 COLS) -->
          <div class="lg:col-span-7 border border-neutral-300 rounded-lg p-3.5 bg-neutral-50">
            <div class="text-xs font-black uppercase tracking-wider text-neutral-950">
              Follow-Up Cadence Audit (n = {{ metrics.contacted }} Contacted Leads)
            </div>
            <div class="text-[11px] text-neutral-600 mb-3">
              Bottleneck check: {{ cadence.stalledPct }}% ({{ cadence.stalledCount }} leads) hanya 1x kontak tanpa jadwal follow-up
            </div>

            <div class="h-7 w-full rounded overflow-hidden border border-neutral-300 flex mb-3 bg-neutral-200">
              <div
                v-if="cadence.stalledCount > 0"
                class="h-full bg-neutral-950 text-white text-[10px] font-bold flex items-center justify-center px-2 truncate"
                :style="{ width: cadence.stalledPct + '%' }"
              >
                <span v-if="Number(cadence.stalledPct) >= 22">
                  {{ cadence.stalledPct }}% ({{ cadence.stalledCount }}) — Single-Touch, Zero FU
                </span>
              </div>
              <div
                v-if="cadence.scheduledOrMultiCount > 0"
                class="h-full bg-neutral-500"
                :style="{ width: cadence.scheduledOrMultiPct + '%' }"
              ></div>
              <div
                v-if="cadence.closedCount > 0"
                class="h-full bg-neutral-300"
                :style="{ width: cadence.closedPct + '%' }"
              ></div>
              <div
                v-if="cadence.repliedCount > 0"
                class="h-full bg-neutral-700"
                :style="{ width: cadence.repliedPct + '%' }"
              ></div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 text-[11px] font-semibold text-neutral-700">
              <div class="flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-[2px] bg-neutral-950 inline-block shrink-0"></span>
                <span>{{ cadence.stalledCount }} Single-Touch Stalled ({{ cadence.stalledPct }}%)</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-[2px] bg-neutral-500 inline-block shrink-0"></span>
                <span>{{ cadence.scheduledOrMultiCount }} Multi-Touch / Scheduled FU ({{ cadence.scheduledOrMultiPct }}%)</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-[2px] bg-neutral-300 border border-neutral-400 inline-block shrink-0"></span>
                <span>{{ cadence.closedCount }} Closed / No Response ({{ cadence.closedPct }}%)</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="w-2.5 h-2.5 rounded-[2px] bg-neutral-700 inline-block shrink-0"></span>
                <span>{{ cadence.repliedCount }} Replied / Active ({{ cadence.repliedPct }}%)</span>
              </div>
            </div>
          </div>

          <!-- PRODUCT INTEREST / NICHE LABELS (5 COLS) -->
          <div class="lg:col-span-5 border border-neutral-300 rounded-lg p-3.5 bg-white">
            <div class="text-xs font-black uppercase tracking-wider text-neutral-950">
              Lead Segment &amp; Feature Interest
            </div>
            <div class="text-[11px] text-neutral-500 mb-2.5">
              Distribusi label niche &amp; kebutuhan produk prospek
            </div>

            <div class="space-y-2">
              <div v-for="seg in segmentRows.slice(0, 5)" :key="seg.label" class="space-y-1">
                <div class="flex justify-between text-[11px]">
                  <span class="font-bold text-neutral-900 truncate pr-2">{{ seg.label }}</span>
                  <span class="text-neutral-600 shrink-0">
                    {{ seg.total }} leads &bull; {{ seg.replied }} reply ({{ seg.replyRatePct }}%)
                  </span>
                </div>
                <div class="h-2 bg-neutral-100 rounded-sm overflow-hidden">
                  <div class="h-full bg-neutral-800" :style="{ width: seg.sharePct + '%' }"></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- ROW 6: 1-TAP TEMPLATE ATTRIBUTION (WEB ONLY) -->
        <div v-if="templateRows.length > 0" class="border border-neutral-300 rounded-lg p-3.5 bg-white">
          <div class="text-xs font-black uppercase tracking-wider text-neutral-950 mb-0.5">
            1-Tap Outreach Template Attribution
          </div>
          <div class="text-[11px] text-neutral-500 mb-2.5">
            Efektivitas copywriting template berdasarkan log interaksi aktual
          </div>
          <div class="overflow-x-auto">
            <table class="w-full text-xs border-collapse">
              <thead>
                <tr class="bg-neutral-100 border-b border-neutral-300 text-[10px] font-bold uppercase tracking-wider text-neutral-600">
                  <th class="py-1.5 px-2.5 text-left">Template Name</th>
                  <th class="py-1.5 px-2.5 text-right">Sent</th>
                  <th class="py-1.5 px-2.5 text-right">Replied</th>
                  <th class="py-1.5 px-2.5 text-right">Reply %</th>
                  <th class="py-1.5 px-2.5 text-right">Registered / Paid</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-neutral-200">
                <tr v-for="tpl in templateRows" :key="tpl.name">
                  <td class="py-1.5 px-2.5 font-bold text-neutral-900">{{ tpl.name }}</td>
                  <td class="py-1.5 px-2.5 text-right">{{ tpl.used }}</td>
                  <td class="py-1.5 px-2.5 text-right">{{ tpl.replied }}</td>
                  <td class="py-1.5 px-2.5 text-right font-bold">{{ tpl.replyRatePct }}%</td>
                  <td class="py-1.5 px-2.5 text-right font-bold">{{ tpl.registered }} ({{ tpl.paid }} paid)</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- NEUTRAL REPORT FOOTER -->
        <div class="pt-2.5 border-t border-neutral-200 flex items-center justify-between text-[11px] text-neutral-500">
          <span>Source: Internal CRM &amp; Product Billing Dataset (N = {{ metrics.totalLeads }} Leads)</span>
          <span>Generated {{ todayFormatted }} &bull; Page 1 of 1</span>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { supabase } from '../../lib/supabase'
import { useNotify } from '../../composables/useNotify'
import { RefreshCw, Download, Filter } from 'lucide-vue-next'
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

const PRODUCT_CATALOG: Record<string, { label: string; price: number; stage: string; rank: number }> = {
  agency:      { label: 'Agency BYOK',     price: 249000, stage: 'Paid Subscription', rank: 1 },
  business:    { label: 'Business Plan',   price: 179000, stage: 'Paid Subscription', rank: 2 },
  pro:         { label: 'Pro Plan',        price: 99000,  stage: 'Paid Subscription', rank: 3 },
  starter:     { label: 'Starter Plan',    price: 59000,  stage: 'Paid Subscription', rank: 4 },
  paid_credit: { label: 'Pro Token (100)', price: 29000,  stage: 'Paid Credit',       rank: 5 },
  paid_byok:   { label: 'Pro BYOK',        price: 19000,  stage: 'Paid BYOK',         rank: 6 },
  trial:       { label: 'Free Trial (7d)', price: 0,      stage: 'Active Trial',      rank: 7 },
  none:        { label: 'Registered Free', price: 0,      stage: 'Account Created',   rank: 8 },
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
    { label: '1. Total Leads Captured', count: tot, color: '#0A0A0A', minW: 100 },
    { label: '2. Contacted / Outreach Sent', count: metrics.value.contacted, color: '#262626', minW: 8 },
    { label: '3. Replied / Warm Conversation', count: metrics.value.interestedOrWarm, color: '#525252', minW: 6 },
    { label: '4. Trial / Account Registered', count: metrics.value.registeredTotal, color: '#737373', minW: 5 },
    { label: '5. Paid Product Customer', count: metrics.value.paidCount, color: '#0A0A0A', minW: 5 },
  ]
  return items.map((item, idx) => {
    const rawPct = tot > 0 ? (item.count / tot) * 100 : 0
    const barWidth = idx === 0
      ? (tot > 0 ? 100 : 0)
      : (item.count > 0 ? Math.max(item.minW, rawPct) : 0)
    return {
      label: item.label,
      count: item.count,
      pct: fmtPct(item.count, tot),
      barWidth: Math.min(100, barWidth),
      color: item.color,
    }
  })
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
    }
    if (!map.has(lead.productKey)) {
      map.set(lead.productKey, {
        key: lead.productKey,
        label: meta.label,
        stage: meta.stage,
        unitPrice: meta.price,
        rank: meta.rank,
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

      const platCounts: Record<string, number> = {}
      for (const g of group) platCounts[g.platformLabel] = (platCounts[g.platformLabel] || 0) + 1
      const topPlatform = Object.entries(platCounts).sort((a, b) => b[1] - a[1])[0]?.[0] || '-'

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
        platformLabel: topPlatform,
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

    const M = 120
    const CW = W - M * 2

    ctx.fillStyle = '#0A0A0A'
    ctx.fillRect(M, 96, CW, 8)

    ctx.font = `700 22px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.textAlign = 'left'
    ctx.fillText(`BUSINESS INTELLIGENCE REPORT   |   ${periodLabel.value.toUpperCase()} (${platformLabel.value.toUpperCase()})`, M, 152)

    ctx.font = `800 52px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('Outbound Funnel & Product Conversion Audit', M, 222)

    ctx.font = `500 26px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.fillText(
      `Cohort: ${metrics.value.totalLeads} Leads  •  Active Outreach: ${metrics.value.contacted} DMs  •  Registered: ${metrics.value.registeredTotal} (${metrics.value.paidCount} Paid)`,
      M,
      272
    )

    // ROW 1: 4 KPI CARDS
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
        title: 'PAID & ATTRIBUTED MRR',
        val: `${metrics.value.paidRatePct}%`,
        sub: `${metrics.value.paidCount} Paid • Rp ${metrics.value.attributedMrr.toLocaleString('id-ID')}`,
        accent: '#0A0A0A',
      },
    ]

    const kpiGap = 32
    const kpiW = (CW - kpiGap * 3) / 4
    kpiCards.forEach((k, i) => {
      const kx = M + i * (kpiW + kpiGap)
      const ky = 320
      const kh = 225
      drawRoundRect(ctx, kx, ky, kpiW, kh, 16, '#FAFAFA', '#D4D4D4', 2)
      ctx.fillStyle = k.accent
      ctx.fillRect(kx, ky + 12, 10, kh - 24)

      ctx.textAlign = 'left'
      ctx.font = `700 20px ${fontStack}`
      ctx.fillStyle = '#525252'
      ctx.fillText(k.title, kx + 32, ky + 52)

      ctx.font = `800 54px ${fontStack}`
      ctx.fillStyle = '#0A0A0A'
      ctx.fillText(k.val, kx + 32, ky + 128)

      ctx.font = `600 21px ${fontStack}`
      ctx.fillStyle = '#404040'
      ctx.fillText(fitText(ctx, k.sub, kpiW - 48), kx + 32, ky + 182)
    })

    // ROW 2: 2-COLUMN ANALYTICAL CHARTS
    const colGap = 32
    const colW = (CW - colGap) / 2
    const row2Y = 580
    const row2H = 545

    drawRoundRect(ctx, M, row2Y, colW, row2H, 18, '#FFFFFF', '#D4D4D4', 2)
    ctx.textAlign = 'left'
    ctx.font = `800 24px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('CHANNEL VOLUME VS. REPLY RATE', M + 36, row2Y + 52)

    ctx.font = `500 20px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.fillText('Share of outreach volume (%) vs. reply conversion (%)', M + 36, row2Y + 86)

    const topChannels = channelRows.value.slice(0, 4)
    topChannels.forEach((ch, idx) => {
      const ry = row2Y + 135 + idx * 96
      ctx.textAlign = 'left'
      ctx.font = `700 21px ${fontStack}`
      ctx.fillStyle = '#171717'
      ctx.fillText(fitText(ctx, `${ch.channel} (n=${ch.contacted})`, colW - 220), M + 36, ry)

      ctx.textAlign = 'right'
      ctx.font = `600 19px ${fontStack}`
      ctx.fillStyle = '#737373'
      ctx.fillText(ch.platformLabel, M + colW - 36, ry)

      const barX = M + 135
      const barMaxW = colW - 285
      ctx.textAlign = 'left'
      ctx.font = `600 18px ${fontStack}`
      ctx.fillStyle = '#525252'
      ctx.fillText('Volume', M + 36, ry + 32)
      ctx.fillStyle = '#F0F0F0'
      ctx.fillRect(barX, ry + 16, barMaxW, 18)
      ctx.fillStyle = '#A3A3A3'
      ctx.fillRect(barX, ry + 16, Math.max(4, (Number(ch.volumeSharePct) / 100) * barMaxW), 18)
      ctx.textAlign = 'right'
      ctx.font = `700 19px ${fontStack}`
      ctx.fillText(`${ch.volumeSharePct}%`, M + colW - 36, ry + 32)

      ctx.textAlign = 'left'
      ctx.font = `700 18px ${fontStack}`
      ctx.fillStyle = '#0A0A0A'
      ctx.fillText('Reply', M + 36, ry + 62)
      ctx.fillStyle = '#F0F0F0'
      ctx.fillRect(barX, ry + 46, barMaxW, 18)
      const repScale = Math.min(1, Number(ch.replyRatePct) / 15)
      ctx.fillStyle = Number(ch.replyRatePct) > 0 ? '#0A0A0A' : '#D4D4D4'
      ctx.fillRect(barX, ry + 46, Number(ch.replyRatePct) > 0 ? Math.max(14, repScale * barMaxW) : 6, 18)
      ctx.textAlign = 'right'
      ctx.font = `800 19px ${fontStack}`
      ctx.fillText(`${ch.replyRatePct}%`, M + colW - 36, ry + 62)
    })

    const rx = M + colW + colGap
    drawRoundRect(ctx, rx, row2Y, colW, row2H, 18, '#FFFFFF', '#D4D4D4', 2)
    ctx.textAlign = 'left'
    ctx.font = `800 24px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('PIPELINE CONVERSION FUNNEL', rx + 36, row2Y + 52)

    ctx.font = `500 20px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.fillText(`Lead progression from capture to paid (N = ${metrics.value.totalLeads})`, rx + 36, row2Y + 86)

    funnelStages.value.forEach((st, idx) => {
      const fy = row2Y + 135 + idx * 78
      ctx.textAlign = 'left'
      ctx.font = `700 20px ${fontStack}`
      ctx.fillStyle = '#171717'
      ctx.fillText(st.label, rx + 36, fy)

      ctx.textAlign = 'right'
      ctx.font = `800 20px ${fontStack}`
      ctx.fillStyle = '#0A0A0A'
      ctx.fillText(`${st.count} (${st.pct}%)`, rx + colW - 36, fy)

      const trackW = colW - 72
      ctx.fillStyle = '#F0F0F0'
      ctx.fillRect(rx + 36, fy + 14, trackW, 28)
      ctx.fillStyle = st.color
      ctx.fillRect(rx + 36, fy + 14, (st.barWidth / 100) * trackW, 28)
    })

    // ROW 3: PRODUCT & PLAN ATTRIBUTION TABLE
    const row3Y = 1160
    const row3H = 445
    drawRoundRect(ctx, M, row3Y, CW, row3H, 18, '#FFFFFF', '#D4D4D4', 2)

    ctx.textAlign = 'left'
    ctx.font = `800 24px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('PRODUCT & PLAN ATTRIBUTION MATRIX', M + 36, row3Y + 50)

    ctx.textAlign = 'right'
    ctx.font = `700 21px ${fontStack}`
    ctx.fillStyle = '#262626'
    ctx.fillText(`Attributed MRR: Rp ${metrics.value.attributedMrr.toLocaleString('id-ID')}`, M + CW - 36, row3Y + 50)

    ctx.fillStyle = '#F5F5F5'
    ctx.fillRect(M + 24, row3Y + 74, CW - 48, 48)

    const pCols = [M + 42, M + 560, M + 1020, M + 1260, M + 1580, M + CW - 42]
    const pHeaders = ['Product / Plan Tier', 'Stage', 'Leads', 'Share', 'Unit Price', 'Attributed MRR']
    const pAligns: CanvasTextAlign[] = ['left', 'left', 'right', 'right', 'right', 'right']

    pHeaders.forEach((h, i) => {
      ctx.textAlign = pAligns[i]
      ctx.font = `700 19px ${fontStack}`
      ctx.fillStyle = '#404040'
      ctx.fillText(h, pCols[i], row3Y + 105)
    })

    const displayProds = productRows.value.slice(0, 4)
    displayProds.forEach((pr, idx) => {
      const py = row3Y + 162 + idx * 54
      ctx.strokeStyle = '#EFEFEF'
      ctx.lineWidth = 1.5
      ctx.beginPath()
      ctx.moveTo(M + 24, py + 18)
      ctx.lineTo(M + CW - 24, py + 18)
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
        ctx.font = ci === 0 || ci === 5 ? `800 20px ${fontStack}` : `500 20px ${fontStack}`
        ctx.fillStyle = ci === 0 || ci === 5 ? '#0A0A0A' : '#404040'
        ctx.fillText(v, pCols[ci], py)
      })
    })

    const pTotY = row3Y + 398
    ctx.strokeStyle = '#737373'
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
      ctx.fillStyle = '#0A0A0A'
      ctx.fillText(v, pCols[ci], pTotY)
    })

    // ROW 4: CHANNEL ATTRIBUTION & YIELD MATRIX
    const row4Y = 1640
    const row4H = 510
    drawRoundRect(ctx, M, row4Y, CW, row4H, 18, '#FFFFFF', '#D4D4D4', 2)

    ctx.textAlign = 'left'
    ctx.font = `800 24px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText('CHANNEL ATTRIBUTION & CONVERSION EFFICIENCY MATRIX', M + 36, row4Y + 50)

    ctx.fillStyle = '#F5F5F5'
    ctx.fillRect(M + 24, row4Y + 74, CW - 48, 48)

    const cCols = [M + 42, M + 520, M + 790, M + 990, M + 1190, M + 1410, M + 1620, M + CW - 42]
    const cHeaders = ['Channel / Segment', 'Platform', 'Sent', 'Share', 'Replies', 'Reply %', 'Paid', 'Yield']
    const cAligns: CanvasTextAlign[] = ['left', 'left', 'right', 'right', 'right', 'right', 'right', 'right']

    cHeaders.forEach((h, i) => {
      ctx.textAlign = cAligns[i]
      ctx.font = `700 19px ${fontStack}`
      ctx.fillStyle = '#404040'
      ctx.fillText(h, cCols[i], row4Y + 105)
    })

    const displayChRows = channelRows.value.slice(0, 5)
    displayChRows.forEach((cr, idx) => {
      const cy = row4Y + 162 + idx * 54
      ctx.strokeStyle = '#EFEFEF'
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
        ctx.font = [0, 5, 7].includes(ci) ? `800 20px ${fontStack}` : `500 20px ${fontStack}`
        ctx.fillStyle = [0, 5, 7].includes(ci) ? '#0A0A0A' : '#404040'
        ctx.fillText(v, cCols[ci], cy)
      })
    })

    const cTotY = row4Y + 462
    ctx.strokeStyle = '#737373'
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
      ctx.fillStyle = '#0A0A0A'
      ctx.fillText(v, cCols[ci], cTotY)
    })

    // ROW 5: FOLLOW-UP CADENCE AUDIT
    const row5Y = 2185
    const row5H = 365
    drawRoundRect(ctx, M, row5Y, CW, row5H, 18, '#FAFAFA', '#D4D4D4', 2)

    ctx.textAlign = 'left'
    ctx.font = `800 24px ${fontStack}`
    ctx.fillStyle = '#0A0A0A'
    ctx.fillText(`FOLLOW-UP CADENCE AUDIT (n = ${cadence.value.n} CONTACTED LEADS)`, M + 36, row5Y + 52)

    ctx.font = `500 21px ${fontStack}`
    ctx.fillStyle = '#525252'
    ctx.fillText(
      `Pipeline bottleneck: ${cadence.value.stalledPct}% (${cadence.value.stalledCount} leads) contacted once with zero follow-up scheduled`,
      M + 36,
      row5Y + 88
    )

    const barX = M + 36
    const barY = row5Y + 120
    const barW = CW - 72
    const barH = 74

    ctx.fillStyle = '#E5E5E5'
    ctx.fillRect(barX, barY, barW, barH)

    const segs = [
      { count: cadence.value.stalledCount, pct: Number(cadence.value.stalledPct), col: '#171717', label: `${cadence.value.stalledPct}% (${cadence.value.stalledCount} leads) — Single-Touch, Zero Follow-Up` },
      { count: cadence.value.scheduledOrMultiCount, pct: Number(cadence.value.scheduledOrMultiPct), col: '#737373', label: '' },
      { count: cadence.value.closedCount, pct: Number(cadence.value.closedPct), col: '#D4D4D4', label: '' },
      { count: cadence.value.repliedCount, pct: Number(cadence.value.repliedPct), col: '#404040', label: '' },
    ]

    let curX = barX
    for (const s of segs) {
      if (s.count <= 0) continue
      const sw = (s.pct / 100) * barW
      ctx.fillStyle = s.col
      ctx.fillRect(curX, barY, sw, barH)
      if (s.label && sw > 520) {
        ctx.textAlign = 'center'
        ctx.font = `700 22px ${fontStack}`
        ctx.fillStyle = '#FFFFFF'
        ctx.fillText(s.label, curX + sw / 2, barY + 45)
      }
      curX += sw
    }

    const legendItems = [
      { col: '#171717', txt: `${cadence.value.stalledCount} Single-Touch Stalled (${cadence.value.stalledPct}%)` },
      { col: '#737373', txt: `${cadence.value.scheduledOrMultiCount} Multi-Touch / Scheduled FU (${cadence.value.scheduledOrMultiPct}%)` },
      { col: '#D4D4D4', txt: `${cadence.value.closedCount} Closed / No Response (${cadence.value.closedPct}%)` },
      { col: '#404040', txt: `${cadence.value.repliedCount} Replied / Active (${cadence.value.repliedPct}%)` },
    ]

    legendItems.forEach((leg, idx) => {
      const colIdx = idx % 2
      const rowIdx = Math.floor(idx / 2)
      const lx = M + 36 + colIdx * 920
      const ly = row5Y + 242 + rowIdx * 48

      ctx.fillStyle = leg.col
      ctx.fillRect(lx, ly - 18, 22, 22)
      ctx.strokeStyle = '#A3A3A3'
      ctx.lineWidth = 1
      ctx.strokeRect(lx, ly - 18, 22, 22)

      ctx.textAlign = 'left'
      ctx.font = `700 21px ${fontStack}`
      ctx.fillStyle = '#262626'
      ctx.fillText(leg.txt, lx + 34, ly)
    })

    // FOOTER
    ctx.textAlign = 'left'
    ctx.font = `500 20px ${fontStack}`
    ctx.fillStyle = '#737373'
    ctx.fillText(`Source: Internal CRM & Product Billing Dataset (N = ${metrics.value.totalLeads} Leads)`, M, 2615)

    ctx.textAlign = 'right'
    ctx.fillText(`Generated ${todayFormatted.value}  •  Page 1 of 1`, M + CW, 2615)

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
