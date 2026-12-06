<template>
  <div class="space-y-5">
    <!-- HEADER -->
    <div class="flex items-center justify-between gap-3">
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-xl md:text-2xl font-bold tracking-tight">Pipeline Leads</h1>
          <span
            v-if="platformFilter !== 'ALL'"
            class="text-[11px] font-bold px-2 py-0.5 rounded-full bg-[var(--accent)] text-[var(--accent-text)]"
          >
            {{ getPlatformConfig(platformFilter).label }}
          </span>
        </div>
        <p class="text-xs theme-text-muted mt-0.5">
          {{ scopedLeads.length }} leads • <span class="text-amber-500 font-bold">{{ dueFollowUpCount }} perlu follow-up</span> • <span class="text-emerald-500 font-bold">{{ registeredLeadsCount }} terdaftar Ixiera</span>
        </p>
      </div>

      <div class="flex items-center gap-1.5 shrink-0">
        <button
          type="button"
          @click="fetchLeads"
          :disabled="loading"
          class="p-2 rounded-lg border theme-border theme-bg theme-text-muted hover:theme-text"
          title="Refresh data"
        >
          <RefreshCw class="w-4 h-4" :class="{ 'animate-spin': loading }" />
        </button>

        <button
          type="button"
          @click="showBulkModal = true"
          class="btn btn-secondary btn-sm flex items-center gap-1.5 px-3 py-2 font-bold"
        >
          <ListPlus class="w-4 h-4" />
          <span>Bulk</span>
        </button>

        <button
          type="button"
          @click="openCreateLeadModal"
          class="btn btn-primary btn-sm flex items-center gap-1.5 px-3 py-2"
        >
          <Plus class="w-4 h-4" />
          <span>Baru</span>
        </button>
      </div>
    </div>

    <!-- EVALUATION SCORECARD -->
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-2">
      <button
        type="button"
        @click="commFilter = commFilter === 'Contacted' ? 'ALL' : 'Contacted'"
        class="card p-2.5 text-left transition border"
        :class="commFilter === 'Contacted' ? 'border-[var(--accent)]' : 'theme-border'"
      >
        <div class="text-[10px] font-bold uppercase theme-text-muted">Contacted</div>
        <div class="text-base font-black mt-0.5">{{ evalStats.contacted }} <span class="text-[11px] font-normal theme-text-muted">/ {{ scopedLeads.length }}</span></div>
      </button>

      <button
        type="button"
        @click="commFilter = commFilter === 'Replied' ? 'ALL' : 'Replied'"
        class="card p-2.5 text-left transition border"
        :class="commFilter === 'Replied' ? 'border-emerald-500' : 'theme-border'"
      >
        <div class="text-[10px] font-bold uppercase text-emerald-500">Replied</div>
        <div class="text-base font-black mt-0.5 text-emerald-500">{{ evalStats.replied }} <span class="text-[11px] font-bold">({{ evalStats.replyRate }}%)</span></div>
      </button>

      <button
        type="button"
        @click="commFilter = commFilter === 'No Response' ? 'ALL' : 'No Response'"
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

    <!-- EVAL & SYNC KONVERSI -->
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
        <span>{{ syncingConversions ? 'Menyinkronkan...' : `Sync ${pendingSyncLeads.length} Konversi` }}</span>
      </button>
    </div>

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

    <!-- QUICK PASTE BAR -->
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
        <span class="text-[11px] theme-text-muted">Salin pesan, log & buka profil</span>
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

    <!-- FOLLOW-UP PILLS, STATUS & SEARCH -->
    <div class="space-y-2.5">
      <div class="flex gap-1.5 overflow-x-auto pb-1">
        <button
          v-for="tab in FOLLOWUP_TABS"
          :key="tab.value"
          type="button"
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

      <div class="flex gap-1.5 overflow-x-auto pb-1">
        <button
          type="button"
          @click="commFilter = 'ALL'"
          class="px-2.5 py-1 rounded-full text-[11px] font-bold whitespace-nowrap border transition-colors"
          :class="commFilter === 'ALL'
            ? 'bg-zinc-200 text-zinc-900 border-zinc-200 dark:bg-zinc-100 dark:text-zinc-900'
            : 'theme-bg theme-border theme-text-muted hover:theme-text'"
        >
          Status: Semua ({{ scopedLeads.length }})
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

    <!-- CONTENT STATES -->
    <div v-if="loading" class="p-10 text-center text-sm theme-text-muted animate-pulse">Memuat daftar leads...</div>
    <div v-else-if="accessDenied" class="card p-8 text-center text-red-500 font-bold border-red-500 text-sm">
      Access Denied. Pastikan login dengan akun admin yang terdaftar di RLS Supabase.
    </div>
    <div v-else-if="filteredLeads.length === 0" class="card p-10 text-center text-sm theme-text-muted">
      Tidak ada lead yang sesuai dengan filter saat ini.
    </div>

    <!-- LEADS LIST -->
    <div v-else class="space-y-3">
      <!-- ANTREAN SATSET -->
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
              {{ getLeadPlatformConfig(nextQueueLead).label }} • {{ nextQueueLead.outreach_channel || 'Cold DM' }}{{ nextQueueLead.niche ? ` • ${nextQueueLead.niche}` : '' }}
            </div>
          </div>
          <div class="flex items-center gap-1.5 shrink-0">
            <button
              type="button"
              @click="skipQueueLead(nextQueueLead.id)"
              class="btn btn-secondary btn-sm px-2.5 py-2 flex items-center gap-1 text-xs"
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

      <!-- MULTI-SELECT & BATCH ACTION BAR -->
      <div class="card p-2.5 space-y-2">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center gap-1.5 flex-wrap">
            <label class="inline-flex items-center gap-1.5 text-xs font-bold cursor-pointer select-none px-2.5 py-1.5 rounded-lg border theme-border theme-bg-sec">
              <input
                type="checkbox"
                :checked="isAllFilteredSelected"
                @change="toggleSelectAllFiltered"
                class="rounded"
              />
              <span>Pilih Semua ({{ filteredLeads.length }})</span>
            </label>

            <button
              type="button"
              @click="copyTargetHandles"
              class="btn btn-secondary btn-sm px-2.5 py-1.5 flex items-center gap-1 text-xs font-bold"
            >
              <Copy class="w-3.5 h-3.5" />
              <span>Salin @ ({{ activeTargetLeads.length }})</span>
            </button>

            <button
              type="button"
              @click="deleteTargetLeads"
              :disabled="batchDeleting || activeTargetLeads.length === 0"
              class="btn btn-sm px-2.5 py-1.5 flex items-center gap-1 text-xs font-bold bg-red-500/15 text-red-400 border border-red-500/30 hover:bg-red-500 hover:text-white transition"
            >
              <Trash2 class="w-3.5 h-3.5" />
              <span>{{ batchDeleting ? 'Menghapus...' : `Hapus (${activeTargetLeads.length})` }}</span>
            </button>
          </div>

          <div class="flex items-center gap-1.5">
            <select v-model="batchTargetStatus" class="input text-xs font-bold py-1.5 px-2">
              <option v-for="cs in COMM_STATUS_OPTIONS" :key="cs" :value="cs">{{ cs }}</option>
            </select>
            <button
              type="button"
              @click="applyBatchStatusToTargets"
              :disabled="batchUpdating || activeTargetLeads.length === 0"
              class="btn btn-primary btn-sm px-2.5 py-1.5 text-xs font-bold shrink-0"
            >
              {{ batchUpdating ? '...' : 'Set Status' }}
            </button>
          </div>
        </div>

        <div class="flex items-center justify-between gap-2 pt-2 border-t theme-border">
          <span class="text-[11px] theme-text-muted">
            {{ selectedLeadIds.length > 0 ? `${selectedLeadIds.length} lead dicentang` : 'Pindah platform hasil filter:' }}
          </span>
          <div class="flex items-center gap-1.5">
            <select v-model="batchTargetPlatform" class="input text-xs font-bold py-1.5 px-2.5 min-w-[130px]">
              <option v-for="pl in PLATFORMS" :key="pl.key" :value="pl.key">{{ pl.label }}</option>
            </select>
            <button
              type="button"
              @click="applyBatchPlatformToTargets"
              :disabled="batchUpdating || activeTargetLeads.length === 0"
              class="btn btn-secondary btn-sm px-2.5 py-1 text-xs font-bold shrink-0"
            >
              {{ batchUpdating ? '...' : 'Pindah Platform' }}
            </button>
          </div>
        </div>
      </div>

      <!-- CARDS -->
      <CrmLeadCard
        v-for="lead in visibleLeads"
        :key="lead.id"
        :lead="lead"
        :selected="selectedLeadIds.includes(lead.id)"
        :ixiera-user="ixieraAccountMap[lead.threads_handle.toLowerCase()] || null"
        :interaction-count="interactionCounts[lead.id] || 0"
        :outreaching="outreachingId === lead.id"
        @toggle-select="toggleLeadSelection"
        @delete="deleteLead"
        @save-notes="saveQuickNotes"
        @update-field="updateLeadField"
        @quick-fu="quickSetFollowUp"
        @outreach="executeOneTapOutreach"
        @open-history="openHistoryModal"
        @open-edit="openEditLeadModal"
      />

      <div v-if="filteredLeads.length > 0" class="flex flex-wrap items-center justify-between gap-2 pt-2 pb-6 text-xs theme-text-muted">
        <span>Menampilkan <b>{{ visibleLeads.length }}</b> dari <b>{{ filteredLeads.length }}</b> lead (query & tampil max 5)</span>
        <div class="flex items-center gap-2">
          <button
            v-if="displayLimit > MAX_VISIBLE_CARDS"
            type="button"
            @click="resetVisibleLimit"
            class="btn btn-secondary btn-sm px-2.5 py-1 text-xs"
          >
            Ringkas (5)
          </button>
          <button
            v-if="remainingHiddenCount > 0"
            type="button"
            @click="loadMoreCards"
            class="btn btn-secondary btn-sm px-3 py-1 text-xs font-bold"
          >
            Muat +5 lagi ({{ remainingHiddenCount }} sisa)
          </button>
        </div>
      </div>
    </div>

    <!-- STICKY THUMB BAR (Jangkauan jempol HP untuk lead teratas) -->
    <div
      v-if="visibleLeads.length > 0"
      class="sticky-thumb-bar sticky bottom-2 z-30 card p-2.5 shadow-2xl border theme-border backdrop-blur-md flex flex-wrap items-center justify-between gap-2"
    >
      <div class="min-w-0 flex items-center gap-2">
        <span class="text-[10px] font-bold uppercase px-1.5 py-0.5 rounded bg-[var(--accent)] text-[var(--accent-text)]">
          #1
        </span>
        <span class="text-xs font-bold truncate">@{{ visibleLeads[0].threads_handle }}</span>
        <button
          type="button"
          @click="autoRotateTemplates = !autoRotateTemplates"
          class="text-[10px] px-1.5 py-0.5 rounded border theme-border theme-text-muted"
          title="Auto-rotasi template anti-spam"
        >
          Rotasi: {{ autoRotateTemplates ? 'ON' : 'OFF' }}
        </button>
      </div>
      <div class="flex items-center gap-1.5 ml-auto">
        <button
          type="button"
          @click="processQueueLead(visibleLeads[0])"
          :disabled="outreachingId === visibleLeads[0].id"
          class="btn btn-primary btn-sm px-2.5 py-1.5 text-xs font-bold flex items-center gap-1"
        >
          <Zap class="w-3.5 h-3.5" />
          <span>Salin & Buka</span>
        </button>
        <button
          type="button"
          @click="updateLeadField(visibleLeads[0], 'comm_status', 'Contacted')"
          class="btn btn-secondary btn-sm px-2 py-1.5 text-xs font-bold"
          title="Tandai sudah terkirim"
        >
          Sent
        </button>
        <button
          type="button"
          @click="quickPasteReply(visibleLeads[0])"
          class="btn btn-secondary btn-sm px-2 py-1.5 text-xs font-bold text-emerald-500"
          title="Tempel balasan dari clipboard & tandai Replied"
        >
          Tempel Reply
        </button>
        <button
          type="button"
          @click="skipQueueLead(visibleLeads[0].id)"
          class="btn btn-secondary btn-sm px-2 py-1.5 text-xs"
          title="Lewati lead ini"
        >
          <SkipForward class="w-3.5 h-3.5" />
        </button>
      </div>
    </div>

    <!-- MODALS -->
    <CrmLeadModal
      :open="showLeadModal"
      :editing-lead="editingLead"
      :default-platform="activeDefaultPlatform"
      :saving="saving"
      @close="showLeadModal = false"
      @submit="handleSaveLeadModal"
    />

    <CrmHistoryModal
      :lead="historyLead"
      :interactions="interactions"
      :loading="loadingInteractions"
      :saving="savingInteraction"
      @close="historyLead = null"
      @add="handleAddInteraction"
      @delete-item="deleteInteraction"
    />

    <CrmBulkModal
      :open="showBulkModal"
      :default-platform="activeDefaultPlatform"
      :existing-leads="leads"
      :saving="savingBulk"
      @close="showBulkModal = false"
      @submit="handleBulkSubmit"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { supabase } from '../../lib/supabase'
