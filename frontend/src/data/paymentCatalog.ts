export interface PlanSpec {
  label: string
  amount: number
  tokensId: string
  tokensEn: string
  accounts: number
}

export interface InstructionTab {
  key: string
  label: string
  stepsId: (va: string, amountText: string) => string[]
  stepsEn: (va: string, amountText: string) => string[]
}

export interface PaymentMethodSpec {
  code: string
  name: string
  shortName: string
  descId: string
  descEn: string
  bankCode?: string
  category: 'qris' | 'va' | 'ewallet' | 'retail' | 'coming_soon'
  instructions?: InstructionTab[]
}

export const PLAN_CATALOG: Record<string, PlanSpec> = {
  starter: {
    label: 'Starter',
    amount: 59000,
    tokensId: '100.000 Tokens AI / bulan',
    tokensEn: '100,000 AI Tokens / month',
    accounts: 2,
  },
  pro: {
    label: 'Pro',
    amount: 99000,
    tokensId: '300.000 Tokens AI / bulan',
    tokensEn: '300,000 AI Tokens / month',
    accounts: 5,
  },
  business: {
    label: 'Business',
    amount: 179000,
    tokensId: '750.000 Tokens AI / bulan',
    tokensEn: '750,000 AI Tokens / month',
    accounts: 20,
  },
  agency: {
    label: 'Agency (BYOK)',
    amount: 249000,
    tokensId: 'Unlimited AI (Pakai API Key sendiri)',
    tokensEn: 'Unlimited AI (Bring Your Own Key)',
    accounts: 50,
  },
}

