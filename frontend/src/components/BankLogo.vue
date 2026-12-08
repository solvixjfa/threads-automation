<template>
  <div class="h-9 rounded-lg bg-white border border-zinc-200 flex items-center justify-center px-2 shrink-0 shadow-xs" :class="wide ? 'w-20' : 'w-14'">
    <svg v-if="code === 'M2'" viewBox="0 0 120 36" class="w-full h-5">
      <path d="M12 10 C22 4, 34 14, 44 8 C36 16, 22 12, 12 10 Z" fill="#FFB81C"/>
      <path d="M26 7 C36 2, 48 11, 58 6 C50 13, 36 10, 26 7 Z" fill="#003D79"/>
      <text x="60" y="26" text-anchor="middle" font-family="Arial, sans-serif" font-weight="800" font-size="16" fill="#003D79">mandiri</text>
    </svg>
    <svg v-else-if="code === 'I1'" viewBox="0 0 120 36" class="w-full h-5">
      <rect x="10" y="8" width="16" height="20" rx="3" fill="#F15A23"/>
      <text x="68" y="25" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="19" fill="#005E6A">BNI</text>
    </svg>
    <svg v-else-if="code === 'BR'" viewBox="0 0 120 36" class="w-full h-5">
      <rect x="12" y="7" width="22" height="22" rx="4" fill="#00529C"/>
      <text x="23" y="22" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="11" fill="#FFFFFF">BRI</text>
      <text x="72" y="25" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="18" fill="#00529C">BRI</text>
    </svg>
    <svg v-else-if="code === 'BT'" viewBox="0 0 120 36" class="w-full h-5">
      <polygon points="18,7 27,18 18,29 9,18" fill="#63A537"/>
      <polygon points="24,11 31,18 24,25 17,18" fill="#007A33" opacity="0.85"/>
      <text x="75" y="23" text-anchor="middle" font-family="Arial, sans-serif" font-weight="800" font-size="14" fill="#007A33">Permata</text>
    </svg>
    <svg v-else-if="code === 'B1'" viewBox="0 0 120 36" class="w-full h-5">
      <polygon points="10,10 22,10 28,18 22,26 10,26 16,18" fill="#EC1C24"/>
      <text x="73" y="24" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="16" fill="#790008">CIMB</text>
    </svg>
    <svg v-else-if="code === 'FT'" viewBox="0 0 140 36" class="w-full h-6">
      <rect x="2" y="5" width="136" height="26" rx="4" fill="#D71920"/>
      <rect x="2" y="25" width="136" height="3" fill="#005DAA"/>
      <rect x="2" y="28" width="136" height="3" fill="#FFF200"/>
      <text x="70" y="21" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="14" fill="#FFFFFF">Alfamart</text>
    </svg>
    <svg v-else-if="code === 'SP'" viewBox="0 0 120 36" class="w-full h-5">
      <text x="60" y="24" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="18" fill="#111111">QR<tspan fill="#E31E24">IS</tspan></text>
    </svg>
    <svg v-else viewBox="0 0 120 36" class="w-full h-5">
      <circle cx="28" cy="18" r="9" fill="#118EEA"/>
      <circle cx="60" cy="18" r="9" fill="#4C3494"/>
      <circle cx="92" cy="18" r="9" fill="#EE4D2D"/>
    </svg>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  code: string
  wide?: boolean
}>()
</script>