import { useNotify } from '../../composables/useNotify'
import {
  Plus, Trash2, Search, RefreshCw, SlidersHorizontal,
  Zap, ListPlus, BarChart3, CheckCircle2, Copy, SkipForward
} from 'lucide-vue-next'
import {
  type PlatformKey,
  type CrmLead,
  type CrmInteraction,
  type IxieraAccountMatch,
  type CrmTemplateItem,
  PLATFORMS,
  CHANNEL_OPTIONS,
  COMM_STATUS_OPTIONS,
  CONV_STATUS_OPTIONS,
  FOLLOWUP_TABS,
  getPlatformConfig,
  detectLeadPlatform,
  getLeadPlatformConfig,
  parseSocialInput,
  getSuggestedConversion,
  getFollowUpCategory,
} from './crm/crmPlatforms'
import CrmLeadCard from './crm/CrmLeadCard.vue'
import CrmBulkModal from './crm/CrmBulkModal.vue'
import CrmLeadModal from './crm/CrmLeadModal.vue'
import CrmHistoryModal from './crm/CrmHistoryModal.vue'

const ADMIN_API_BASE = 'https://api.ixiera.online/api/v1/admin'

const route = useRoute()
const { showToast } = useNotify()

const leads = ref<CrmLead[]>([])
const templates = ref<CrmTemplateItem[]>([])
const selectedTemplateId = ref('')
const autoRotateTemplates = ref(true)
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
const followUpFilter = ref('ALL')
const commFilter = ref('ALL')
const convFilter = ref('ALL')
const channelFilter = ref('ALL')
const appStatusFilter = ref('ALL')
const searchQuery = ref('')

