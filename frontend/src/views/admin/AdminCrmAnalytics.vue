<template>
  <div class="space-y-6">
    <!-- HEADER -->
    <div class="flex items-center justify-between gap-3">
      <div>
        <h1 class="text-xl md:text-2xl font-bold tracking-tight">Sales Analytics</h1>
        <p class="text-xs theme-text-muted mt-0.5">Performa outreach, response rate, konversi per platform & channel.</p>
      </div>
      <button
        @click="fetchAnalytics"
        :disabled="loading"
        class="btn btn-secondary btn-sm flex items-center gap-1.5"
      >
        <RefreshCw class="w-3.5 h-3.5" :class="{ 'animate-spin': loading }" />
        <span>Refresh</span>
      </button>
    </div>

    <div v-if="loading" class="p-10 text-center text-sm theme-text-muted animate-pulse">
      Menghitung data analitik...
    </div>

    <template v-else>
      <!-- TOP KPI CARDS -->
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div class="card p-4">
          <div class="text-[11px] font-bold uppercase theme-text-muted">Total Outreach</div>
          <div class="text-2xl font-black mt-1">{{ stats.totalOutreach }}</div>
          <div class="text-[11px] theme-text-muted mt-0.5">dari {{ leads.length }} total leads</div>
        </div>

        <div class="card p-4">
          <div class="text-[11px] font-bold uppercase theme-text-muted">Response Rate</div>
          <div class="text-2xl font-black mt-1">{{ stats.responseRate }}%</div>
          <div class="text-[11px] theme-text-muted mt-0.5">{{ stats.repliedCount }} prospek membalas</div>
        </div>

        <div class="card p-4">
          <div class="text-[11px] font-bold uppercase theme-text-muted">Trial & Activated</div>
          <div class="text-2xl font-black mt-1">{{ stats.trialCount }} / {{ stats.activatedCount }}</div>
          <div class="text-[11px] theme-text-muted mt-0.5">Interested: {{ stats.interestedCount }}</div>
        </div>

        <div class="card p-4">
          <div class="text-[11px] font-bold uppercase theme-text-muted">Paying Customers</div>
          <div class="text-2xl font-black mt-1 text-emerald-500">{{ stats.paidCount }}</div>
          <div class="text-[11px] theme-text-muted mt-0.5">Conv. Rate: {{ stats.conversionRate }}%</div>
        </div>
      </div>

      <!-- PLATFORM BREAKDOWN -->
      <div class="card overflow-hidden">
        <div class="p-4 border-b theme-border">
          <h2 class="text-sm font-bold">Performa per Platform</h2>
          <p class="text-xs theme-text-muted mt-0.5">Distribusi seluruh {{ leads.length }} leads lintas platform.</p>
        </div>
        <div class="divide-y theme-border">
          <div v-for="pl in platformBreakdown" :key="pl.key" class="p-4 flex flex-wrap items-center justify-between gap-3">
            <div>
              <div class="font-bold text-sm">{{ pl.label }}</div>
              <div class="text-[11px] theme-text-muted">Contacted: {{ pl.contacted }} / {{ pl.total }} leads</div>
            </div>
            <div class="flex items-center gap-4 text-xs">
              <div class="text-right">
                <div class="text-[10px] theme-text-muted">Replied</div>
                <div class="font-bold">{{ pl.replied }} ({{ pl.replyRate }}%)</div>
              </div>
              <div class="text-right">
                <div class="text-[10px] theme-text-muted">Trial/Act</div>
                <div class="font-bold">{{ pl.trialOrActivated }}</div>
              </div>
              <div class="text-right">
                <div class="text-[10px] theme-text-muted">Paid</div>
                <div class="font-bold text-emerald-500">{{ pl.paid }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- CHANNEL EFFECTIVENESS -->
      <div class="card overflow-hidden">
        <div class="p-4 border-b theme-border flex items-center justify-between gap-2">
          <div>
            <h2 class="text-sm font-bold">Efektivitas Outreach Channel</h2>
            <p class="text-xs theme-text-muted mt-0.5">Tersinkron untuk seluruh {{ leads.length }} leads aktif.</p>
          </div>
          <span class="text-xs font-bold px-2.5 py-1 rounded-lg theme-bg-sec border theme-border">
            {{ totalChannelLeads }} leads terdata
          </span>
        </div>

        <!-- Mobile Cards -->
        <div class="md:hidden divide-y theme-border">
          <div v-for="row in channelBreakdown" :key="row.channel" class="p-4 space-y-2">
            <div class="flex items-center justify-between">
              <span class="font-bold text-sm">{{ row.channel }}</span>
              <span class="text-xs font-bold text-emerald-500">{{ row.paid }} Paid ({{ row.paidRate }}%)</span>
            </div>
            <div class="grid grid-cols-3 gap-2 text-xs theme-bg-sec p-2.5 rounded-lg">
              <div>
                <div class="text-[10px] theme-text-muted">Leads / Sent</div>
                <div class="font-bold">{{ row.total }} / {{ row.contacted }}</div>
              </div>
              <div>
                <div class="text-[10px] theme-text-muted">Replied</div>
                <div class="font-bold">{{ row.replied }} ({{ row.replyRate }}%)</div>
              </div>
              <div>
                <div class="text-[10px] theme-text-muted">Trial / Act</div>
                <div class="font-bold">{{ row.trialOrActivated }}</div>
              </div>
            </div>
          </div>
        </div>

        <!-- Desktop Table -->
        <div class="hidden md:block overflow-x-auto">
          <table class="w-full text-left text-sm">
            <thead class="theme-bg-sec border-b theme-border text-xs uppercase theme-text-muted">
              <tr>
                <th class="p-4 font-bold">Outreach Channel</th>
                <th class="p-4 font-bold text-right">Total / Contacted</th>
                <th class="p-4 font-bold text-right">Replied</th>
                <th class="p-4 font-bold text-right">Interested</th>
                <th class="p-4 font-bold text-right">Trial / Activated</th>
                <th class="p-4 font-bold text-right">Paying</th>
              </tr>
            </thead>
            <tbody class="divide-y theme-border">
              <tr v-for="row in channelBreakdown" :key="row.channel" class="hover:theme-bg-sec transition-colors">
                <td class="p-4 font-bold">{{ row.channel }}</td>
                <td class="p-4 text-right">{{ row.total }} / {{ row.contacted }}</td>
                <td class="p-4 text-right">{{ row.replied }} ({{ row.replyRate }}%)</td>
                <td class="p-4 text-right">{{ row.interested }}</td>
                <td class="p-4 text-right">{{ row.trialOrActivated }}</td>
                <td class="p-4 text-right font-bold text-emerald-500">{{ row.paid }} ({{ row.paidRate }}%)</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- PIPELINE DISTRIBUTIONS -->
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div class="card p-4 space-y-3">
          <h3 class="text-sm font-bold">Status Komunikasi</h3>
          <div class="space-y-2.5">
            <div v-for="item in commBreakdown" :key="item.label" class="space-y-1">
              <div class="flex justify-between text-xs">
                <span class="font-medium">{{ item.label }}</span>
                <span class="font-bold">{{ item.count }} ({{ item.pct }}%)</span>
              </div>
              <div class="w-full h-2 rounded-full theme-bg-sec overflow-hidden">
                <div class="h-full bg-[var(--accent)] rounded-full" :style="{ width: item.pct + '%' }"></div>
              </div>
            </div>
          </div>
        </div>

        <div class="card p-4 space-y-3">
          <h3 class="text-sm font-bold">Status Konversi</h3>
          <div class="space-y-2.5">
            <div v-for="item in convBreakdown" :key="item.label" class="space-y-1">
              <div class="flex justify-between text-xs">
                <span class="font-medium">{{ item.label }}</span>
                <span class="font-bold">{{ item.count }} ({{ item.pct }}%)</span>
              </div>
              <div class="w-full h-2 rounded-full theme-bg-sec overflow-hidden">
                <div class="h-full bg-[var(--accent)] rounded-full" :style="{ width: item.pct + '%' }"></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { supabase } from '../../lib/supabase'
import { useNotify } from '../../composables/useNotify'
import { RefreshCw } from 'lucide-vue-next'
import {
  CHANNEL_OPTIONS,
  COMM_STATUS_OPTIONS,
  CONV_STATUS_OPTIONS,
  PLATFORMS,
  detectLeadPlatform,
} from './crm/crmPlatforms'

interface AnalyticsLead {
  id: string
  threads_url: string
  outreach_channel: string
  comm_status: string
  conversion_status: string
}

const { showToast } = useNotify()
const leads = ref<AnalyticsLead[]>([])
const loading = ref(true)

const stats = computed(() => {
  const contactedLeads = leads.value.filter(l => l.comm_status !== 'Not Contacted')
  const totalOutreach = contactedLeads.length
  const repliedCount = leads.value.filter(l => l.comm_status === 'Replied').length
  const interestedCount = leads.value.filter(l => l.conversion_status === 'Interested').length
  const trialCount = leads.value.filter(l => l.conversion_status === 'Trial Started').length
  const activatedCount = leads.value.filter(l => l.conversion_status === 'Activated').length
  const paidCount = leads.value.filter(l => l.conversion_status === 'Paid').length

  return {
    totalOutreach,
    repliedCount,
    responseRate: totalOutreach > 0 ? Math.round((repliedCount / totalOutreach) * 100) : 0,
    interestedCount,
    trialCount,
    activatedCount,
    paidCount,
    conversionRate: totalOutreach > 0 ? Math.round((paidCount / totalOutreach) * 100) : 0,
  }
})

const platformBreakdown = computed(() => {
  return PLATFORMS.map(pl => {
    const group = leads.value.filter(l => detectLeadPlatform(l) === pl.key)
    const total = group.length
    const contacted = group.filter(l => l.comm_status !== 'Not Contacted').length
    const replied = group.filter(l => l.comm_status === 'Replied').length
    const trialOrActivated = group.filter(l => ['Trial Started', 'Activated'].includes(l.conversion_status)).length
    const paid = group.filter(l => l.conversion_status === 'Paid').length
    return {
      key: pl.key,
      label: pl.label,
      total,
      contacted,
      replied,
      replyRate: contacted > 0 ? Math.round((replied / contacted) * 100) : 0,
      trialOrActivated,
      paid,
    }
  }).filter(row => row.total > 0)
})

const channelBreakdown = computed(() => {
  const discovered = Array.from(
    new Set(leads.value.map(l => (l.outreach_channel || 'Cold DM').trim() || 'Cold DM'))
  )
  const allChannels = [
    ...CHANNEL_OPTIONS,
    ...discovered.filter(ch => !CHANNEL_OPTIONS.includes(ch)),
  ]

  return allChannels
    .map(ch => {
      const group = leads.value.filter(l => ((l.outreach_channel || 'Cold DM').trim() || 'Cold DM') === ch)
      const total = group.length
      const contacted = group.filter(l => l.comm_status !== 'Not Contacted').length
      const replied = group.filter(l => l.comm_status === 'Replied').length
      const interested = group.filter(l => l.conversion_status === 'Interested').length
      const trialOrActivated = group.filter(l => ['Trial Started', 'Activated'].includes(l.conversion_status)).length
      const paid = group.filter(l => l.conversion_status === 'Paid').length
      return {
        channel: ch,
        total,
        contacted,
        replied,
        replyRate: contacted > 0 ? Math.round((replied / contacted) * 100) : 0,
        interested,
        trialOrActivated,
        paid,
        paidRate: total > 0 ? Math.round((paid / total) * 100) : 0,
      }
    })
    .filter(row => row.total > 0)
    .sort((a, b) => b.total - a.total)
})

const totalChannelLeads = computed(() =>
  channelBreakdown.value.reduce((acc, row) => acc + row.total, 0)
)

const commBreakdown = computed(() => {
  const total = leads.value.length
  return COMM_STATUS_OPTIONS.map(label => {
    const count = leads.value.filter(l => l.comm_status === label).length
    return { label, count, pct: total > 0 ? Math.round((count / total) * 100) : 0 }
  })
})

const convBreakdown = computed(() => {
  const total = leads.value.length
  return CONV_STATUS_OPTIONS.map(label => {
    const count = leads.value.filter(l => l.conversion_status === label).length
    return { label, count, pct: total > 0 ? Math.round((count / total) * 100) : 0 }
  })
})

async function fetchAnalytics() {
  loading.value = true
  try {
    const { data, error } = await supabase
      .from('crm_leads')
      .select('id, threads_url, outreach_channel, comm_status, conversion_status')

    if (error) throw error
    leads.value = (data || []) as AnalyticsLead[]
  } catch (err: any) {
    showToast('Gagal memuat analitik: ' + err.message, 'error')
  } finally {
    loading.value = false
  }
}

onMounted(fetchAnalytics)
</script>
