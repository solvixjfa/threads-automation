<template>
  <div class="space-y-5">
    <!-- HEADER -->
    <div class="flex items-center justify-between gap-3">
      <div>
        <h1 class="text-xl md:text-2xl font-bold tracking-tight">Pipeline Leads</h1>
        <p class="text-xs theme-text-muted mt-0.5">
          {{ leads.length }} total leads • <span class="text-amber-500 font-bold">{{ dueFollowUpCount }} perlu follow-up</span> • <span class="text-emerald-500 font-bold">{{ registeredLeadsCount }} terdaftar Ixiera</span>
        </p>
      </div>

      <div class="flex items-center gap-1.5 shrink-0">
        <button
          @click="fetchLeads"
          :disabled="loading"
          class="p-2 rounded-lg border theme-border theme-bg theme-text-muted hover:theme-text"
          title="Refresh data"
        >
          <RefreshCw class="w-4 h-4" :class="{ 'animate-spin': loading }" />
        </button>

        <button
          type="button"
          @click="openBulkModal"
          class="btn btn-secondary btn-sm flex items-center gap-1.5 px-3 py-2 font-bold"
        >
          <ListPlus class="w-4 h-4" />
          <span>Bulk</span>
        </button>

        <button
          @click="openCreateLeadModal"
          class="btn btn-primary btn-sm flex items-center gap-1.5 px-3 py-2"
        >
          <Plus class="w-4 h-4" />
          <span>Baru</span>
        </button>
      </div>
    </div>

    <!-- EVALUATION SCORECARD (TAP TO FILTER) -->
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-2">
      <button
        type="button"
        @click="toggleQuickCommFilter('Contacted')"
        class="card p-2.5 text-left transition border"
        :class="commFilter === 'Contacted' ? 'border-[var(--accent)]' : 'theme-border'"
      >
        <div class="text-[10px] font-bold uppercase theme-text-muted">Contacted</div>
        <div class="text-base font-black mt-0.5">{{ evalStats.contacted }} <span class="text-[11px] font-normal theme-text-muted">/ {{ leads.length }}</span></div>
      </button>

      <button
        type="button"
        @click="toggleQuickCommFilter('Replied')"
        class="card p-2.5 text-left transition border"
        :class="commFilter === 'Replied' ? 'border-emerald-500' : 'theme-border'"
      >
        <div class="text-[10px] font-bold uppercase text-emerald-500">Replied</div>
        <div class="text-base font-black mt-0.5 text-emerald-500">{{ evalStats.replied }} <span class="text-[11px] font-bold">({{ evalStats.replyRate }}%)</span></div>
      </button>

      <button
        type="button"
        @click="toggleQuickCommFilter('No Response')"
        class="card p-2.5 text-left transition border"
        :class="commFilter === 'No Response' ? 'border-amber-500' : 'theme-border'"
      >
        <div class="text-[10px] font-bold uppercase text-amber-500">No Response</div>
        <div class="text-base font-black mt-0.5 text-amber-500">{{ evalStats.noResponse }} <span class="text-[11px] font-bold">({{ evalStats.noResponseRate }}%)</span></div>
      </button>

      <button
        type="button"
        @click="appStatusFilter = appStatusFilter === 'REGISTERED' ? 'ALL' : 'REGISTERED'"
        class="card p-2.5 text-left transition border"
        :class="appStatusFilter === 'REGISTERED' ? 'border-blue-500' : 'theme-border'"
      >
        <div class="text-[10px] font-bold uppercase text-blue-400">Daftar / Trial</div>
        <div class="text-base font-black mt-0.5 text-blue-400">{{ registeredLeadsCount }} <span class="text-[11px] font-bold">({{ evalStats.regRate }}%)</span></div>
      </button>
    </div>

      <!-- ACTION BAR: SYNC KONVERSI & BREAKDOWN EVALUASI -->
      <div class="flex flex-wrap items-center gap-2">
        <button
          type="button"
          @click="showEvalBreakdown = !showEvalBreakdown"
          class="btn btn-secondary btn-sm flex items-center gap-1.5 text-xs font-bold"
          :class="{ 'border-[var(--accent)]': showEvalBreakdown }"
        >
          <BarChart3 class="w-3.5 h-3.5" />
          <span>{{ showEvalBreakdown ? 'Tutup Evaluasi' : 'Evaluasi Channel & Template' }}</span>
        </button>

        <button
          v-if="pendingSyncLeads.length > 0"
          type="button"
          @click="syncAllConversions"
          :disabled="syncingConversions"
          class="btn btn-sm bg-emerald-500 text-white hover:opacity-90 flex items-center gap-1.5 text-xs font-bold"
        >
          <CheckCircle2 class="w-3.5 h-3.5" />
          <span>{{ syncingConversions ? 'Menyinkronkan...' : `Sync ${pendingSyncLeads.length} Konversi (Trial/Paid)` }}</span>
        </button>
      </div>

      <!-- COLLAPSIBLE CHANNEL & TEMPLATE BREAKDOWN -->
      <div v-if="showEvalBreakdown" class="card p-3.5 space-y-4 border theme-border">
        <div class="space-y-2">
          <div class="text-[11px] font-bold uppercase tracking-wider theme-text-muted">Performa per Channel</div>
          <div v-if="channelBreakdown.length === 0" class="text-xs theme-text-muted">Belum ada data channel.</div>
          <div v-else class="overflow-x-auto">
            <table class="w-full text-xs text-left">
              <thead>
                <tr class="border-b theme-border text-[10px] uppercase theme-text-muted">
                  <th class="py-1.5 pr-2">Channel</th>
                  <th class="py-1.5 px-2 text-right">Contacted</th>
                  <th class="py-1.5 px-2 text-right">Replied</th>
                  <th class="py-1.5 pl-2 text-right">Daftar</th>
                </tr>
              </thead>
              <tbody class="divide-y theme-border">
                <tr v-for="row in channelBreakdown" :key="row.channel">
                  <td class="py-1.5 pr-2 font-bold">{{ row.channel }}</td>
                  <td class="py-1.5 px-2 text-right theme-text-muted">{{ row.contacted }}/{{ row.total }}</td>
                  <td class="py-1.5 px-2 text-right font-bold text-emerald-500">{{ row.replied }} ({{ row.replyRate }}%)</td>
                  <td class="py-1.5 pl-2 text-right font-bold text-blue-400">{{ row.registered }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="space-y-2 pt-2 border-t theme-border">
          <div class="text-[11px] font-bold uppercase tracking-wider theme-text-muted">Performa Template 1-Tap Outreach</div>
          <div v-if="templateBreakdown.length === 0" class="text-xs theme-text-muted">Belum ada riwayat penggunaan template.</div>
          <div v-else class="overflow-x-auto">
            <table class="w-full text-xs text-left">
              <thead>
                <tr class="border-b theme-border text-[10px] uppercase theme-text-muted">
                  <th class="py-1.5 pr-2">Template</th>
                  <th class="py-1.5 px-2 text-right">Terkirim</th>
                  <th class="py-1.5 px-2 text-right">Replied</th>
                  <th class="py-1.5 pl-2 text-right">Daftar</th>
                </tr>
              </thead>
              <tbody class="divide-y theme-border">
                <tr v-for="row in templateBreakdown" :key="row.key">
                  <td class="py-1.5 pr-2 font-bold">{{ row.name }}</td>
                  <td class="py-1.5 px-2 text-right theme-text-muted">{{ row.used }}</td>
                  <td class="py-1.5 px-2 text-right font-bold text-emerald-500">{{ row.replied }} ({{ row.replyRate }}%)</td>
                  <td class="py-1.5 pl-2 text-right font-bold text-blue-400">{{ row.registered }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

    <!-- ULTRA-FAST QUICK PASTE BAR -->
    <form @submit.prevent="quickAddLead" class="card p-3 flex flex-col sm:flex-row gap-2">
      <input
        v-model.trim="quickUrl"
        type="text"
        :placeholder="`Paste link ${getPlatformConfig(quickPlatform).label} atau @username...`"
        class="input flex-1 text-sm"
        required
      />
      <div class="flex gap-2">
        <select
          v-model="quickPlatform"
          @change="quickChannel = getPlatformConfig(quickPlatform).defaultChannel"
          class="input text-xs font-bold w-28 sm:w-32"
        >
          <option v-for="pl in PLATFORMS" :key="pl.key" :value="pl.key">{{ pl.label }}</option>
        </select>
        <select v-model="quickChannel" class="input text-xs font-bold flex-1 sm:w-36">
          <option v-for="ch in CHANNEL_OPTIONS" :key="ch" :value="ch">{{ ch }}</option>
        </select>
        <button type="submit" :disabled="saving || !quickUrl" class="btn btn-primary btn-sm px-4 shrink-0">
          {{ saving ? '...' : 'Simpan' }}
        </button>
      </div>
    </form>

    <!-- 1-TAP OUTREACH BAR -->
    <div class="card p-3 space-y-2">
      <div class="flex items-center justify-between gap-2">
        <div class="flex items-center gap-1.5 text-xs font-bold">
          <Zap class="w-4 h-4 text-amber-400 shrink-0" />
          <span>1-Tap Outreach</span>
        </div>
        <span class="text-[11px] theme-text-muted">Salin, log & buka Threads</span>
      </div>
      <div class="grid grid-cols-[1fr_104px] gap-2">
        <select v-model="selectedTemplateId" class="input text-xs w-full min-w-0 py-2">
          <option value="">Default: Sapaan Kenalan (@username)</option>
          <option v-for="tpl in templates" :key="tpl.id" :value="tpl.id">
            [{{ tpl.category }}] {{ tpl.name }}
          </option>
        </select>
        <select v-model.number="autoFollowUpDays" class="input text-xs font-bold w-full py-2" title="Jadwal follow-up otomatis">
          <option :value="2">FU +2h</option>
          <option :value="3">FU +3h</option>
          <option :value="5">FU +5h</option>
          <option :value="0">No FU</option>
        </select>
      </div>
    </div>

    <!-- FOLLOW-UP PILLS & SEARCH -->
    <div class="space-y-2.5">
      <!-- PLATFORM TABS -->
      <div class="flex gap-1.5 overflow-x-auto pb-1">
        <button
          type="button"
          @click="platformFilter = 'ALL'"
          class="px-3 py-1.5 rounded-lg text-xs font-bold whitespace-nowrap border transition-colors"
          :class="platformFilter === 'ALL'
            ? 'bg-[var(--accent)] text-[var(--accent-text)] border-[var(--accent)]'
            : 'theme-bg theme-border theme-text-muted hover:theme-text'"
        >
          Semua Platform ({{ leads.length }})
        </button>
        <button
          v-for="pl in PLATFORMS"
          :key="pl.key"
          type="button"
          @click="selectPlatformTab(pl.key)"
          class="px-3 py-1.5 rounded-lg text-xs font-bold whitespace-nowrap border transition-colors"
          :class="platformFilter === pl.key
            ? 'bg-[var(--accent)] text-[var(--accent-text)] border-[var(--accent)]'
            : 'theme-bg theme-border theme-text-muted hover:theme-text'"
        >
          {{ pl.label }} ({{ getPlatformCount(pl.key) }})
        </button>
      </div>
      <div class="flex gap-1.5 overflow-x-auto pb-1">
        <button
          v-for="tab in FOLLOWUP_TABS"
          :key="tab.value"
          @click="followUpFilter = tab.value"
          class="px-3 py-1.5 rounded-lg text-xs font-bold whitespace-nowrap border transition-colors flex items-center gap-1.5"
          :class="followUpFilter === tab.value
            ? 'bg-[var(--accent)] text-[var(--accent-text)] border-[var(--accent)]'
            : 'theme-bg theme-border theme-text-muted hover:theme-text'"
        >
          <span>{{ tab.label }}</span>
          <span class="text-[10px] opacity-80">({{ getFollowUpTabCount(tab.value) }})</span>
        </button>
      </div>

      <!-- QUICK COMM STATUS PILLS -->
      <div class="flex gap-1.5 overflow-x-auto pb-1">
        <button
          type="button"
          @click="commFilter = 'ALL'"
          class="px-2.5 py-1 rounded-full text-[11px] font-bold whitespace-nowrap border transition-colors"
          :class="commFilter === 'ALL'
            ? 'bg-zinc-200 text-zinc-900 border-zinc-200 dark:bg-zinc-100 dark:text-zinc-900'
            : 'theme-bg theme-border theme-text-muted hover:theme-text'"
        >
          Status: Semua ({{ leads.length }})
        </button>
        <button
          v-for="cs in COMM_STATUS_OPTIONS"
          :key="cs"
          type="button"
          @click="commFilter = commFilter === cs ? 'ALL' : cs"
          class="px-2.5 py-1 rounded-full text-[11px] font-bold whitespace-nowrap border transition-colors"
          :class="commFilter === cs
            ? 'bg-[var(--accent)] text-[var(--accent-text)] border-[var(--accent)]'
            : 'theme-bg theme-border theme-text-muted hover:theme-text'"
        >
          {{ cs }} ({{ getCommCount(cs) }})
        </button>
      </div>

      <div class="flex gap-2">
        <div class="relative flex-1">
          <Search class="w-4 h-4 theme-text-muted absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            v-model.trim="searchQuery"
            type="text"
            placeholder="Cari @username, niche, atau catatan..."
            class="input w-full pl-9 text-sm"
          />
        </div>

        <button
          type="button"
          @click="showFilters = !showFilters"
          class="btn btn-secondary btn-sm px-3 flex items-center gap-1.5 shrink-0"
          :class="{ 'border-[var(--accent)]': activeFilterCount > 0 }"
        >
          <SlidersHorizontal class="w-3.5 h-3.5" />
          <span>Filter</span>
          <span v-if="activeFilterCount > 0" class="px-1.5 py-0.2 rounded-full text-[10px] bg-[var(--accent)] text-[var(--accent-text)]">
            {{ activeFilterCount }}
          </span>
        </button>
      </div>

      <!-- COLLAPSIBLE ADVANCED FILTERS -->
      <div v-if="showFilters" class="card p-3 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2">
        <div>
          <label class="block text-[10px] font-bold uppercase theme-text-muted mb-1">Komunikasi</label>
          <select v-model="commFilter" class="input w-full text-xs">
            <option value="ALL">Semua Komunikasi</option>
            <option v-for="cs in COMM_STATUS_OPTIONS" :key="cs" :value="cs">{{ cs }}</option>
          </select>
        </div>
        <div>
          <label class="block text-[10px] font-bold uppercase theme-text-muted mb-1">Konversi</label>
          <select v-model="convFilter" class="input w-full text-xs">
            <option value="ALL">Semua Konversi</option>
            <option v-for="cv in CONV_STATUS_OPTIONS" :key="cv" :value="cv">{{ cv }}</option>
          </select>
        </div>
        <div>
          <label class="block text-[10px] font-bold uppercase theme-text-muted mb-1">Channel</label>
          <select v-model="channelFilter" class="input w-full text-xs">
            <option value="ALL">Semua Channel</option>
            <option v-for="ch in CHANNEL_OPTIONS" :key="ch" :value="ch">{{ ch }}</option>
          </select>
        </div>
        <div>
          <label class="block text-[10px] font-bold uppercase theme-text-muted mb-1">Akun Ixiera</label>
          <select v-model="appStatusFilter" class="input w-full text-xs">
            <option value="ALL">Semua Lead</option>
            <option value="REGISTERED">Sudah Daftar Ixiera</option>
            <option value="MULTI_ACCOUNT">Multi-Account (>1 Akun)</option>
            <option value="UNREGISTERED">Belum Daftar</option>
          </select>
        </div>
      </div>
    </div>

    <!-- LOADING / DENIED / EMPTY -->
    <div v-if="loading" class="p-10 text-center text-sm theme-text-muted animate-pulse">
      Memuat daftar leads...
    </div>
    <div v-else-if="accessDenied" class="card p-8 text-center text-red-500 font-bold border-red-500 text-sm">
      Access Denied. Pastikan login dengan akun admin yang terdaftar di RLS Supabase.
    </div>
    <div v-else-if="filteredLeads.length === 0" class="card p-10 text-center text-sm theme-text-muted">
      Tidak ada lead yang sesuai dengan filter saat ini.
    </div>

    <!-- LEADS CARDS -->
    <div v-else class="space-y-3">
      <!-- ANTREAN SATSET (NEXT LEAD FOCUS BAR) -->
      <div v-if="nextQueueLead" class="card p-3.5 border border-[var(--accent)]/40 theme-bg-sec space-y-2.5">
        <div class="flex items-center justify-between gap-2">
          <div class="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-amber-400">
            <Zap class="w-3.5 h-3.5" />
            <span>Antrean Berikutnya ({{ queueLeads.length }} tersisa)</span>
          </div>
          <div class="flex items-center gap-2">
            <button
              v-if="skippedQueueIds.length > 0"
              type="button"
              @click="skippedQueueIds = []"
              class="text-[11px] underline theme-text-muted hover:theme-text"
            >
              Reset ({{ skippedQueueIds.length }} dilewati)
            </button>
            <span class="text-[10px] font-bold px-2 py-0.5 rounded theme-bg border theme-border">
              {{ nextQueueLead.comm_status }}
            </span>
          </div>
        </div>

        <div class="flex items-center justify-between gap-2">
          <div class="min-w-0">
            <div class="font-bold text-sm truncate">@{{ nextQueueLead.threads_handle }}</div>
            <div class="text-[11px] theme-text-muted truncate">
              {{ nextQueueLead.outreach_channel || 'Cold DM' }}{{ nextQueueLead.niche ? ` • ${nextQueueLead.niche}` : '' }}
            </div>
          </div>

          <div class="flex items-center gap-1.5 shrink-0">
            <button
              type="button"
              @click="skipQueueLead(nextQueueLead.id)"
              class="btn btn-secondary btn-sm px-2.5 py-2 flex items-center gap-1 text-xs"
              title="Lewati sementara"
            >
              <SkipForward class="w-3.5 h-3.5" />
              <span>Lewati</span>
            </button>
            <button
              type="button"
              @click="processQueueLead(nextQueueLead)"
              :disabled="outreachingId === nextQueueLead.id"
              class="btn btn-primary btn-sm px-3 py-2 flex items-center gap-1.5 text-xs font-bold"
            >
              <Zap class="w-3.5 h-3.5" />
              <span>{{ outreachingId === nextQueueLead.id ? '...' : 'Salin & Buka' }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- BATCH FILTER ACTION BAR -->
      <div class="card p-2.5 space-y-2">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center gap-1.5">
            <span class="text-xs font-bold theme-text-muted mr-1">{{ filteredLeads.length }} tampil</span>
            <button
              type="button"
              @click="copyFilteredHandles"
              class="btn btn-secondary btn-sm px-2.5 py-1.5 flex items-center gap-1 text-xs font-bold"
            >
              <Copy class="w-3.5 h-3.5" />
              <span>Salin @</span>
            </button>
            <button
              type="button"
              @click="deleteFilteredLeads"
              :disabled="batchDeleting || filteredLeads.length === 0"
              class="btn btn-sm px-2.5 py-1.5 flex items-center gap-1 text-xs font-bold bg-red-500/15 text-red-400 border border-red-500/30 hover:bg-red-500 hover:text-white transition"
            >
              <Trash2 class="w-3.5 h-3.5" />
              <span>{{ batchDeleting ? 'Menghapus...' : `Hapus (${filteredLeads.length})` }}</span>
            </button>
          </div>

          <div class="flex items-center gap-1.5">
            <select v-model="batchTargetStatus" class="input text-xs font-bold py-1.5 px-2">
              <option v-for="cs in COMM_STATUS_OPTIONS" :key="cs" :value="cs">{{ cs }}</option>
            </select>
            <button
              type="button"
              @click="applyBatchStatusToFiltered"
              :disabled="batchUpdating || filteredLeads.length === 0"
              class="btn btn-primary btn-sm px-2.5 py-1.5 text-xs font-bold shrink-0"
            >
              {{ batchUpdating ? '...' : 'Set Status' }}
            </button>
          </div>
        </div>

        <div class="flex items-center justify-between gap-2 pt-2 border-t theme-border">
          <span class="text-[11px] theme-text-muted">Pindah platform hasil filter:</span>
          <div class="flex items-center gap-1.5">
            <select v-model="batchTargetPlatform" class="input text-xs font-bold py-1 px-2">
              <option v-for="pl in PLATFORMS" :key="pl.key" :value="pl.key">{{ pl.label }}</option>
            </select>
            <button
              type="button"
              @click="applyBatchPlatformToFiltered"
              :disabled="batchUpdating || filteredLeads.length === 0"
              class="btn btn-secondary btn-sm px-2.5 py-1 text-xs font-bold shrink-0"
            >
              {{ batchUpdating ? '...' : 'Pindah Platform' }}
            </button>
          </div>
        </div>
      </div>
      <div
        v-for="lead in filteredLeads"
        :key="lead.id"
        class="card p-4 space-y-3"
      >
        <!-- CARD HEADER -->
        <div class="flex items-start justify-between gap-2">
          <div class="min-w-0 space-y-1">
            <div class="flex items-center gap-1.5 flex-wrap">
              <a
                :href="lead.threads_url"
                target="_blank"
                rel="noopener noreferrer"
                class="font-bold text-base hover:underline inline-flex items-center gap-1"
              >
                @{{ lead.threads_handle }}
                <ExternalLink class="w-3.5 h-3.5 theme-text-muted" />
              </a>

              <span
                class="text-[10px] font-bold px-1.5 py-0.5 rounded border"
                :class="getLeadPlatformConfig(lead).badgeClass"
              >
                {{ getLeadPlatformConfig(lead).label }}
              </span>

              <span class="text-[10px] font-bold px-2 py-0.5 rounded theme-bg-sec border theme-border">
                {{ lead.outreach_channel || 'Cold DM' }}
              </span>

              <span
                class="text-[10px] font-bold px-2 py-0.5 rounded"
                :class="getInterestBadgeClass(lead.interest_level)"
              >
                {{ lead.interest_level || 'Medium' }}
              </span>

              <span v-if="lead.niche" class="text-[10px] px-2 py-0.5 rounded theme-bg-sec theme-text-muted">
                {{ lead.niche }}
              </span>
            </div>

            <!-- IXIERA APP MULTI-ACCOUNT MATCH BADGE -->
            <div v-if="getIxieraUser(lead.threads_handle)" class="flex items-center gap-1.5 flex-wrap pt-0.5">
              <span
                class="text-[10px] font-bold px-2 py-0.5 rounded border"
                :class="getIxieraBadgeClass(getIxieraUser(lead.threads_handle)!)"
              >
                App: {{ formatIxieraPlan(getIxieraUser(lead.threads_handle)!.plan) }} ({{ getIxieraUser(lead.threads_handle)!.account_count }}/{{ getQuotaLimit(getIxieraUser(lead.threads_handle)!.plan, getIxieraUser(lead.threads_handle)!.role) }} akun)
              </span>

              <span
                v-if="getIxieraUser(lead.threads_handle)!.sibling_handles.length > 0"
                class="text-[10px] theme-text-muted"
              >
                Akun lain: {{ getIxieraUser(lead.threads_handle)!.sibling_handles.map(h => '@' + h).join(', ') }}
              </span>

              <button
                v-if="getSuggestedConversion(lead, getIxieraUser(lead.threads_handle)!)"
                type="button"
                @click="updateLeadField(lead, 'conversion_status', getSuggestedConversion(lead, getIxieraUser(lead.threads_handle)!)!)"
                class="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-500 text-white hover:opacity-90 transition"
              >
                Sync -> {{ getSuggestedConversion(lead, getIxieraUser(lead.threads_handle)!) }}
              </button>
            </div>

            <div class="flex flex-wrap items-center gap-2 text-[11px] theme-text-muted">
              <span>Update: {{ formatRelativeTime(lead.last_contacted_at) }}</span>
              <span v-if="lead.next_followup_at" :class="getFollowUpBadgeClass(lead)" class="font-bold px-1.5 py-0.5 rounded">
                {{ getFollowUpLabel(lead) }} • {{ formatDateTime(lead.next_followup_at) }}
              </span>
            </div>
          </div>

          <button
            @click="deleteLead(lead)"
            class="p-1.5 rounded-lg theme-text-muted hover:text-red-500 hover:theme-bg-sec transition-colors shrink-0"
            title="Hapus lead"
          >
            <Trash2 class="w-4 h-4" />
          </button>
        </div>

        <!-- CONTEXT (ONLY IF FILLED) -->
        <div v-if="lead.pain_point || lead.next_action" class="space-y-1.5 text-xs theme-bg-sec p-2.5 rounded-lg border theme-border">
          <div v-if="lead.pain_point">
            <span class="font-bold theme-text-muted">Pain:</span> {{ lead.pain_point }}
          </div>
          <div v-if="lead.next_action">
            <span class="font-bold theme-text-muted">Next:</span> {{ lead.next_action }}
          </div>
        </div>

        <!-- INLINE QUICK NOTE -->
        <input
          v-model="lead.notes"
          @blur="saveQuickNotes(lead)"
          @keyup.enter="($event.target as HTMLInputElement).blur()"
          type="text"
          placeholder="Tulis catatan singkat..."
          class="w-full text-xs theme-bg-sec border theme-border rounded-lg px-3 py-2 focus:outline-none focus:border-[var(--accent)]"
        />

        <!-- 1-TAP QUICK STATUS CHIPS -->
        <div class="flex items-center gap-1.5 flex-wrap">
          <button
            type="button"
            @click="updateLeadField(lead, 'comm_status', 'Replied')"
            class="px-2.5 py-1 rounded-lg text-[11px] font-bold border transition"
            :class="lead.comm_status === 'Replied'
              ? 'bg-emerald-500 text-white border-emerald-500'
              : 'border-emerald-500/30 bg-emerald-500/10 text-emerald-500 hover:bg-emerald-500/20'"
          >
            ✓ Replied
          </button>
          <button
            type="button"
            @click="updateLeadField(lead, 'comm_status', 'No Response')"
            class="px-2.5 py-1 rounded-lg text-[11px] font-bold border transition"
            :class="lead.comm_status === 'No Response'
              ? 'bg-amber-500 text-white border-amber-500'
              : 'border-amber-500/30 bg-amber-500/10 text-amber-500 hover:bg-amber-500/20'"
          >
            No Response
          </button>
          <button
            type="button"
            @click="quickSetFollowUp(lead, 3)"
            class="px-2.5 py-1 rounded-lg text-[11px] font-bold border theme-border theme-bg-sec theme-text-muted hover:theme-text transition"
          >
            +FU 3h
          </button>
        </div>

        <!-- DUAL STATUS SELECTORS -->
        <div class="grid grid-cols-2 gap-2">
          <div>
            <label class="block text-[10px] uppercase font-bold theme-text-muted mb-1">Komunikasi</label>
            <select
              :value="lead.comm_status"
              @change="updateLeadField(lead, 'comm_status', ($event.target as HTMLSelectElement).value)"
              class="input w-full text-xs font-bold py-2"
            >
              <option v-for="cs in COMM_STATUS_OPTIONS" :key="cs" :value="cs">{{ cs }}</option>
            </select>
          </div>
          <div>
            <label class="block text-[10px] uppercase font-bold theme-text-muted mb-1">Konversi</label>
            <select
              :value="lead.conversion_status"
              @change="updateLeadField(lead, 'conversion_status', ($event.target as HTMLSelectElement).value)"
              class="input w-full text-xs font-bold py-2"
            >
              <option v-for="cv in CONV_STATUS_OPTIONS" :key="cv" :value="cv">{{ cv }}</option>
            </select>
          </div>
        </div>

        <!-- CARD ACTIONS -->
        <div class="space-y-2 pt-2 border-t theme-border">
          <button
            type="button"
            @click="executeOneTapOutreach(lead)"
            :disabled="outreachingId === lead.id"
            class="btn btn-primary btn-sm w-full flex items-center justify-center gap-1.5 py-2.5 font-bold"
          >
            <Zap class="w-3.5 h-3.5" />
            <span>{{ outreachingId === lead.id ? 'Memproses...' : '1-Tap Outreach (Salin & Buka)' }}</span>
          </button>

          <div class="grid grid-cols-2 gap-2">
            <button
              @click="openHistoryModal(lead)"
              class="btn btn-secondary btn-sm flex items-center justify-center gap-1.5 py-2"
            >
              <History class="w-3.5 h-3.5" />
              <span>Riwayat ({{ interactionCounts[lead.id] || 0 }})</span>
            </button>

            <button
              @click="openEditLeadModal(lead)"
              class="btn btn-secondary btn-sm flex items-center justify-center gap-1.5 py-2"
            >
              <Edit3 class="w-3.5 h-3.5" />
              <span>Edit & Jadwal FU</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- MODAL CREATE / EDIT LEAD -->
    <Teleport to="body">
      <div v-if="showLeadModal" class="fixed inset-0 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4 bg-black/60 backdrop-blur-sm">
        <div class="card w-full sm:max-w-lg rounded-t-2xl sm:rounded-2xl p-5 space-y-4 theme-bg max-h-[92dvh] overflow-y-auto">
          <div class="flex items-center justify-between">
            <h3 class="text-base font-bold">
              {{ editingLead ? `Edit @${editingLead.threads_handle}` : 'Tambah Lead Baru' }}
            </h3>
            <button @click="closeLeadModal" class="p-1.5 theme-text-muted hover:theme-text">
              <X class="w-5 h-5" />
            </button>
          </div>

          <form @submit.prevent="saveLeadModal" class="space-y-3">
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div>
                <label class="block text-xs font-bold mb-1">Platform</label>
                <select
                  v-model="leadForm.platform"
                  @change="leadForm.outreach_channel = getPlatformConfig(leadForm.platform).defaultChannel"
                  class="input w-full text-sm font-bold"
                >
                  <option v-for="pl in PLATFORMS" :key="pl.key" :value="pl.key">{{ pl.label }}</option>
                </select>
              </div>
              <div class="sm:col-span-2">
                <label class="block text-xs font-bold mb-1">Link Profil atau @Username *</label>
                <input
                  v-model.trim="leadForm.urlOrHandle"
                  type="text"
                  placeholder="@username atau link profil sosmed..."
                  class="input w-full text-sm"
                  required
                />
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-bold mb-1">Outreach Channel</label>
                <select v-model="leadForm.outreach_channel" class="input w-full text-sm">
                  <option v-for="ch in CHANNEL_OPTIONS" :key="ch" :value="ch">{{ ch }}</option>
                </select>
              </div>
              <div>
                <label class="block text-xs font-bold mb-1">Interest Level</label>
                <select v-model="leadForm.interest_level" class="input w-full text-sm">
                  <option v-for="lvl in INTEREST_OPTIONS" :key="lvl" :value="lvl">{{ lvl }}</option>
                </select>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-bold mb-1">Status Komunikasi</label>
                <select v-model="leadForm.comm_status" class="input w-full text-sm">
                  <option v-for="cs in COMM_STATUS_OPTIONS" :key="cs" :value="cs">{{ cs }}</option>
                </select>
              </div>
              <div>
                <label class="block text-xs font-bold mb-1">Status Konversi</label>
                <select v-model="leadForm.conversion_status" class="input w-full text-sm">
                  <option v-for="cv in CONV_STATUS_OPTIONS" :key="cv" :value="cv">{{ cv }}</option>
                </select>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-bold mb-1">Jadwal Follow-up</label>
                <div class="flex gap-1.5">
                  <input v-model="leadForm.next_followup_local" type="datetime-local" class="input w-full text-xs" />
                  <button
                    v-if="leadForm.next_followup_local"
                    type="button"
                    @click="leadForm.next_followup_local = ''"
                    class="btn btn-secondary btn-sm px-2 text-xs"
                  >
                    Clear
                  </button>
                </div>
              </div>
              <div>
                <label class="block text-xs font-bold mb-1">Niche / Industry</label>
                <input v-model.trim="leadForm.niche" type="text" placeholder="Kreator, UMKM, Coach..." class="input w-full text-sm" />
              </div>
            </div>

            <div>
              <label class="block text-xs font-bold mb-1">Pain Point</label>
              <input v-model.trim="leadForm.pain_point" type="text" placeholder="Masalah utama yang mereka hadapi..." class="input w-full text-sm" />
            </div>

            <div>
              <label class="block text-xs font-bold mb-1">Next Action</label>
              <input v-model.trim="leadForm.next_action" type="text" placeholder="Langkah tindak lanjut berikutnya..." class="input w-full text-sm" />
            </div>

            <div>
              <label class="block text-xs font-bold mb-1">Catatan Lead</label>
              <textarea v-model="leadForm.notes" rows="2" class="input w-full text-sm"></textarea>
            </div>

            <div class="flex justify-end gap-2 pt-2">
              <button type="button" @click="closeLeadModal" class="btn btn-secondary btn-sm">Batal</button>
              <button type="submit" :disabled="saving" class="btn btn-primary btn-sm">
                {{ saving ? 'Menyimpan...' : 'Simpan' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </Teleport>

    <!-- MODAL INTERACTION HISTORY -->
    <Teleport to="body">
      <div v-if="historyLead" class="fixed inset-0 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4 bg-black/60 backdrop-blur-sm">
        <div class="card w-full sm:max-w-2xl rounded-t-2xl sm:rounded-2xl p-5 space-y-4 theme-bg max-h-[92dvh] flex flex-col">
          <div class="flex items-center justify-between shrink-0">
            <div>
              <h3 class="text-base font-bold">Riwayat: @{{ historyLead.threads_handle }}</h3>
              <p class="text-[11px] theme-text-muted">Log percakapan tersimpan kronologis tanpa menimpa catatan lama.</p>
            </div>
            <button @click="historyLead = null" class="p-1.5 theme-text-muted hover:theme-text">
              <X class="w-5 h-5" />
            </button>
          </div>

          <div class="flex-1 overflow-y-auto space-y-5 pr-1">
            <!-- LOG NEW INTERACTION FORM -->
            <form @submit.prevent="addInteraction" class="p-3.5 rounded-xl theme-bg-sec border theme-border space-y-3">
              <div class="text-xs font-bold uppercase tracking-wider">Catat Interaksi Baru</div>

              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                <div>
                  <label class="block text-[11px] font-bold theme-text-muted mb-1">Tanggal & Jam</label>
                  <input v-model="interactionForm.date_local" type="datetime-local" class="input w-full text-xs" required />
                </div>
                <div>
                  <label class="block text-[11px] font-bold theme-text-muted mb-1">Jenis Interaksi</label>
                  <select v-model="interactionForm.interaction_type" class="input w-full text-xs">
                    <option v-for="it in INTERACTION_TYPES" :key="it" :value="it">{{ it }}</option>
                  </select>
                </div>
              </div>

              <div>
                <label class="block text-[11px] font-bold theme-text-muted mb-1">Pesan yang Dikirim</label>
                <textarea v-model="interactionForm.message_sent" rows="2" placeholder="Pesan yang dikirim ke prospek..." class="input w-full text-xs"></textarea>
              </div>

              <div>
                <label class="block text-[11px] font-bold theme-text-muted mb-1">Respons Prospek</label>
                <textarea v-model="interactionForm.prospect_response" rows="2" placeholder="Balasan prospek (kosongkan jika belum dibalas)..." class="input w-full text-xs"></textarea>
              </div>

              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                <div>
                  <label class="block text-[11px] font-bold theme-text-muted mb-1">Hasil Percakapan</label>
                  <input v-model.trim="interactionForm.outcome_notes" type="text" placeholder="Kesimpulan obrolan..." class="input w-full text-xs" />
                </div>
                <div>
                  <label class="block text-[11px] font-bold theme-text-muted mb-1">Follow-up Berikutnya</label>
                  <input v-model="interactionForm.next_followup_local" type="datetime-local" class="input w-full text-xs" />
                </div>
              </div>

              <div class="flex justify-end">
                <button type="submit" :disabled="savingInteraction" class="btn btn-primary btn-sm flex items-center gap-1.5">
                  <Send class="w-3.5 h-3.5" />
                  {{ savingInteraction ? 'Menyimpan...' : 'Simpan Riwayat' }}
                </button>
              </div>
            </form>

            <!-- TIMELINE LIST -->
            <div class="space-y-2.5">
              <div class="text-xs font-bold uppercase tracking-wider theme-text-muted">
                Timeline ({{ interactions.length }})
              </div>

              <div v-if="loadingInteractions" class="py-6 text-center text-xs theme-text-muted animate-pulse">
                Memuat riwayat...
              </div>
              <div v-else-if="interactions.length === 0" class="py-6 text-center text-xs theme-text-muted border theme-border rounded-xl">
                Belum ada riwayat interaksi untuk lead ini.
              </div>

              <div
                v-else
                v-for="item in interactions"
                :key="item.id"
                class="p-3.5 rounded-xl border theme-border theme-bg space-y-2 text-xs"
              >
                <div class="flex items-center justify-between gap-2">
                  <div class="flex items-center gap-2">
                    <span class="font-bold px-2 py-0.5 rounded bg-[var(--accent)] text-[var(--accent-text)] text-[10px]">
                      {{ item.interaction_type }}
                    </span>
                    <span class="theme-text-muted text-[11px]">{{ formatDateTime(item.interaction_date) }}</span>
                  </div>
                  <button @click="deleteInteraction(item)" class="theme-text-muted hover:text-red-500 p-1">
                    <Trash2 class="w-3.5 h-3.5" />
                  </button>
                </div>

                <div v-if="item.message_sent" class="p-2.5 rounded theme-bg-sec whitespace-pre-line">
                  <span class="font-bold text-[10px] uppercase theme-text-muted block mb-0.5">Dikirim:</span>
                  {{ item.message_sent }}
                </div>

                <div v-if="item.prospect_response" class="p-2.5 rounded border theme-border whitespace-pre-line">
                  <span class="font-bold text-[10px] uppercase text-emerald-500 block mb-0.5">Respons Prospek:</span>
                  {{ item.prospect_response }}
                </div>

                <div v-if="item.outcome_notes">
                  <span class="font-bold theme-text-muted">Hasil:</span> {{ item.outcome_notes }}
                </div>

                <div v-if="item.next_followup_at" class="text-[11px] text-amber-500 font-bold">
                  Jadwal FU: {{ formatDateTime(item.next_followup_at) }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Teleport>

    <!-- MODAL BULK INPUT USERNAMES -->
    <Teleport to="body">
      <div v-if="showBulkModal" class="fixed inset-0 z-[100] flex items-end sm:items-center justify-center p-0 sm:p-4 bg-black/60 backdrop-blur-sm">
        <div class="card w-full sm:max-w-lg rounded-t-2xl sm:rounded-2xl p-5 space-y-4 theme-bg max-h-[92dvh] overflow-y-auto">
          <div class="flex items-center justify-between">
            <div>
              <h3 class="text-base font-bold">Bulk Input Username</h3>
                <p class="text-[11px] theme-text-muted">Pilih platform tujuan lalu tempel daftar @username atau link profil.</p>
            </div>
            <button type="button" @click="showBulkModal = false" class="p-1.5 theme-text-muted hover:theme-text">
              <X class="w-5 h-5" />
            </button>
          </div>

          <form @submit.prevent="submitBulkLeads" class="space-y-3">
            <div>
                <label class="block text-xs font-bold mb-1">Platform Tujuan *</label>
                <div class="grid grid-cols-3 sm:grid-cols-5 gap-1.5">
                  <button
                    v-for="pl in PLATFORMS"
                    :key="pl.key"
                    type="button"
                    @click="setBulkPlatform(pl.key)"
                    class="px-2.5 py-1.5 rounded-lg text-xs font-bold border text-center transition"
                    :class="bulkForm.platform === pl.key
                      ? 'bg-[var(--accent)] text-[var(--accent-text)] border-[var(--accent)]'
                      : 'theme-bg-sec theme-border theme-text-muted hover:theme-text'"
                  >
                    {{ pl.label }}
                  </button>
                </div>
              </div>

              <div>
              <div class="flex items-center justify-between mb-1">
                <label class="text-xs font-bold">Daftar Username / Link *</label>
                <span class="text-[11px] font-bold text-emerald-500">
                  {{ bulkParsed.total }} unik ({{ bulkParsed.newItems.length }} baru, {{ bulkParsed.existingItems.length }} sudah ada)
                </span>
              </div>
              <textarea
                v-model="bulkForm.rawText"
                rows="5"
                placeholder="@username1&#10;@username2&#10;https://www.threads.net/@username3&#10;atau pisahkan dengan koma / spasi..."
                class="input w-full text-xs font-mono"
                required
              ></textarea>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-bold mb-1">Set Status Komunikasi</label>
                <select v-model="bulkForm.comm_status" class="input w-full text-xs font-bold">
                  <option v-for="cs in COMM_STATUS_OPTIONS" :key="cs" :value="cs">{{ cs }}</option>
                </select>
              </div>
              <div>
                <label class="block text-xs font-bold mb-1">Outreach Channel</label>
                <select v-model="bulkForm.outreach_channel" class="input w-full text-xs">
                  <option v-for="ch in CHANNEL_OPTIONS" :key="ch" :value="ch">{{ ch }}</option>
                </select>
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-bold mb-1">Jadwal Follow-up</label>
                <select v-model.number="bulkForm.followupDays" class="input w-full text-xs">
                  <option :value="0">Tanpa Jadwal FU</option>
                  <option :value="2">+2 Hari dari sekarang</option>
                  <option :value="3">+3 Hari dari sekarang</option>
                  <option :value="5">+5 Hari dari sekarang</option>
                  <option :value="7">+7 Hari dari sekarang</option>
                </select>
              </div>
              <div>
                <label class="block text-xs font-bold mb-1">Niche / Tag Batch (Opsional)</label>
                <input v-model.trim="bulkForm.niche" type="text" placeholder="Contoh: Kreator, Batch Nov 28" class="input w-full text-xs" />
              </div>
            </div>

            <div>
              <label class="block text-xs font-bold mb-1">Catatan Batch (Opsional)</label>
              <input v-model.trim="bulkForm.notes" type="text" placeholder="Contoh: DM template A - belum dibalas 3 hari" class="input w-full text-xs" />
            </div>

            <label class="flex items-center gap-2 p-2.5 rounded-xl border theme-border theme-bg-sec cursor-pointer text-xs">
              <input v-model="bulkForm.updateExisting" type="checkbox" class="rounded" />
              <span>Update status & catatan jika username sudah ada di CRM ({{ bulkParsed.existingItems.length }} akun)</span>
            </label>

            <div class="flex justify-end gap-2 pt-2">
              <button type="button" @click="showBulkModal = false" class="btn btn-secondary btn-sm">Batal</button>
              <button type="submit" :disabled="savingBulk || bulkParsed.total === 0" class="btn btn-primary btn-sm px-4 font-bold">
                {{ savingBulk ? 'Memproses...' : `Proses ${bulkParsed.total} Username` }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { supabase } from '../../lib/supabase'
import { useNotify } from '../../composables/useNotify'
import {
  Plus, ExternalLink, Trash2, Search, RefreshCw,
  SlidersHorizontal, History, Edit3, X, Send, Zap, ListPlus,
  BarChart3, CheckCircle2, Copy, SkipForward
} from 'lucide-vue-next'

interface CrmLead {
  id: string
  threads_handle: string
  threads_url: string
  status?: string
  notes: string
  niche: string
  outreach_channel: string
  pain_point: string
  interest_level: string
  comm_status: string
  conversion_status: string
  last_contacted_at: string
  next_followup_at: string | null
  next_action: string
  created_at: string
}

interface CrmInteraction {
  id: string
  lead_id: string
  interaction_date: string
  interaction_type: string
  message_sent: string
  prospect_response: string
  outcome_notes: string
  next_followup_at: string | null
}

interface IxieraAccountMatch {
  user_id: string
  email: string
  username: string
  plan: string
  role: string
  credit_balance: number
  account_count: number
  sibling_handles: string[]
}

type PlatformKey = 'threads' | 'instagram' | 'x' | 'tiktok' | 'linkedin'

interface PlatformConfig {
  key: PlatformKey
  label: string
  defaultChannel: string
  badgeClass: string
  buildUrl: (handle: string) => string
}

const PLATFORMS: PlatformConfig[] = [
  {
    key: 'threads',
    label: 'Threads',
    defaultChannel: 'Threads DM',
    badgeClass: 'theme-bg-sec theme-border theme-text-muted',
    buildUrl: (h) => `https://www.threads.net/@${h}`,
  },
  {
    key: 'instagram',
    label: 'Instagram',
    defaultChannel: 'Instagram DM',
    badgeClass: 'bg-pink-500/15 text-pink-400 border-pink-500/30',
    buildUrl: (h) => `https://www.instagram.com/${h}/`,
  },
  {
    key: 'x',
    label: 'X / Twitter',
    defaultChannel: 'X DM',
    badgeClass: 'bg-sky-500/15 text-sky-400 border-sky-500/30',
    buildUrl: (h) => `https://x.com/${h}`,
  },
  {
    key: 'tiktok',
    label: 'TikTok',
    defaultChannel: 'TikTok DM',
    badgeClass: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
    buildUrl: (h) => `https://www.tiktok.com/@${h}`,
  },
  {
    key: 'linkedin',
    label: 'LinkedIn',
    defaultChannel: 'LinkedIn DM',
    badgeClass: 'bg-blue-500/15 text-blue-400 border-blue-500/30',
    buildUrl: (h) => `https://www.linkedin.com/in/${h}/`,
  },
]

const CHANNEL_OPTIONS = [
  'Threads DM',
  'Threads Comment',
  'Threads Reply',
  'Instagram DM',
  'Instagram Comment',
  'X DM',
  'TikTok DM',
  'LinkedIn DM',
  'Cold DM',
  'Contextual Comment',
  'Contextual Reply',
  'Inbound',
  'Referral',
  'Other',
]
const INTEREST_OPTIONS = ['Low', 'Medium', 'High']
const COMM_STATUS_OPTIONS = ['Not Contacted', 'Contacted', 'Replied', 'No Response', 'Not Interested', 'Follow-up Needed']
const CONV_STATUS_OPTIONS = ['Potential', 'Interested', 'Trial Started', 'Activated', 'Paid', 'Not Proceeding']
const INTERACTION_TYPES = ['DM', 'Comment', 'Reply', 'WhatsApp']

const FOLLOWUP_TABS = [
  { label: 'Semua', value: 'ALL' },
  { label: 'Overdue', value: 'OVERDUE' },
  { label: 'Hari Ini', value: 'TODAY' },
  { label: 'Upcoming', value: 'UPCOMING' },
  { label: 'Tanpa Jadwal', value: 'NONE' },
]

const ADMIN_API_BASE = 'https://threads-automation-r9so.onrender.com/api/v1/admin'

const { showToast } = useNotify()

interface CrmTemplateItem { id: string; name: string; category: string; content: string }
const leads = ref<CrmLead[]>([])
const templates = ref<CrmTemplateItem[]>([])
const selectedTemplateId = ref('')
const autoFollowUpDays = ref<number>(3)
const outreachingId = ref('')
const interactionCounts = ref<Record<string, number>>({})
const interactionLogs = ref<{ lead_id: string; outcome_notes: string | null }[]>([])
const ixieraAccountMap = ref<Record<string, IxieraAccountMatch>>({})
const loading = ref(true)
const saving = ref(false)
const accessDenied = ref(false)

const quickUrl = ref('')
const quickPlatform = ref<PlatformKey>('threads')
const quickChannel = ref('Threads DM')

const showFilters = ref(false)
const platformFilter = ref<'ALL' | PlatformKey>('ALL')
const followUpFilter = ref('ALL')
const commFilter = ref('ALL')
const convFilter = ref('ALL')
const channelFilter = ref('ALL')
const appStatusFilter = ref('ALL')
const searchQuery = ref('')

const showBulkModal = ref(false)
const savingBulk = ref(false)
const bulkForm = ref({
  platform: 'threads' as PlatformKey,
  rawText: '',
  comm_status: 'No Response',
  outreach_channel: 'Threads DM',
  interest_level: 'Medium',
  followupDays: 0,
  niche: '',
  notes: '',
  updateExisting: true,
})

const evalStats = computed(() => {
  const total = leads.value.length
  const contacted = leads.value.filter(l => l.comm_status !== 'Not Contacted').length
  const replied = leads.value.filter(l => l.comm_status === 'Replied').length
  const noResponse = leads.value.filter(l => l.comm_status === 'No Response').length
  const replyRate = contacted > 0 ? Math.round((replied / contacted) * 100) : 0
  const noResponseRate = contacted > 0 ? Math.round((noResponse / contacted) * 100) : 0
  const regRate = total > 0 ? Math.round((registeredLeadsCount.value / total) * 100) : 0
  return { contacted, replied, noResponse, replyRate, noResponseRate, regRate }
})

function getCommCount(status: string): number {
  return leads.value.filter(l => l.comm_status === status).length
}

function toggleQuickCommFilter(status: string) {
  commFilter.value = commFilter.value === status ? 'ALL' : status
}

const bulkParsed = computed(() => {
  const tokens = bulkForm.value.rawText
    .split(/[\s,;]+/)
    .map(t => t.trim())
    .filter(Boolean)
  const seen = new Set<string>()
  const newItems: { handle: string; url: string }[] = []
  const existingItems: CrmLead[] = []

  for (const tok of tokens) {
    const { handle, url } = parseThreadsInput(tok, bulkForm.value.platform)
    if (!handle || !/^[a-z0-9._-]+$/.test(handle) || seen.has(handle)) continue
    seen.add(handle)
    const found = leads.value.find(l => l.threads_handle === handle)
    if (found) {
      existingItems.push(found)
    } else {
      newItems.push({ handle, url })
    }
  }
  return { newItems, existingItems, total: newItems.length + existingItems.length }
})

function openBulkModal() {
  bulkForm.value.rawText = ''
  if (platformFilter.value !== 'ALL') {
    setBulkPlatform(platformFilter.value)
  }
  showBulkModal.value = true
}

async function submitBulkLeads() {
  if (bulkParsed.value.total === 0 || savingBulk.value) return
  savingBulk.value = true
  try {
    const nowIso = new Date().toISOString()
    const nextFuIso = bulkForm.value.followupDays > 0
      ? new Date(Date.now() + bulkForm.value.followupDays * 86400000).toISOString()
      : null
    let addedCount = 0
    let updatedCount = 0

    if (bulkParsed.value.newItems.length > 0) {
      const insertRows = bulkParsed.value.newItems.map(({ handle, url }) => {
        const matched = getIxieraUser(handle)
        const initialConv = matched
          ? (['starter', 'pro', 'business', 'agency', 'paid_credit', 'paid_byok'].includes(matched.plan)
              ? 'Paid'
              : matched.plan === 'trial'
              ? 'Trial Started'
              : 'Potential')
          : 'Potential'
        return {
          threads_handle: handle,
          threads_url: url,
          status: bulkForm.value.comm_status,
          comm_status: bulkForm.value.comm_status,
          conversion_status: initialConv,
          outreach_channel: bulkForm.value.outreach_channel,
          interest_level: bulkForm.value.interest_level,
          niche: bulkForm.value.niche,
          notes: bulkForm.value.notes,
          last_contacted_at: nowIso,
          next_followup_at: nextFuIso,
        }
      })

      const { data: inserted, error: insErr } = await supabase
        .from('crm_leads')
        .insert(insertRows)
        .select()
      if (insErr) throw insErr
      if (inserted && inserted.length > 0) {
        leads.value = [...(inserted as CrmLead[]), ...leads.value]
        addedCount = inserted.length
      }
    }

    if (bulkForm.value.updateExisting && bulkParsed.value.existingItems.length > 0) {
      const ids = bulkParsed.value.existingItems.map(l => l.id)
      const cfg = getPlatformConfig(bulkForm.value.platform)
      const updPayload: Record<string, any> = {
        comm_status: bulkForm.value.comm_status,
        status: bulkForm.value.comm_status,
        outreach_channel: bulkForm.value.outreach_channel,
        last_contacted_at: nowIso,
      }
      if (bulkForm.value.niche) updPayload.niche = bulkForm.value.niche
      if (bulkForm.value.notes) updPayload.notes = bulkForm.value.notes
      if (nextFuIso) updPayload.next_followup_at = nextFuIso

      const { data: updated, error: updErr } = await supabase
        .from('crm_leads')
        .update(updPayload)
        .in('id', ids)
        .select()
      if (updErr) throw updErr
      if (updated) {
        const updMap = new Map((updated as CrmLead[]).map(u => [u.id, u]))
        leads.value = leads.value.map(l => updMap.get(l.id) || l)
        updatedCount = updated.length
      }
    }

    showBulkModal.value = false
    bulkForm.value.rawText = ''
    showToast(
      `Bulk selesai: ${addedCount} baru, ${updatedCount} diupdate (${bulkForm.value.comm_status})`,
      'success'
    )
  } catch (err: any) {
    showToast('Gagal bulk input: ' + err.message, 'error')
  } finally {
    savingBulk.value = false
  }
}

async function quickSetFollowUp(lead: CrmLead, days: number) {
  const nextFuIso = new Date(Date.now() + days * 86400000).toISOString()
  const prev = lead.next_followup_at
  lead.next_followup_at = nextFuIso
  try {
    const { error } = await supabase
      .from('crm_leads')
      .update({ next_followup_at: nextFuIso })
      .eq('id', lead.id)
    if (error) throw error
    showToast(`FU @${lead.threads_handle} diset +${days} hari`, 'success')
  } catch (err: any) {
    lead.next_followup_at = prev
    showToast('Gagal set FU: ' + err.message, 'error')
  }
}

const showEvalBreakdown = ref(false)
const syncingConversions = ref(false)
const batchTargetStatus = ref('No Response')
const batchTargetPlatform = ref<PlatformKey>('instagram')
const batchUpdating = ref(false)
const batchDeleting = ref(false)
const skippedQueueIds = ref<string[]>([])

const pendingSyncLeads = computed(() => {
  const list: { lead: CrmLead; targetStatus: string }[] = []
  for (const lead of leads.value) {
    const match = getIxieraUser(lead.threads_handle)
    if (!match) continue
    const suggested = getSuggestedConversion(lead, match)
    if (suggested) list.push({ lead, targetStatus: suggested })
  }
  return list
})

async function syncAllConversions() {
  if (pendingSyncLeads.value.length === 0 || syncingConversions.value) return
  syncingConversions.value = true
  try {
    const nowIso = new Date().toISOString()
    const paidIds = pendingSyncLeads.value.filter(x => x.targetStatus === 'Paid').map(x => x.lead.id)
    const trialIds = pendingSyncLeads.value.filter(x => x.targetStatus === 'Trial Started').map(x => x.lead.id)

    const tasks: PromiseLike<any>[] = []
    if (paidIds.length > 0) {
      tasks.push(
        supabase
          .from('crm_leads')
          .update({ conversion_status: 'Paid', last_contacted_at: nowIso })
          .in('id', paidIds)
      )
    }
    if (trialIds.length > 0) {
      tasks.push(
        supabase
          .from('crm_leads')
          .update({ conversion_status: 'Trial Started', last_contacted_at: nowIso })
          .in('id', trialIds)
      )
    }

    const results = await Promise.all(tasks)
    for (const r of results) {
      if (r.error) throw r.error
    }

    const paidSet = new Set(paidIds)
    const trialSet = new Set(trialIds)
    for (const lead of leads.value) {
      if (paidSet.has(lead.id)) {
        lead.conversion_status = 'Paid'
        lead.last_contacted_at = nowIso
      } else if (trialSet.has(lead.id)) {
        lead.conversion_status = 'Trial Started'
        lead.last_contacted_at = nowIso
      }
    }
    showToast(`Sync ${paidIds.length + trialIds.length} status konversi selesai!`, 'success')
  } catch (err: any) {
    showToast('Gagal sync konversi: ' + err.message, 'error')
  } finally {
    syncingConversions.value = false
  }
}

const channelBreakdown = computed(() => {
  return CHANNEL_OPTIONS.map(ch => {
    const items = leads.value.filter(l => (l.outreach_channel || 'Cold DM') === ch)
    const contacted = items.filter(l => l.comm_status !== 'Not Contacted').length
    const replied = items.filter(l => l.comm_status === 'Replied').length
    const registered = items.filter(l => !!getIxieraUser(l.threads_handle)).length
    const replyRate = contacted > 0 ? Math.round((replied / contacted) * 100) : 0
    return { channel: ch, total: items.length, contacted, replied, registered, replyRate }
  }).filter(row => row.total > 0)
})

const templateBreakdown = computed(() => {
  const leadById = new Map(leads.value.map(l => [l.id, l]))
  const buckets = new Map<string, { key: string; name: string; leadIds: Set<string> }>()

  buckets.set('__default__', {
    key: '__default__',
    name: 'Default: Sapaan Kenalan',
    leadIds: new Set<string>(),
  })
  for (const tpl of templates.value) {
    buckets.set(tpl.name, {
      key: tpl.id,
      name: `[${tpl.category}] ${tpl.name}`,
      leadIds: new Set<string>(),
    })
  }

  for (const log of interactionLogs.value) {
    const note = (log.outcome_notes || '').trim()
    if (!note.startsWith('1-Tap Outreach')) continue
    if (note === '1-Tap Outreach') {
      buckets.get('__default__')?.leadIds.add(log.lead_id)
      continue
    }
    const m = note.match(/^1-Tap Outreach \((.+)\)$/)
    if (m && m[1]) {
      const tplName = m[1]
      if (!buckets.has(tplName)) {
        buckets.set(tplName, { key: tplName, name: tplName, leadIds: new Set<string>() })
      }
      buckets.get(tplName)!.leadIds.add(log.lead_id)
    }
  }

  return Array.from(buckets.values())
    .map(b => {
      const matchedLeads = Array.from(b.leadIds)
        .map(id => leadById.get(id))
        .filter((l): l is CrmLead => !!l)
      const used = matchedLeads.length
      const replied = matchedLeads.filter(l => l.comm_status === 'Replied').length
      const registered = matchedLeads.filter(l => !!getIxieraUser(l.threads_handle)).length
      const replyRate = used > 0 ? Math.round((replied / used) * 100) : 0
      return { key: b.key, name: b.name, used, replied, registered, replyRate }
    })
    .filter(r => r.used > 0 || r.key !== '__default__')
    .sort((a, b) => b.used - a.used || b.replyRate - a.replyRate)
})

const queueLeads = computed(() => {
  const skipped = new Set(skippedQueueIds.value)
  return filteredLeads.value.filter(l => !skipped.has(l.id))
})

const nextQueueLead = computed(() => queueLeads.value[0] || null)

function skipQueueLead(id: string) {
  if (!skippedQueueIds.value.includes(id)) {
    skippedQueueIds.value.push(id)
  }
}

async function processQueueLead(lead: CrmLead) {
  await executeOneTapOutreach(lead)
  skipQueueLead(lead.id)
}

async function copyFilteredHandles() {
  if (filteredLeads.value.length === 0) return
  const text = filteredLeads.value.map(l => `@${l.threads_handle}`).join('\n')
  await copyTextSafe(text)
  showToast(`${filteredLeads.value.length} @username disalin!`, 'success')
}

async function applyBatchStatusToFiltered() {
  const targets = filteredLeads.value
  if (targets.length === 0 || batchUpdating.value) return
  if (!confirm(`Ubah status komunikasi ${targets.length} lead hasil filter menjadi "${batchTargetStatus.value}"?`)) return

  batchUpdating.value = true
  try {
    const nowIso = new Date().toISOString()
    const ids = targets.map(l => l.id)
    const { error } = await supabase
      .from('crm_leads')
      .update({
        comm_status: batchTargetStatus.value,
        status: batchTargetStatus.value,
        last_contacted_at: nowIso,
      })
      .in('id', ids)
    if (error) throw error

    const idSet = new Set(ids)
    for (const lead of leads.value) {
      if (idSet.has(lead.id)) {
        lead.comm_status = batchTargetStatus.value
        lead.status = batchTargetStatus.value
        lead.last_contacted_at = nowIso
      }
    }
    showToast(`${ids.length} lead diubah -> ${batchTargetStatus.value}`, 'success')
  } catch (err: any) {
    showToast('Gagal batch update: ' + err.message, 'error')
  } finally {
    batchUpdating.value = false
  }
}

async function applyBatchPlatformToFiltered() {
  const targets = filteredLeads.value
  if (targets.length === 0 || batchUpdating.value) return
  const cfg = getPlatformConfig(batchTargetPlatform.value)
  if (!confirm(`Ubah ${targets.length} lead hasil filter ke platform "${cfg.label}" (${cfg.defaultChannel})?`)) return

  batchUpdating.value = true
  try {
    const nowIso = new Date().toISOString()
    const rows = targets.map(l => ({
      id: l.id,
      threads_handle: l.threads_handle,
      threads_url: cfg.buildUrl(l.threads_handle),
      outreach_channel: cfg.defaultChannel,
      last_contacted_at: nowIso,
    }))

    const { error } = await supabase
      .from('crm_leads')
      .upsert(rows, { onConflict: 'id' })
    if (error) throw error

    const map = new Map(rows.map(r => [r.id, r]))
    for (const lead of leads.value) {
      const u = map.get(lead.id)
      if (u) {
        lead.threads_url = u.threads_url
        lead.outreach_channel = u.outreach_channel
        lead.last_contacted_at = u.last_contacted_at
      }
    }
    showToast(`${targets.length} lead dipindah ke ${cfg.label}!`, 'success')
  } catch (err: any) {
    showToast('Gagal pindah platform: ' + err.message, 'error')
  } finally {
    batchUpdating.value = false
  }
}

async function deleteFilteredLeads() {
  const targets = filteredLeads.value
  if (targets.length === 0 || batchDeleting.value) return
  if (!confirm(`Hapus permanen ${targets.length} lead yang sedang tampil beserta seluruh riwayatnya?`)) return

  batchDeleting.value = true
  try {
    const ids = targets.map(l => l.id)
    const { error } = await supabase
      .from('crm_leads')
      .delete()
      .in('id', ids)
    if (error) throw error

    const idSet = new Set(ids)
    leads.value = leads.value.filter(l => !idSet.has(l.id))
    showToast(`${ids.length} lead berhasil dihapus`, 'success')
  } catch (err: any) {
    showToast('Gagal hapus massal: ' + err.message, 'error')
  } finally {
    batchDeleting.value = false
  }
}

const showLeadModal = ref(false)
const editingLead = ref<CrmLead | null>(null)
const leadForm = ref({
  platform: 'threads' as PlatformKey,
  urlOrHandle: '',
  outreach_channel: 'Threads DM',
  niche: '',
  pain_point: '',
  interest_level: 'Medium',
  comm_status: 'Contacted',
  conversion_status: 'Potential',
  next_followup_local: '',
  next_action: '',
  notes: '',
})

const historyLead = ref<CrmLead | null>(null)
const interactions = ref<CrmInteraction[]>([])
const loadingInteractions = ref(false)
const savingInteraction = ref(false)
const interactionForm = ref({
  date_local: '',
  interaction_type: 'DM',
  message_sent: '',
  prospect_response: '',
  outcome_notes: '',
  next_followup_local: '',
})

const activeFilterCount = computed(() => {
  let c = 0
  if (commFilter.value !== 'ALL') c++
  if (convFilter.value !== 'ALL') c++
  if (channelFilter.value !== 'ALL') c++
  if (appStatusFilter.value !== 'ALL') c++
  return c
})

function getQuotaLimit(plan: string, role = 'user'): number {
  if (role === 'admin') return 50
  if (plan === 'agency') return 50
  if (plan === 'business') return 20
  if (plan === 'pro') return 5
  if (plan === 'starter') return 2
  if (plan === 'paid_credit') return 10
  if (plan === 'paid_byok') return 3
  return 1
}

function formatIxieraPlan(plan: string): string {
  if (plan === 'agency') return 'Agency BYOK'
  if (plan === 'business') return 'Business'
  if (plan === 'pro') return 'Pro'
  if (plan === 'starter') return 'Starter'
  if (plan === 'paid_credit') return 'Pro Token'
  if (plan === 'paid_byok') return 'Pro BYOK'
  if (plan === 'trial') return 'Trial'
  return 'Free'
}

function getIxieraUser(handle: string): IxieraAccountMatch | null {
  if (!handle) return null
  return ixieraAccountMap.value[handle.toLowerCase()] || null
}

function getIxieraBadgeClass(match: IxieraAccountMatch): string {
  if (['starter', 'pro', 'business', 'agency', 'paid_credit', 'paid_byok'].includes(match.plan)) {
    return 'bg-emerald-500/15 text-emerald-500 border-emerald-500/30'
  }
  if (match.plan === 'trial') {
    return 'bg-blue-500/15 text-blue-400 border-blue-500/30'
  }
  return 'theme-bg-sec theme-text-muted theme-border'
}

function getSuggestedConversion(lead: CrmLead, match: IxieraAccountMatch): string | null {
  if (['starter', 'pro', 'business', 'agency', 'paid_credit', 'paid_byok'].includes(match.plan) && lead.conversion_status !== 'Paid') {
    return 'Paid'
  }
  if (match.plan === 'trial' && ['Potential', 'Interested'].includes(lead.conversion_status)) {
    return 'Trial Started'
  }
  return null
}

const registeredLeadsCount = computed(() =>
  leads.value.filter(l => !!getIxieraUser(l.threads_handle)).length
)

function toLocalDatetimeInput(iso: string | null | undefined): string {
  if (!iso) return ''
  const d = new Date(iso)
  if (isNaN(d.getTime())) return ''
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function fromLocalDatetimeInput(localStr: string): string | null {
  if (!localStr) return null
  const d = new Date(localStr)
  return isNaN(d.getTime()) ? null : d.toISOString()
}

function getPlatformConfig(key: PlatformKey): PlatformConfig {
  return PLATFORMS.find(p => p.key === key) || PLATFORMS[0]
}

function detectLeadPlatform(lead: Pick<CrmLead, 'threads_url' | 'outreach_channel'>): PlatformKey {
  const url = (lead.threads_url || '').toLowerCase()
  const ch = (lead.outreach_channel || '').toLowerCase()
  if (url.includes('instagram.com') || url.includes('ig.me') || ch.includes('instagram')) return 'instagram'
  if (url.includes('x.com') || url.includes('twitter.com') || ch.startsWith('x ') || ch === 'x dm') return 'x'
  if (url.includes('tiktok.com') || ch.includes('tiktok')) return 'tiktok'
  if (url.includes('linkedin.com') || ch.includes('linkedin')) return 'linkedin'
  return 'threads'
}

function getLeadPlatformConfig(lead: Pick<CrmLead, 'threads_url' | 'outreach_channel'>): PlatformConfig {
  return getPlatformConfig(detectLeadPlatform(lead))
}

function getPlatformCount(key: PlatformKey): number {
  return leads.value.filter(l => detectLeadPlatform(l) === key).length
}

function selectPlatformTab(key: PlatformKey) {
  platformFilter.value = platformFilter.value === key ? 'ALL' : key
  if (platformFilter.value !== 'ALL') {
    quickPlatform.value = platformFilter.value
    quickChannel.value = getPlatformConfig(platformFilter.value).defaultChannel
  }
}

function setBulkPlatform(key: PlatformKey) {
  bulkForm.value.platform = key
  bulkForm.value.outreach_channel = getPlatformConfig(key).defaultChannel
}

function parseThreadsInput(
  raw: string,
  preferredPlatform: PlatformKey = 'threads'
): { handle: string; url: string; platform: PlatformKey } {
  const cleaned = raw.trim()

  const threadsMatch = cleaned.match(/threads\.(?:net|com)\/@([a-zA-Z0-9._]+)/i)
  if (threadsMatch && threadsMatch[1]) {
    const handle = threadsMatch[1].toLowerCase()
    return { handle, url: `https://www.threads.net/@${handle}`, platform: 'threads' }
  }

  const igDmMatch = cleaned.match(/ig\.me\/m\/([a-zA-Z0-9._]+)/i)
  if (igDmMatch && igDmMatch[1]) {
    const handle = igDmMatch[1].toLowerCase()
    return { handle, url: `https://www.instagram.com/${handle}/`, platform: 'instagram' }
  }

  const igMatch = cleaned.match(/instagram\.com\/([a-zA-Z0-9._]+)/i)
  if (igMatch && igMatch[1] && !['p', 'reel', 'reels', 'stories', 'explore', 'direct'].includes(igMatch[1].toLowerCase())) {
    const handle = igMatch[1].toLowerCase()
    return { handle, url: `https://www.instagram.com/${handle}/`, platform: 'instagram' }
  }

  const xMatch = cleaned.match(/(?:x\.com|twitter\.com)\/([a-zA-Z0-9_]+)/i)
  if (xMatch && xMatch[1] && !['home', 'explore', 'search', 'messages', 'i', 'intent'].includes(xMatch[1].toLowerCase())) {
    const handle = xMatch[1].toLowerCase()
    return { handle, url: `https://x.com/${handle}`, platform: 'x' }
  }

  const ttMatch = cleaned.match(/tiktok\.com\/@([a-zA-Z0-9._]+)/i)
  if (ttMatch && ttMatch[1]) {
    const handle = ttMatch[1].toLowerCase()
    return { handle, url: `https://www.tiktok.com/@${handle}`, platform: 'tiktok' }
  }

  const liMatch = cleaned.match(/linkedin\.com\/in\/([a-zA-Z0-9._-]+)/i)
  if (liMatch && liMatch[1]) {
    const handle = liMatch[1].toLowerCase()
    return { handle, url: `https://www.linkedin.com/in/${handle}/`, platform: 'linkedin' }
  }

  const handle = cleaned.replace(/^@+/, '').split('/')[0].split('?')[0].toLowerCase()
  const cfg = getPlatformConfig(preferredPlatform)
  return {
    handle,
    url: cfg.buildUrl(handle),
    platform: cfg.key,
  }
}

function getFollowUpCategory(lead: CrmLead): 'OVERDUE' | 'TODAY' | 'UPCOMING' | 'NONE' {
  if (!lead.next_followup_at) return 'NONE'
  const fuTime = new Date(lead.next_followup_at).getTime()
  const now = new Date()
  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate(), 0, 0, 0).getTime()
  const endOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate(), 23, 59, 59, 999).getTime()

  if (fuTime < startOfToday) return 'OVERDUE'
  if (fuTime <= endOfToday) return 'TODAY'
  return 'UPCOMING'
}

const dueFollowUpCount = computed(() =>
  leads.value.filter(l => ['OVERDUE', 'TODAY'].includes(getFollowUpCategory(l))).length
)

function getFollowUpTabCount(tab: string): number {
  if (tab === 'ALL') return leads.value.length
  return leads.value.filter(l => getFollowUpCategory(l) === tab).length
}

function getFollowUpLabel(lead: CrmLead): string {
  const cat = getFollowUpCategory(lead)
  if (cat === 'OVERDUE') return 'OVERDUE'
  if (cat === 'TODAY') return 'HARI INI'
  return 'UPCOMING'
}

function getFollowUpBadgeClass(lead: CrmLead): string {
  const cat = getFollowUpCategory(lead)
  if (cat === 'OVERDUE') return 'bg-red-500/15 text-red-500'
  if (cat === 'TODAY') return 'bg-amber-500/15 text-amber-500'
  return 'bg-blue-500/15 text-blue-500'
}

function getInterestBadgeClass(level: string): string {
  if (level === 'High') return 'bg-emerald-500/15 text-emerald-500'
  if (level === 'Low') return 'bg-red-500/10 text-red-400'
  return 'bg-amber-500/15 text-amber-500'
}

const filteredLeads = computed(() => {
  return leads.value.filter(lead => {
    if (platformFilter.value !== 'ALL' && detectLeadPlatform(lead) !== platformFilter.value) return false
    if (followUpFilter.value !== 'ALL' && getFollowUpCategory(lead) !== followUpFilter.value) return false
    if (commFilter.value !== 'ALL' && lead.comm_status !== commFilter.value) return false
    if (convFilter.value !== 'ALL' && lead.conversion_status !== convFilter.value) return false
    if (channelFilter.value !== 'ALL' && (lead.outreach_channel || 'Cold DM') !== channelFilter.value) return false

    const matchedApp = getIxieraUser(lead.threads_handle)
    if (appStatusFilter.value === 'REGISTERED' && !matchedApp) return false
    if (appStatusFilter.value === 'MULTI_ACCOUNT' && (!matchedApp || matchedApp.account_count <= 1)) return false
    if (appStatusFilter.value === 'UNREGISTERED' && !!matchedApp) return false

    if (searchQuery.value) {
      const q = searchQuery.value.toLowerCase().replace(/^@/, '')
      const siblings = matchedApp ? matchedApp.sibling_handles.join(' ') : ''
      const haystack = [lead.threads_handle, lead.niche, lead.pain_point, lead.notes, lead.next_action, siblings]
        .filter(Boolean)
        .join(' ')
        .toLowerCase()
      if (!haystack.includes(q)) return false
    }
    return true
  })
})

function formatRelativeTime(iso: string) {
  if (!iso) return '-'
  const diffSec = Math.floor((Date.now() - new Date(iso).getTime()) / 1000)
  if (diffSec < 60) return 'Baru saja'
  const diffMin = Math.floor(diffSec / 60)
  if (diffMin < 60) return `${diffMin} mnt lalu`
  const diffHour = Math.floor(diffMin / 60)
  if (diffHour < 24) return `${diffHour} jam lalu`
  const diffDay = Math.floor(diffHour / 24)
  return `${diffDay} hari lalu`
}

function formatDateTime(iso: string | null) {
  if (!iso) return '-'
  return new Date(iso).toLocaleString('id-ID', {
    day: '2-digit',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  })
}

async function fetchIxieraAccountsMap() {
  try {
    const { data: { session } } = await supabase.auth.getSession()
    if (!session?.access_token) return
    const res = await fetch(`${ADMIN_API_BASE}/users`, {
      headers: { Authorization: `Bearer ${session.access_token}` },
    })
    if (!res.ok) return
    const payload = await res.json()
    if (!payload.success || !Array.isArray(payload.users)) return

    const byUserId: Record<string, string[]> = {}
    for (const u of payload.users) {
      const uname = (u.username || '').toLowerCase()
      if (!uname || uname === '-') continue
      if (!byUserId[u.user_id]) byUserId[u.user_id] = []
      byUserId[u.user_id].push(uname)
    }

    const map: Record<string, IxieraAccountMatch> = {}
    for (const u of payload.users) {
      const uname = (u.username || '').toLowerCase()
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
    ixieraAccountMap.value = map
  } catch (err) {
    console.warn('[CRM] Skip Ixiera user lookup:', err)
  }
}

async function fetchLeads() {
  loading.value = true
  accessDenied.value = false
  try {
    const [leadsRes, countsRes] = await Promise.all([
      supabase.from('crm_leads').select('*').order('last_contacted_at', { ascending: false }),
      supabase.from('crm_interactions').select('lead_id, outcome_notes'),
      fetchIxieraAccountsMap(),
    ])

    if (leadsRes.error) {
      if (leadsRes.error.code === '42501' || leadsRes.error.message.toLowerCase().includes('permission')) {
        accessDenied.value = true
        return
      }
      throw leadsRes.error
    }

    leads.value = (leadsRes.data || []) as CrmLead[]
    const logs = (countsRes.data || []) as { lead_id: string; outcome_notes: string | null }[]
    interactionLogs.value = logs
    const map: Record<string, number> = {}
    for (const row of logs) {
      map[row.lead_id] = (map[row.lead_id] || 0) + 1
    }
    interactionCounts.value = map
  } catch (err: any) {
    showToast('Gagal memuat CRM: ' + err.message, 'error')
  } finally {
    loading.value = false
  }
}

async function quickAddLead() {
  if (!quickUrl.value) return
  const { handle, url, platform } = parseThreadsInput(quickUrl.value, quickPlatform.value)
  const effectiveChannel =
    platform !== quickPlatform.value
      ? getPlatformConfig(platform).defaultChannel
      : quickChannel.value
  if (!handle) {
    showToast('Format link atau username tidak valid', 'error')
    return
  }

  const existing = leads.value.find(l => l.threads_handle === handle)
  if (existing) {
    showToast(`@${handle} sudah ada di CRM`, 'error')
    searchQuery.value = handle
    followUpFilter.value = 'ALL'
    return
  }

  saving.value = true
  try {
    const nowIso = new Date().toISOString()
    const matched = getIxieraUser(handle)
    const initialConv = matched
      ? (['starter', 'pro', 'business', 'agency', 'paid_credit', 'paid_byok'].includes(matched.plan) ? 'Paid' : matched.plan === 'trial' ? 'Trial Started' : 'Potential')
      : 'Potential'

    const { data, error } = await supabase
      .from('crm_leads')
      .insert({
        threads_handle: handle,
        threads_url: url,
        status: 'Contacted',
        outreach_channel: effectiveChannel,
        comm_status: 'Contacted',
        conversion_status: initialConv,
        interest_level: 'Medium',
        last_contacted_at: nowIso,
      })
      .select()
      .single()

    if (error) throw error
    if (data) leads.value.unshift(data as CrmLead)
    quickUrl.value = ''
    showToast(`@${handle} disimpan`, 'success')
  } catch (err: any) {
    showToast('Gagal menyimpan: ' + err.message, 'error')
  } finally {
    saving.value = false
  }
}

function openCreateLeadModal() {
  editingLead.value = null
  const defaultPl: PlatformKey = platformFilter.value !== 'ALL' ? platformFilter.value : 'threads'
  leadForm.value = {
    platform: defaultPl,
    urlOrHandle: '',
    outreach_channel: getPlatformConfig(defaultPl).defaultChannel,
    niche: '',
    pain_point: '',
    interest_level: 'Medium',
    comm_status: 'Contacted',
    conversion_status: 'Potential',
    next_followup_local: '',
    next_action: '',
    notes: '',
  }
  showLeadModal.value = true
}

function openEditLeadModal(lead: CrmLead) {
  editingLead.value = lead
  leadForm.value = {
    platform: detectLeadPlatform(lead),
    urlOrHandle: lead.threads_url || `@${lead.threads_handle}`,
    outreach_channel: lead.outreach_channel || 'Cold DM',
    niche: lead.niche || '',
    pain_point: lead.pain_point || '',
    interest_level: lead.interest_level || 'Medium',
    comm_status: lead.comm_status || 'Contacted',
    conversion_status: lead.conversion_status || 'Potential',
    next_followup_local: toLocalDatetimeInput(lead.next_followup_at),
    next_action: lead.next_action || '',
    notes: lead.notes || '',
  }
  showLeadModal.value = true
}

function closeLeadModal() {
  showLeadModal.value = false
  editingLead.value = null
}

async function saveLeadModal() {
  if (!leadForm.value.urlOrHandle) return
  const { handle, url } = parseThreadsInput(leadForm.value.urlOrHandle, leadForm.value.platform)
  if (!handle) {
    showToast('Format link atau username tidak valid', 'error')
    return
  }

  saving.value = true
  try {
    const payload = {
      threads_handle: handle,
      threads_url: url,
      outreach_channel: leadForm.value.outreach_channel,
      niche: leadForm.value.niche,
      pain_point: leadForm.value.pain_point,
      interest_level: leadForm.value.interest_level,
      comm_status: leadForm.value.comm_status,
      conversion_status: leadForm.value.conversion_status,
      status: leadForm.value.comm_status,
      next_followup_at: fromLocalDatetimeInput(leadForm.value.next_followup_local),
      next_action: leadForm.value.next_action,
      notes: leadForm.value.notes,
    }

    if (editingLead.value) {
      const { data, error } = await supabase
        .from('crm_leads')
        .update(payload)
        .eq('id', editingLead.value.id)
        .select()
        .single()

      if (error) throw error
      const idx = leads.value.findIndex(l => l.id === editingLead.value?.id)
      if (idx !== -1 && data) leads.value[idx] = data as CrmLead
      showToast('Lead diperbarui', 'success')
    } else {
      const existing = leads.value.find(l => l.threads_handle === handle)
      if (existing) {
        showToast(`@${handle} sudah ada di CRM`, 'error')
        saving.value = false
        return
      }
      const { data, error } = await supabase
        .from('crm_leads')
        .insert({ ...payload, last_contacted_at: new Date().toISOString() })
        .select()
        .single()

      if (error) throw error
      if (data) leads.value.unshift(data as CrmLead)
      showToast(`@${handle} ditambahkan`, 'success')
    }
    closeLeadModal()
  } catch (err: any) {
    showToast('Gagal menyimpan: ' + err.message, 'error')
  } finally {
    saving.value = false
  }
}

async function updateLeadField(lead: CrmLead, field: 'comm_status' | 'conversion_status', value: string) {
  const prev = lead[field]
  if (prev === value) return
  const nowIso = new Date().toISOString()
  lead[field] = value
  lead.last_contacted_at = nowIso

  try {
    const updatePayload: Record<string, any> = {
      [field]: value,
      last_contacted_at: nowIso,
    }
    if (field === 'comm_status') updatePayload.status = value

    const { error } = await supabase
      .from('crm_leads')
      .update(updatePayload)
      .eq('id', lead.id)

    if (error) throw error
    showToast(`@${lead.threads_handle} -> ${value}`, 'success')
  } catch (err: any) {
    lead[field] = prev
    showToast('Gagal update: ' + err.message, 'error')
  }
}

async function saveQuickNotes(lead: CrmLead) {
  try {
    const { error } = await supabase
      .from('crm_leads')
      .update({ notes: lead.notes })
      .eq('id', lead.id)
    if (error) throw error
  } catch (err: any) {
    showToast('Gagal simpan catatan: ' + err.message, 'error')
  }
}

async function deleteLead(lead: CrmLead) {
  if (!confirm(`Hapus @${lead.threads_handle} beserta seluruh riwayatnya?`)) return
  try {
    const { error } = await supabase.from('crm_leads').delete().eq('id', lead.id)
    if (error) throw error
    leads.value = leads.value.filter(l => l.id !== lead.id)
    showToast(`@${lead.threads_handle} dihapus`, 'success')
  } catch (err: any) {
    showToast('Gagal menghapus: ' + err.message, 'error')
  }
}

async function openHistoryModal(lead: CrmLead) {
  historyLead.value = lead
  interactions.value = []
  interactionForm.value = {
    date_local: toLocalDatetimeInput(new Date().toISOString()),
    interaction_type: 'DM',
    message_sent: '',
    prospect_response: '',
    outcome_notes: '',
    next_followup_local: toLocalDatetimeInput(lead.next_followup_at),
  }

  loadingInteractions.value = true
  try {
    const { data, error } = await supabase
      .from('crm_interactions')
      .select('*')
      .eq('lead_id', lead.id)
      .order('interaction_date', { ascending: false })

    if (error) throw error
    interactions.value = (data || []) as CrmInteraction[]
    interactionCounts.value[lead.id] = interactions.value.length
  } catch (err: any) {
    showToast('Gagal memuat riwayat: ' + err.message, 'error')
  } finally {
    loadingInteractions.value = false
  }
}

async function addInteraction() {
  if (!historyLead.value) return
  savingInteraction.value = true
  try {
    const lead = historyLead.value
    const interactionIso = fromLocalDatetimeInput(interactionForm.value.date_local) || new Date().toISOString()
    const nextFuIso = fromLocalDatetimeInput(interactionForm.value.next_followup_local)

    const { data, error } = await supabase
      .from('crm_interactions')
      .insert({
        lead_id: lead.id,
        interaction_date: interactionIso,
        interaction_type: interactionForm.value.interaction_type,
        message_sent: interactionForm.value.message_sent.trim(),
        prospect_response: interactionForm.value.prospect_response.trim(),
        outcome_notes: interactionForm.value.outcome_notes,
        next_followup_at: nextFuIso,
      })
      .select()
      .single()

    if (error) throw error
    if (data) {
      interactions.value.unshift(data as CrmInteraction)
      interactionCounts.value[lead.id] = interactions.value.length
    }

    const autoComm = interactionForm.value.prospect_response.trim()
      ? 'Replied'
      : lead.comm_status === 'Not Contacted'
      ? 'Contacted'
      : lead.comm_status

    const leadUpdate: Record<string, any> = {
      last_contacted_at: interactionIso,
      comm_status: autoComm,
      status: autoComm,
    }
    if (nextFuIso !== null || interactionForm.value.next_followup_local === '') {
      leadUpdate.next_followup_at = nextFuIso
    }

    const { data: updatedLead } = await supabase
      .from('crm_leads')
      .update(leadUpdate)
      .eq('id', lead.id)
      .select()
      .single()

    if (updatedLead) {
      const idx = leads.value.findIndex(l => l.id === lead.id)
      if (idx !== -1) leads.value[idx] = updatedLead as CrmLead
      historyLead.value = updatedLead as CrmLead
    }

    interactionForm.value.message_sent = ''
    interactionForm.value.prospect_response = ''
    interactionForm.value.outcome_notes = ''
    showToast('Riwayat tersimpan', 'success')
  } catch (err: any) {
    showToast('Gagal menyimpan riwayat: ' + err.message, 'error')
  } finally {
    savingInteraction.value = false
  }
}

async function deleteInteraction(item: CrmInteraction) {
  if (!confirm('Hapus catatan interaksi ini?')) return
  try {
    const { error } = await supabase.from('crm_interactions').delete().eq('id', item.id)
    if (error) throw error
    interactions.value = interactions.value.filter(i => i.id !== item.id)
    if (historyLead.value) {
      interactionCounts.value[historyLead.value.id] = interactions.value.length
    }
    showToast('Log dihapus', 'success')
  } catch (err: any) {
    showToast('Gagal menghapus log: ' + err.message, 'error')
  }
}

onMounted(fetchLeads)

async function loadOutreachTemplates() {
  try {
    const { data, error } = await supabase
      .from('crm_templates')
      .select('id, name, category, content')
      .order('created_at', { ascending: false })
    if (!error && data) {
      templates.value = data as CrmTemplateItem[]
      if (templates.value.length > 0 && !selectedTemplateId.value) {
        selectedTemplateId.value = templates.value[0].id
      }
    }
  } catch {
    // fallback ke default template
  }
}

async function copyTextSafe(text: string) {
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
}

async function executeOneTapOutreach(lead: CrmLead) {
  if (outreachingId.value) return
  outreachingId.value = lead.id
  const tpl = templates.value.find(t => t.id === selectedTemplateId.value)
  const plCfg = getLeadPlatformConfig(lead)
  const rawTemplate = tpl?.content || `Halo @username, salam kenal! Lihat konten kamu di ${plCfg.label} relevan banget sama kreator/bisnis yang lagi bangun audiens konsisten.`
  const handle = lead.threads_handle.replace(/^@/, '')
  const personalizedMsg = rawTemplate
    .replace(/\{\{\s*username\s*\}\}/gi, `@${handle}`)
    .replace(/\{\s*username\s*\}/gi, `@${handle}`)
    .replace(/\[\s*username\s*\]/gi, `@${handle}`)
    .replace(/@username\b/gi, `@${handle}`)

  await copyTextSafe(personalizedMsg)
  window.open(lead.threads_url || plCfg.buildUrl(handle), '_blank', 'noopener,noreferrer')

  try {
    const now = new Date()
    const nowIso = now.toISOString()
    const nextFuIso = autoFollowUpDays.value > 0
      ? new Date(now.getTime() + autoFollowUpDays.value * 86400000).toISOString()
      : lead.next_followup_at
    const ch = (lead.outreach_channel || '').toLowerCase()
    const interactionType = ch.includes('comment') ? 'Comment' : ch.includes('reply') ? 'Reply' : 'DM'

    await Promise.all([
      supabase.from('crm_interactions').insert({
        lead_id: lead.id,
        interaction_date: nowIso,
        interaction_type: interactionType,
        message_sent: personalizedMsg,
        prospect_response: '',
        outcome_notes: tpl ? `1-Tap Outreach (${tpl.name})` : '1-Tap Outreach',
        next_followup_at: nextFuIso,
      }),
      supabase.from('crm_leads').update({
        comm_status: 'Contacted',
        status: 'Contacted',
        last_contacted_at: nowIso,
        next_followup_at: nextFuIso,
      }).eq('id', lead.id),
    ])

    lead.comm_status = 'Contacted'
    lead.last_contacted_at = nowIso
    lead.next_followup_at = nextFuIso
    interactionCounts.value[lead.id] = (interactionCounts.value[lead.id] || 0) + 1
    interactionLogs.value.push({
      lead_id: lead.id,
      outcome_notes: tpl ? `1-Tap Outreach (${tpl.name})` : '1-Tap Outreach',
    })
    showToast(`Pesan @${handle} tersalin${autoFollowUpDays.value > 0 ? ` & FU +${autoFollowUpDays.value}h` : ''}!`, 'success')
  } catch (err: any) {
    showToast('Pesan tersalin, gagal update log: ' + err.message, 'error')
  } finally {
    outreachingId.value = ''
  }
}

onMounted(() => {
  loadOutreachTemplates()
})

</script>