const showBulkModal = ref(false)
const savingBulk = ref(false)
const showLeadModal = ref(false)
const editingLead = ref<CrmLead | null>(null)

const historyLead = ref<CrmLead | null>(null)
const interactions = ref<CrmInteraction[]>([])
const loadingInteractions = ref(false)
const savingInteraction = ref(false)

const showEvalBreakdown = ref(false)
const syncingConversions = ref(false)
const selectedLeadIds = ref<string[]>([])
const batchTargetStatus = ref('No Response')
const batchTargetPlatform = ref<PlatformKey>('instagram')
const batchUpdating = ref(false)
const batchDeleting = ref(false)
const MAX_VISIBLE_CARDS = 5
const displayLimit = ref<number>(MAX_VISIBLE_CARDS)
const visibleCards = ref<CrmLead[]>([])
const interactionLogsLoaded = ref(false)
const skippedQueueIds = ref<string[]>([])
const sessionProcessedIds = ref<string[]>([])

async function fetchVisibleCards() {
  try {
    let q = supabase
      .from('crm_leads')
      .select('*')
      .order('last_contacted_at', { ascending: false })

    if (platformFilter.value === 'threads') {
      q = q.ilike('threads_url', '%threads.%')
    } else if (platformFilter.value === 'instagram') {
      q = q.ilike('threads_url', '%instagram.com%')
    } else if (platformFilter.value === 'whatsapp') {
      q = q.or('threads_url.ilike.%wa.me%,threads_url.ilike.%whatsapp.com%,outreach_channel.ilike.%whatsapp%')
    } else if (platformFilter.value === 'x') {
      q = q.or('threads_url.ilike.%x.com%,threads_url.ilike.%twitter.com%')
    } else if (platformFilter.value === 'tiktok') {
      q = q.ilike('threads_url', '%tiktok.com%')
    } else if (platformFilter.value === 'linkedin') {
      q = q.ilike('threads_url', '%linkedin.com%')
    }

    if (commFilter.value !== 'ALL') {
      q = q.eq('comm_status', commFilter.value)
    } else {
      // Prioritaskan Not Contacted lebih dulu agar langsung muncul di 5 teratas
      q = supabase
        .from('crm_leads')
        .select('*')
        .order('comm_status', { ascending: false })
        .order('last_contacted_at', { ascending: false })

      if (platformFilter.value === 'threads') {
        q = q.ilike('threads_url', '%threads.%')
      } else if (platformFilter.value === 'instagram') {
        q = q.ilike('threads_url', '%instagram.com%')
      } else if (platformFilter.value === 'whatsapp') {
        q = q.or('threads_url.ilike.%wa.me%,threads_url.ilike.%whatsapp.com%,outreach_channel.ilike.%whatsapp%')
      } else if (platformFilter.value === 'x') {
        q = q.or('threads_url.ilike.%x.com%,threads_url.ilike.%twitter.com%')
      } else if (platformFilter.value === 'tiktok') {
        q = q.ilike('threads_url', '%tiktok.com%')
      } else if (platformFilter.value === 'linkedin') {
        q = q.ilike('threads_url', '%linkedin.com%')
      }
    }

    if (convFilter.value !== 'ALL') q = q.eq('conversion_status', convFilter.value)
    if (channelFilter.value !== 'ALL') q = q.eq('outreach_channel', channelFilter.value)

    if (searchQuery.value.trim()) {
      const term = searchQuery.value.trim().replace(/^@/, '')
      q = q.or(`threads_handle.ilike.%${term}%,niche.ilike.%${term}%,notes.ilike.%${term}%`)
    }

    const fetchCap = Math.min(displayLimit.value + sessionProcessedIds.value.length + 10, 50)
    const { data, error } = await q.limit(fetchCap)
    if (error) throw error

    const shiftedSet = new Set(sessionProcessedIds.value)
    const autoShiftActive = commFilter.value === 'ALL' && !searchQuery.value.trim()
    let rows = ((data || []) as CrmLead[]).filter(row => {
      if (autoShiftActive && shiftedSet.has(row.id)) return false
      if (platformFilter.value !== 'ALL' && detectLeadPlatform(row) !== platformFilter.value) return false
      if (followUpFilter.value !== 'ALL' && getFollowUpCategory(row) !== followUpFilter.value) return false
      const matchedApp = getIxieraUser(row.threads_handle)
      if (appStatusFilter.value === 'REGISTERED' && !matchedApp) return false
      if (appStatusFilter.value === 'MULTI_ACCOUNT' && (!matchedApp || matchedApp.account_count <= 1)) return false
      if (appStatusFilter.value === 'UNREGISTERED' && !!matchedApp) return false
      return true
    })

    if (autoShiftActive) {
      rows = rows.sort((a, b) => (a.comm_status === 'Not Contacted' ? 0 : 1) - (b.comm_status === 'Not Contacted' ? 0 : 1))
    }

    const sliced = rows.slice(0, displayLimit.value)
    visibleCards.value = sliced

    // Ambil jumlah riwayat interaksi HANYA untuk <= 5 kartu yang tampil
    if (sliced.length > 0) {
      const ids = sliced.map(r => r.id)
      const { data: intData } = await supabase
        .from('crm_interactions')
        .select('lead_id')
        .in('lead_id', ids)
      if (intData) {
        const nextCounts = { ...interactionCounts.value }
        for (const id of ids) nextCounts[id] = 0
        for (const item of intData as { lead_id: string }[]) {
          nextCounts[item.lead_id] = (nextCounts[item.lead_id] || 0) + 1
        }
        interactionCounts.value = nextCounts
      }
    }
  } catch (err) {
    console.warn('[CRM] fetchVisibleCards fallback:', err)
  }
}