export const PAYMENT_METHODS: PaymentMethodSpec[] = [
  {
    code: 'SP',
    name: 'QRIS All Payment',
    shortName: 'QRIS',
    descId: 'Scan via GoPay, OVO, DANA, ShopeePay & semua M-Banking',
    descEn: 'Scan via GoPay, OVO, DANA, ShopeePay & all M-Banking',
    category: 'qris',
    instructions: [
      {
        key: 'qris',
        label: 'Scan QRIS',
        stepsId: (_va, amt) => [
          'Klik tombol "Buka Kode QRIS" untuk membuka kode QRIS resmi Duitku.',
          'Buka aplikasi M-Banking (BCA, Mandiri, BRI, BNI, dll.) atau E-Wallet (GoPay, OVO, DANA, ShopeePay, LinkAja).',
          `Pilih menu Scan QR / QRIS, pastikan nominal ${amt} dan merchant Ixiera sudah sesuai, lalu konfirmasi PIN.`,
        ],
        stepsEn: (_va, amt) => [
          'Tap "Open QRIS Code" to view the official Duitku QRIS code.',
          'Open any M-Banking app or E-Wallet (GoPay, OVO, DANA, ShopeePay, LinkAja).',
          `Select Scan QR / QRIS, verify amount ${amt} and merchant Ixiera, then confirm with your PIN.`,
        ],
      },
    ],
  },
  {
    code: 'M2',
    bankCode: '008',
    name: 'Mandiri VA',
    shortName: 'MANDIRI',
    descId: "Livin' by Mandiri & ATM Mandiri",
    descEn: "Livin' by Mandiri & Mandiri ATM",
    category: 'va',
    instructions: [
      {
        key: 'mobile',
        label: "Livin' by Mandiri",
        stepsId: (va, amt) => {
          const prefix = (va || '89028').slice(0, 5)
          return [
            'Buka aplikasi Livin\' by Mandiri dan pilih menu "Bayar" > "Multipayment" (atau e-Commerce).',
            `Cari penyedia jasa "Duitku (${prefix})".`,
            `Masukkan Nomor Virtual Account ${va}.`,
            `Masukkan nominal pembayaran ${amt} lalu klik "Lanjutkan".`,
            'Pilih "Konfirmasi" dan masukkan PIN Mandiri Anda untuk menyelesaikan pembayaran.',
          ]
        },
        stepsEn: (va, amt) => {
          const prefix = (va || '89028').slice(0, 5)
          return [
            'Open Livin\' by Mandiri and select "Pay" > "Multipayment" (or e-Commerce).',
            `Search service provider "Duitku (${prefix})".`,
            `Enter Virtual Account Number ${va}.`,
            `Enter payment amount ${amt} and tap "Continue".`,
            'Tap "Confirm" and enter your Mandiri PIN to complete payment.',
          ]
        },
      },
      {
        key: 'atm',
        label: 'ATM Mandiri',
        stepsId: (va, amt) => {
          const prefix = (va || '89028').slice(0, 5)
          return [
            'Masukkan kartu ATM Mandiri dan ketik PIN Anda.',
            'Pilih menu "Bayar/Beli" > "Lainnya" > "Lainnya" > "Multi Payment".',
            `Masukkan 5 digit kode perusahaan "${prefix}", lalu tekan "BENAR".`,
            `Masukkan Nomor Virtual Account ${va}, lalu tekan "BENAR".`,
            `Periksa detail tagihan (${amt}), tekan angka 1 lalu pilih "YA".`,
          ]
        },
        stepsEn: (va, amt) => {
          const prefix = (va || '89028').slice(0, 5)
          return [
            'Insert your Mandiri ATM card and enter your PIN.',
            'Select "Pay/Buy" > "Others" > "Others" > "Multi Payment".',
            `Enter 5-digit company code "${prefix}", then press "CORRECT".`,
            `Enter Virtual Account Number ${va}, then press "CORRECT".`,
            `Verify details (${amt}), press 1 then select "YES".`,
          ]
        },
      },
    ],
  },
  {
    code: 'I1',
    bankCode: '009',
    name: 'BNI VA',
    shortName: 'BNI',
    descId: 'wondr / BNI Mobile & ATM BNI',
    descEn: 'wondr / BNI Mobile & BNI ATM',
    category: 'va',
    instructions: [
      {
        key: 'mobile',
        label: 'wondr / BNI Mobile',
        stepsId: (va, amt) => [
          'Buka aplikasi wondr by BNI atau BNI Mobile Banking.',
          'Pilih menu "Transfer" > "Virtual Account Billing".',
          `Masukkan Nomor Virtual Account ${va} pada tab Input Baru.`,
          `Pastikan nominal ${amt} dan nama Ixiera sudah sesuai, lalu masukkan password transaksi.`,
        ],
        stepsEn: (va, amt) => [
          'Open wondr by BNI or BNI Mobile Banking app.',
          'Select "Transfer" > "Virtual Account Billing".',
          `Enter Virtual Account Number ${va} in New Input.`,
          `Verify amount ${amt} and recipient Ixiera, then enter your transaction password.`,
        ],
      },
      {
        key: 'atm',
        label: 'ATM BNI',
        stepsId: (va, amt) => [
          'Masukkan kartu ATM BNI dan PIN Anda.',
          'Pilih "Menu Lain" > "Transfer" > "Dari Rekening Tabungan" > "Virtual Account Billing".',
          `Masukkan Nomor Virtual Account ${va}, lalu tekan "Benar".`,
          `Konfirmasi tagihan sebesar ${amt} dan tekan "Ya".`,
        ],
        stepsEn: (va, amt) => [
          'Insert your BNI ATM card and enter your PIN.',
          'Select "Other Menu" > "Transfer" > "From Savings" > "Virtual Account Billing".',
          `Enter Virtual Account Number ${va}, then press "Correct".`,
          `Confirm the amount ${amt} and press "Yes".`,
        ],
      },
    ],
  },
  {
    code: 'BR',
    bankCode: '002',
    name: 'BRI VA',
    shortName: 'BRI',
    descId: 'BRImo & ATM BRI',
    descEn: 'BRImo & BRI ATM',
    category: 'va',
    instructions: [
      {
        key: 'mobile',
        label: 'BRImo',
        stepsId: (va, amt) => [
          'Login ke aplikasi BRImo di ponsel Anda.',
          'Pilih menu "Pembayaran" > "BRIVA".',
          `Masukkan Nomor BRIVA ${va} dan klik "Lanjutkan".`,
          `Periksa detail tagihan sebesar ${amt}, klik "Bayar", dan masukkan PIN BRImo.`,
        ],
        stepsEn: (va, amt) => [
          'Log in to the BRImo app on your phone.',
          'Select "Payment" > "BRIVA".',
          `Enter BRIVA Number ${va} and tap "Continue".`,
          `Verify amount ${amt}, tap "Pay", and enter your BRImo PIN.`,
        ],
      },
      {
        key: 'atm',
        label: 'ATM BRI',
        stepsId: (va, amt) => [
          'Masukkan kartu ATM BRI dan PIN Anda.',
          'Pilih "Transaksi Lain" > "Pembayaran" > "Lainnya" > "BRIVA".',
          `Masukkan Nomor BRIVA ${va} dan tekan "Benar".`,
          `Periksa jumlah pembayaran ${amt} lalu tekan "Ya".`,
        ],
        stepsEn: (va, amt) => [
          'Insert your BRI ATM card and enter your PIN.',
          'Select "Other Transactions" > "Payment" > "Others" > "BRIVA".',
          `Enter BRIVA Number ${va} and press "Correct".`,
          `Verify amount ${amt} and press "Yes".`,
        ],
      },
    ],
  },
  {
    code: 'BT',
    bankCode: '013',
    name: 'Permata VA',
    shortName: 'PERMATA',
    descId: 'Transfer dari semua bank (Realtime Online)',
    descEn: 'Transfer from any Indonesian bank',
    category: 'va',
    instructions: [
      {
        key: 'mobile',
        label: 'PermataMobile X / Bank Lain',
        stepsId: (va, amt) => [
          'Buka aplikasi Mobile Banking bank mana saja (BCA, Mandiri, BRI, SeaBank, Jago, dll) atau PermataMobile X.',
          'Pilih "Transfer Antar Bank" (Online / Realtime) dengan bank tujuan Bank Permata (kode 013).',
          `Masukkan Nomor Rekening tujuan ${va}.`,
          `Masukkan nominal transfer tepat sebesar ${amt} dan selesaikan transaksi.`,
        ],
        stepsEn: (va, amt) => [
          'Open any Indonesian Mobile Banking app (BCA, Mandiri, BRI, SeaBank, Jago, etc.) or PermataMobile X.',
          'Select "Interbank Transfer" (Online / Realtime) to Bank Permata (code 013).',
          `Enter destination Account Number ${va}.`,
          `Enter exact transfer amount ${amt} and complete the transfer.`,
        ],
      },
    ],
  },
  {
    code: 'B1',
    bankCode: '022',
    name: 'CIMB Niaga VA',
    shortName: 'CIMB NIAGA',
    descId: 'OCTO Mobile & ATM CIMB',
    descEn: 'OCTO Mobile & CIMB ATM',
    category: 'va',
    instructions: [
      {
        key: 'mobile',
        label: 'OCTO Mobile',
        stepsId: (va, amt) => [
          'Login ke aplikasi OCTO Mobile.',
          'Pilih menu "Transfer" > "Transfer ke CIMB Niaga Lain".',
          `Masukkan Nomor Virtual Account ${va} dan nominal ${amt}.`,
          'Periksa nama penerima lalu konfirmasi menggunakan PIN OCTO Mobile.',
        ],
        stepsEn: (va, amt) => [
          'Log in to OCTO Mobile.',
          'Select "Transfer" > "Transfer to Other CIMB Niaga".',
          `Enter Virtual Account Number ${va} and amount ${amt}.`,
          'Verify recipient name and confirm with your OCTO Mobile PIN.',
        ],
      },
    ],
  },
  {
    code: 'FT',
    name: 'Alfamart / Pegadaian / Pos',
    shortName: 'RETAIL',
    descId: 'Tunjukkan kode bayar ke kasir gerai terdekat',
    descEn: 'Show payment code to cashier at nearest store',
    category: 'retail',
    instructions: [
      {
        key: 'cashier',
        label: 'Kasir Gerai',
        stepsId: (va, amt) => [
          'Kunjungi gerai Alfamart, Alfamidi, Pegadaian, atau Kantor Pos terdekat.',
          'Sampaikan ke kasir ingin melakukan pembayaran merchant "Duitku / Finpay".',
          `Tunjukkan Kode Pembayaran ${va} kepada kasir.`,
          `Bayar tunai/debit sebesar ${amt} dan simpan struk bukti pembayaran.`,
        ],
        stepsEn: (va, amt) => [
          'Visit the nearest Alfamart, Alfamidi, Pegadaian, or Pos Indonesia outlet.',
          'Inform the cashier you want to make a "Duitku / Finpay" merchant payment.',
          `Show Payment Code ${va} to the cashier.`,
          `Pay ${amt} and keep your receipt.`,
        ],
      },
    ],
  },

  {
    code: 'OV',
    name: 'OVO / DANA / ShopeePay',
    shortName: 'E-WALLET',
    descId: 'Pembayaran instan dompet digital',
    descEn: 'Instant digital wallet payment',
    category: 'coming_soon',
  },
]

export function getMethodByCode(code: string): PaymentMethodSpec {
  return (
    PAYMENT_METHODS.find((m) => m.code === code) || {
      code,
      name: code,
      shortName: code,
      descId: 'Virtual Account',
      descEn: 'Virtual Account',
      category: 'va',
    }
  )
}