function resetVisibleLimit() {
  displayLimit.value = MAX_VISIBLE_CARDS
  fetchVisibleCards()
}

function loadMoreCards() {
  displayLimit.value += MAX_VISIBLE_CARDS
  fetchVisibleCards()
}

function markLeadShifted(id: string) {
  if (!sessionProcessedIds.value.includes(id)) {
    sessionProcessedIds.value = [...sessionProcessedIds.value, id]
  }
  visibleCards.value = visibleCards.value.filter(c => c.id !== id)
  fetchVisibleCards()
}

const platformFilter = computed<'ALL' | PlatformKey>(() => {
  const q = String(route.query.platform || '').toLowerCase()
  return PLATFORMS.some(p => p.key === q) ? (q as PlatformKey) : 'ALL'
})

const activeDefaultPlatform = computed<PlatformKey>(() =>
  platformFilter.value !== 'ALL' ? platformFilter.value : 'threads'
)

watch(
  platformFilter,
  (pl) => {
    selectedLeadIds.value = []
    skippedQueueIds.value = []
    sessionProcessedIds.value = []
    displayLimit.value = MAX_VISIBLE_CARDS
    if (leads.value.length > 0) fetchVisibleCards()
    if (pl !== 'ALL') {
      quickPlatform.value = pl
      quickChannel.value = getPlatformConfig(pl).defaultChannel
    }
  },
  { immediate: true }
)

const scopedLeads = computed(() => {
  if (platformFilter.value === 'ALL') return leads.value
  return leads.value.filter(l => detectLeadPlatform(l) === platformFilter.value)
})

function getIxieraUser(handle: string): IxieraAccountMatch | null {
  return handle ? ixieraAccountMap.value[handle.toLowerCase()] || null : null
}

const registeredLeadsCount = computed(() =>
  scopedLeads.value.filter(l => !!getIxieraUser(l.threads_handle)).length
)

const dueFollowUpCount = computed(() =>
  scopedLeads.value.filter(l => ['OVERDUE', 'TODAY'].includes(getFollowUpCategory(l))).length
)

const evalStats = computed(() => {
  const total = scopedLeads.value.length
  const contacted = scopedLeads.value.filter(l => l.comm_status !== 'Not Contacted').length
  const replied = scopedLeads.value.filter(l => l.comm_status === 'Replied').length
  const noResponse = scopedLeads.value.filter(l => l.comm_status === 'No Response').length
  return {
    contacted,
    replied,
    noResponse,
    replyRate: contacted > 0 ? Math.round((replied / contacted) * 100) : 0,
    noResponseRate: contacted > 0 ? Math.round((noResponse / contacted) * 100) : 0,
    regRate: total > 0 ? Math.round((registeredLeadsCount.value / total) * 100) : 0,
  }
})

function getCommCount(status: string): number {
  return scopedLeads.value.filter(l => l.comm_status === status).length
}

function getFollowUpTabCount(tab: string): number {
  if (tab === 'ALL') return scopedLeads.value.length
  return scopedLeads.value.filter(l => getFollowUpCategory(l) === tab).length
}

const activeFilterCount = computed(() => {
  let c = 0
  if (commFilter.value !== 'ALL') c++
  if (convFilter.value !== 'ALL') c++
  if (channelFilter.value !== 'ALL') c++
  if (appStatusFilter.value !== 'ALL') c++
  return c
})

watch([followUpFilter, commFilter, convFilter, channelFilter, appStatusFilter, searchQuery], () => {
  displayLimit.value = MAX_VISIBLE_CARDS
  sessionProcessedIds.value = []
  fetchVisibleCards()
})

watch(showEvalBreakdown, async (opened) => {
  if (opened && !interactionLogsLoaded.value) {
    const { data } = await supabase.from('crm_interactions').select('lead_id, outcome_notes')
    if (data) {
      interactionLogs.value = data as { lead_id: string; outcome_notes: string | null }[]
      interactionLogsLoaded.value = true
    }
  }
})

const filteredLeads = computed(() => {
  const shifted = new Set(sessionProcessedIds.value)
  const autoShiftActive = commFilter.value === 'ALL' && !searchQuery.value.trim()

  const list = scopedLeads.value.filter(lead => {
    if (autoShiftActive && shifted.has(lead.id)) return false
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

  if (autoShiftActive) {
    return [...list].sort((a, b) => (a.comm_status === 'Not Contacted' ? 0 : 1) - (b.comm_status === 'Not Contacted' ? 0 : 1))
  }
  return list
})

const visibleLeads = computed(() => {
  if (visibleCards.value.length > 0) {
    return visibleCards.value.slice(0, displayLimit.value)
  }
  return filteredLeads.value.slice(0, displayLimit.value)
})
const remainingHiddenCount = computed(() => Math.max(0, filteredLeads.value.length - visibleLeads.value.length))

const activeTargetLeads = computed(() => {
  if (selectedLeadIds.value.length > 0) {
    const sel = new Set(selectedLeadIds.value)
    return filteredLeads.value.filter(l => sel.has(l.id))
  }
  return filteredLeads.value
})

const isAllFilteredSelected = computed(() => {
  if (filteredLeads.value.length === 0) return false
  const sel = new Set(selectedLeadIds.value)
  return filteredLeads.value.every(l => sel.has(l.id))
})

function toggleLeadSelection(id: string) {
  selectedLeadIds.value = selectedLeadIds.value.includes(id)
    ? selectedLeadIds.value.filter(x => x !== id)
    : [...selectedLeadIds.value, id]
}

function toggleSelectAllFiltered() {
  selectedLeadIds.value = isAllFilteredSelected.value ? [] : filteredLeads.value.map(l => l.id)
}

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

const channelBreakdown = computed(() => {
  return CHANNEL_OPTIONS.map(ch => {
    const items = scopedLeads.value.filter(l => (l.outreach_channel || 'Cold DM') === ch)
    const contacted = items.filter(l => l.comm_status !== 'Not Contacted').length
    const replied = items.filter(l => l.comm_status === 'Replied').length
    const registered = items.filter(l => !!getIxieraUser(l.threads_handle)).length
    return {
      channel: ch,
      total: items.length,
      contacted,
      replied,
      registered,
      replyRate: contacted > 0 ? Math.round((replied / contacted) * 100) : 0,
    }
  }).filter(row => row.total > 0)
})

const templateBreakdown = computed(() => {
  const leadById = new Map(scopedLeads.value.map(l => [l.id, l]))
  const buckets = new Map<string, { key: string; name: string; leadIds: Set<string> }>()
  buckets.set('__default__', { key: '__default__', name: 'Default: Sapaan Kenalan', leadIds: new Set() })
  for (const tpl of templates.value) {
    buckets.set(tpl.name, { key: tpl.id, name: `[${tpl.category}] ${tpl.name}`, leadIds: new Set() })
  }
  for (const log of interactionLogs.value) {
    const note = (log.outcome_notes || '').trim()
    if (!note.startsWith('1-Tap Outreach')) continue
    if (note === '1-Tap Outreach') {
      buckets.get('__default__')?.leadIds.add(log.lead_id)
      continue
    }
    const m = note.match(/^1-Tap Outreach \((.+)\)$/)
    if (m?.[1]) {
      if (!buckets.has(m[1])) buckets.set(m[1], { key: m[1], name: m[1], leadIds: new Set() })
      buckets.get(m[1])!.leadIds.add(log.lead_id)
    }
  }
  return Array.from(buckets.values())
    .map(b => {
      const matchedLeads = Array.from(b.leadIds).map(id => leadById.get(id)).filter((l): l is CrmLead => !!l)
      const used = matchedLeads.length
      const replied = matchedLeads.filter(l => l.comm_status === 'Replied').length
      const registered = matchedLeads.filter(l => !!getIxieraUser(l.threads_handle)).length
      return { key: b.key, name: b.name, used, replied, registered, replyRate: used > 0 ? Math.round((replied / used) * 100) : 0 }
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
  if (!skippedQueueIds.value.includes(id)) skippedQueueIds.value.push(id)
  markLeadShifted(id)
}

async function processQueueLead(lead: CrmLead) {
  await executeOneTapOutreach(lead)
  skipQueueLead(lead.id)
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

async function copyTargetHandles() {
  const targets = activeTargetLeads.value
  if (targets.length === 0) return
  await copyTextSafe(targets.map(l => `@${l.threads_handle}`).join('\n'))
  showToast(`${targets.length} @username disalin!`, 'success')
}

async function applyBatchStatusToTargets() {
  const targets = activeTargetLeads.value
  if (targets.length === 0 || batchUpdating.value) return
  if (!confirm(`Ubah status ${targets.length} lead menjadi "${batchTargetStatus.value}"?`)) return

  batchUpdating.value = true
  try {
    const nowIso = new Date().toISOString()
    const ids = targets.map(l => l.id)
    const { error } = await supabase
      .from('crm_leads')
      .update({ comm_status: batchTargetStatus.value, status: batchTargetStatus.value, last_contacted_at: nowIso })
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
    selectedLeadIds.value = []
    showToast(`${ids.length} lead diubah -> ${batchTargetStatus.value}`, 'success')
  } catch (err: any) {
    showToast('Gagal batch update: ' + err.message, 'error')
  } finally {
    batchUpdating.value = false
  }
}

async function applyBatchPlatformToTargets() {
  const targets = activeTargetLeads.value
  if (targets.length === 0 || batchUpdating.value) return
  const cfg = getPlatformConfig(batchTargetPlatform.value)
  if (!confirm(`Pindahkan ${targets.length} lead ke platform "${cfg.label}" (${cfg.defaultChannel})?`)) return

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
    const { error } = await supabase.from('crm_leads').upsert(rows, { onConflict: 'id' })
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
    selectedLeadIds.value = []
    showToast(`${targets.length} lead dipindah ke ${cfg.label}!`, 'success')
  } catch (err: any) {
    showToast('Gagal pindah platform: ' + err.message, 'error')
  } finally {
    batchUpdating.value = false
  }
}

async function deleteTargetLeads() {
  const targets = activeTargetLeads.value
  if (targets.length === 0 || batchDeleting.value) return
  if (!confirm(`Hapus permanen ${targets.length} lead terpilih beserta seluruh riwayatnya?`)) return

  batchDeleting.value = true
  try {
    const ids = targets.map(l => l.id)
    const { error } = await supabase.from('crm_leads').delete().in('id', ids)
    if (error) throw error

    const idSet = new Set(ids)
    leads.value = leads.value.filter(l => !idSet.has(l.id))
    selectedLeadIds.value = selectedLeadIds.value.filter(id => !idSet.has(id))
    showToast(`${ids.length} lead berhasil dihapus`, 'success')
  } catch (err: any) {
    showToast('Gagal hapus massal: ' + err.message, 'error')
  } finally {
    batchDeleting.value = false
  }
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
    const [metaRes] = await Promise.all([
      supabase
        .from('crm_leads')
        .select('id, threads_handle, threads_url, status, outreach_channel, comm_status, conversion_status, interest_level, next_followup_at, last_contacted_at')
        .order('last_contacted_at', { ascending: false }),
      fetchIxieraAccountsMap(),
      fetchVisibleCards(),
    ])
    if (metaRes.error) {
      if (metaRes.error.code === '42501' || metaRes.error.message.toLowerCase().includes('permission')) {
        accessDenied.value = true
        return
      }
      throw metaRes.error
    }
    leads.value = (metaRes.data || []) as CrmLead[]
  } catch (err: any) {
    showToast('Gagal memuat CRM: ' + err.message, 'error')
  } finally {
    loading.value = false
  }
}

async function quickAddLead() {
  if (!quickUrl.value) return
  const { handle, url, platform } = parseSocialInput(quickUrl.value, quickPlatform.value)
  const effectiveChannel =
    platform !== quickPlatform.value ? getPlatformConfig(platform).defaultChannel : quickChannel.value
  if (!handle) {
    showToast('Format link atau username tidak valid', 'error')
    return
  }
  if (leads.value.some(l => l.threads_handle === handle)) {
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
      ? (['starter', 'pro', 'business', 'agency', 'paid_credit', 'paid_byok'].includes(matched.plan)
          ? 'Paid'
          : matched.plan === 'trial'
          ? 'Trial Started'
          : 'Potential')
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
    showToast(`@${handle} disimpan (${getPlatformConfig(platform).label})`, 'success')
  } catch (err: any) {
    showToast('Gagal menyimpan: ' + err.message, 'error')
  } finally {
    saving.value = false
  }
}

async function handleBulkSubmit(payload: {
  platform: PlatformKey
  newItems: { handle: string; url: string }[]
  existingItems: CrmLead[]
  comm_status: string
  outreach_channel: string
  interest_level: string
  followupDays: number
  niche: string
  notes: string
  updateExisting: boolean
}) {
  savingBulk.value = true
  try {
    const nowIso = new Date().toISOString()
    const nextFuIso = payload.followupDays > 0
      ? new Date(Date.now() + payload.followupDays * 86400000).toISOString()
      : null
    let addedCount = 0
    let updatedCount = 0

    if (payload.newItems.length > 0) {
      const insertRows = payload.newItems.map(({ handle, url }) => {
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
          status: payload.comm_status,
          comm_status: payload.comm_status,
          conversion_status: initialConv,
          outreach_channel: payload.outreach_channel,
          interest_level: payload.interest_level,
          niche: payload.niche,
          notes: payload.notes,
          last_contacted_at: nowIso,
          next_followup_at: nextFuIso,
        }
      })
      const { data: inserted, error: insErr } = await supabase.from('crm_leads').insert(insertRows).select()
      if (insErr) throw insErr
      if (inserted && inserted.length > 0) {
        leads.value = [...(inserted as CrmLead[]), ...leads.value]
        addedCount = inserted.length
      }
    }

    if (payload.updateExisting && payload.existingItems.length > 0) {
      const cfg = getPlatformConfig(payload.platform)
      const rows = payload.existingItems.map(l => ({
        id: l.id,
        threads_handle: l.threads_handle,
        threads_url: cfg.buildUrl(l.threads_handle),
        comm_status: payload.comm_status,
        status: payload.comm_status,
        outreach_channel: payload.outreach_channel,
        last_contacted_at: nowIso,
        ...(payload.niche ? { niche: payload.niche } : {}),
        ...(payload.notes ? { notes: payload.notes } : {}),
        ...(nextFuIso ? { next_followup_at: nextFuIso } : {}),
      }))
      const { data: updated, error: updErr } = await supabase
        .from('crm_leads')
        .upsert(rows, { onConflict: 'id' })
        .select()
      if (updErr) throw updErr
      if (updated) {
        const updMap = new Map((updated as CrmLead[]).map(u => [u.id, u]))
        leads.value = leads.value.map(l => updMap.get(l.id) || l)
        updatedCount = updated.length
      }
    }

    showBulkModal.value = false
    showToast(`Bulk selesai: ${addedCount} baru, ${updatedCount} diupdate`, 'success')
  } catch (err: any) {
    showToast('Gagal bulk input: ' + err.message, 'error')
  } finally {
    savingBulk.value = false
  }
}

function openCreateLeadModal() {
  editingLead.value = null
  showLeadModal.value = true
}

function openEditLeadModal(lead: CrmLead) {
  editingLead.value = lead
  showLeadModal.value = true
}

async function handleSaveLeadModal(payload: {
  handle: string
  url: string
  outreach_channel: string
  niche: string
  pain_point: string
  interest_level: string
  comm_status: string
  conversion_status: string
  next_followup_at: string | null
  next_action: string
  notes: string
}) {
  saving.value = true
  try {
    const dbPayload = {
      threads_handle: payload.handle,
      threads_url: payload.url,
      outreach_channel: payload.outreach_channel,
      niche: payload.niche,
      pain_point: payload.pain_point,
      interest_level: payload.interest_level,
      comm_status: payload.comm_status,
      conversion_status: payload.conversion_status,
      status: payload.comm_status,
      next_followup_at: payload.next_followup_at,
      next_action: payload.next_action,
      notes: payload.notes,
    }

    if (editingLead.value) {
      const { data, error } = await supabase
        .from('crm_leads')
        .update(dbPayload)
        .eq('id', editingLead.value.id)
        .select()
        .single()
      if (error) throw error
      const idx = leads.value.findIndex(l => l.id === editingLead.value?.id)
      if (idx !== -1 && data) leads.value[idx] = data as CrmLead
      showToast('Lead diperbarui', 'success')
    } else {
      if (leads.value.some(l => l.threads_handle === payload.handle)) {
        showToast(`@${payload.handle} sudah ada di CRM`, 'error')
        saving.value = false
        return
      }
      const { data, error } = await supabase
        .from('crm_leads')
        .insert({ ...dbPayload, last_contacted_at: new Date().toISOString() })
        .select()
        .single()
      if (error) throw error
      if (data) leads.value.unshift(data as CrmLead)
      showToast(`@${payload.handle} ditambahkan`, 'success')
    }
    showLeadModal.value = false
    editingLead.value = null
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
    const updatePayload: Record<string, any> = { [field]: value, last_contacted_at: nowIso }
    if (field === 'comm_status') updatePayload.status = value
    const { error } = await supabase.from('crm_leads').update(updatePayload).eq('id', lead.id)
    if (error) throw error
    if (field === 'comm_status' && value !== 'Not Contacted') markLeadShifted(lead.id)
    showToast(`@${lead.threads_handle} -> ${value}`, 'success')
  } catch (err: any) {
    lead[field] = prev
    showToast('Gagal update: ' + err.message, 'error')
  }
}

async function quickSetFollowUp(lead: CrmLead, days: number) {
  const nextFuIso = new Date(Date.now() + days * 86400000).toISOString()
  const prev = lead.next_followup_at
  lead.next_followup_at = nextFuIso
  try {
    const { error } = await supabase.from('crm_leads').update({ next_followup_at: nextFuIso }).eq('id', lead.id)
    if (error) throw error
    showToast(`FU @${lead.threads_handle} diset +${days} hari`, 'success')
  } catch (err: any) {
    lead.next_followup_at = prev
    showToast('Gagal set FU: ' + err.message, 'error')
  }
}

async function saveQuickNotes(lead: CrmLead) {
  try {
    const { error } = await supabase.from('crm_leads').update({ notes: lead.notes }).eq('id', lead.id)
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
    selectedLeadIds.value = selectedLeadIds.value.filter(id => id !== lead.id)
    showToast(`@${lead.threads_handle} dihapus`, 'success')
  } catch (err: any) {
    showToast('Gagal menghapus: ' + err.message, 'error')
  }
}

async function openHistoryModal(lead: CrmLead) {
  historyLead.value = lead
  interactions.value = []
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

async function handleAddInteraction(payload: {
  interaction_date: string
  interaction_type: string
  message_sent: string
  prospect_response: string
  outcome_notes: string
  next_followup_at: string | null
  next_followup_local: string
}) {
  if (!historyLead.value) return
  savingInteraction.value = true
  try {
    const lead = historyLead.value
    const { data, error } = await supabase
      .from('crm_interactions')
      .insert({
        lead_id: lead.id,
        interaction_date: payload.interaction_date,
        interaction_type: payload.interaction_type,
        message_sent: payload.message_sent,
        prospect_response: payload.prospect_response,
        outcome_notes: payload.outcome_notes,
        next_followup_at: payload.next_followup_at,
      })
      .select()
      .single()
    if (error) throw error
    if (data) {
      interactions.value.unshift(data as CrmInteraction)
      interactionCounts.value[lead.id] = interactions.value.length
    }

    const autoComm = payload.prospect_response
      ? 'Replied'
      : lead.comm_status === 'Not Contacted'
      ? 'Contacted'
      : lead.comm_status

    const leadUpdate: Record<string, any> = {
      last_contacted_at: payload.interaction_date,
      comm_status: autoComm,
      status: autoComm,
    }
    if (payload.next_followup_at !== null || payload.next_followup_local === '') {
      leadUpdate.next_followup_at = payload.next_followup_at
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

async function syncAllConversions() {
  if (pendingSyncLeads.value.length === 0 || syncingConversions.value) return
  syncingConversions.value = true
  try {
    const nowIso = new Date().toISOString()
    const paidIds = pendingSyncLeads.value.filter(x => x.targetStatus === 'Paid').map(x => x.lead.id)
    const trialIds = pendingSyncLeads.value.filter(x => x.targetStatus === 'Trial Started').map(x => x.lead.id)
    const tasks: PromiseLike<any>[] = []
    if (paidIds.length > 0) {
      tasks.push(supabase.from('crm_leads').update({ conversion_status: 'Paid', last_contacted_at: nowIso }).in('id', paidIds))
    }
    if (trialIds.length > 0) {
      tasks.push(supabase.from('crm_leads').update({ conversion_status: 'Trial Started', last_contacted_at: nowIso }).in('id', trialIds))
    }
    const results = await Promise.all(tasks)
    for (const r of results) if (r.error) throw r.error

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

async function quickPasteReply(lead: CrmLead) {
  let replyText = ''
  try {
    replyText = (await navigator.clipboard.readText()).trim()
  } catch {
    // Fallback jika browser memblokir baca clipboard otomatis
  }
  if (!replyText) {
    const manual = prompt(`Tempel balasan dari @${lead.threads_handle}:`)
    if (!manual || !manual.trim()) return
    replyText = manual.trim()
  }
  const nowIso = new Date().toISOString()
  try {
    await Promise.all([
      supabase.from('crm_interactions').insert({
        lead_id: lead.id,
        interaction_date: nowIso,
        interaction_type: 'DM',
        message_sent: '',
        prospect_response: replyText,
        outcome_notes: 'Quick-Paste Reply',
      }),
      supabase.from('crm_leads').update({
        comm_status: 'Replied',
        status: 'Replied',
        last_contacted_at: nowIso,
      }).eq('id', lead.id),
    ])
    lead.comm_status = 'Replied'
    lead.status = 'Replied'
    lead.last_contacted_at = nowIso
    interactionCounts.value[lead.id] = (interactionCounts.value[lead.id] || 0) + 1
    markLeadShifted(lead.id)
    showToast(`Balasan @${lead.threads_handle} tersimpan -> Replied!`, 'success')
  } catch (err: any) {
    showToast('Gagal simpan balasan: ' + err.message, 'error')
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
    if (autoRotateTemplates.value && templates.value.length > 1) {
      const curIdx = templates.value.findIndex(t => t.id === selectedTemplateId.value)
      const nextIdx = curIdx >= 0 ? (curIdx + 1) % templates.value.length : 0
      selectedTemplateId.value = templates.value[nextIdx].id
    }
    markLeadShifted(lead.id)
    showToast(`Pesan @${handle} tersalin${autoFollowUpDays.value > 0 ? ` & FU +${autoFollowUpDays.value}h` : ''}!`, 'success')
  } catch (err: any) {
    showToast('Pesan tersalin, gagal update log: ' + err.message, 'error')
  } finally {
    outreachingId.value = ''
  }
}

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

onMounted(() => {
  fetchLeads()
  loadOutreachTemplates()
})
</script>
