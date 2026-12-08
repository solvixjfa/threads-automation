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
  category: 'va' | 'retail' | 'coming_soon'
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
    code: 'M2',
    name: 'Mandiri VA',
    shortName: 'MANDIRI',
    descId: "Livin' by Mandiri, ATM Mandiri & Transfer Antar Bank",
    descEn: "Livin' by Mandiri, Mandiri ATM & Interbank Transfer",
    category: 'va',
    instructions: [
      {
        key: 'mobile',
        label: "Livin' by Mandiri",
        stepsId: (va, amt) => {
          const prefix = (va || '89028').slice(0, 5)
          return [
            'Pilih menu "Bayar" lalu pilih "e-Commerce" atau "Multipayment".',
            `Cari penyedia jasa "Duitku (${prefix})".`,
            `Masukkan Nomor Virtual Account ${va}.`,
            `Masukkan nominal pembayaran ${amt} lalu klik "Lanjutkan".`,
            'Pilih "Konfirmasi" untuk membayarkan tagihan dan cek status transaksi.',
          ]
        },
        stepsEn: (va, amt) => {
          const prefix = (va || '89028').slice(0, 5)
          return [
            'Choose "Pay" menu, then select "e-Commerce" or "Multipayment".',
            `Find service provider "Duitku (${prefix})".`,
            `Insert Virtual Account (MVA) number ${va}.`,
            `Insert Transfer Amount ${amt} and click "Continue".`,
            'Choose "Confirmation" to proceed with payment and check transaction status.',
          ]
        },
      },
      {
        key: 'atm',
        label: 'ATM Mandiri',
        stepsId: (va, amt) => {
          const prefix = (va || '89028').slice(0, 5)
          return [
            'Pilih menu "Pembayaran/Pembelian" lalu pilih "Multi Payment".',
            `Masukkan 5 digit kode perusahaan "${prefix}" (5 digit pertama dari Virtual Account).`,
            `Masukkan seluruh kode Virtual Account ${va}.`,
            `Masukkan jumlah nominal ${amt}.`,
            'Cek rincian tagihan terlebih dahulu, jika sudah benar masukkan angka 1 lalu pilih "Ya".',
          ]
        },
        stepsEn: (va, amt) => {
          const prefix = (va || '89028').slice(0, 5)
          return [
            'Choose "Payment/Purchase" then select "Multi Payment".',
            `Insert 5-digit company code "${prefix}" (first 5 digits of the Virtual Account).`,
            `Insert full Virtual Account code ${va}.`,
            `Insert nominal amount ${amt}.`,
            'Verify the details first; if correct, enter number 1 then select "Yes".',
          ]
        },
      },
      {
        key: 'ibank',
        label: 'Internet Banking Mandiri',
        stepsId: (va, amt) => [
          'Login ke akun ibank Mandiri Anda dan klik menu "Multi Payment".',
          'Pilih Penyedia Jasa lalu pilih "Duitku".',
          `Masukkan nomor Virtual Account ${va} dan nominal pembayaran ${amt} sesuai yang ditagihkan.`,
          'Pilih "Lanjutkan" jika nama dan perusahaan yang muncul sudah sesuai.',
          'Masukkan PIN Mandiri Anda untuk konfirmasi hingga transaksi selesai.',
        ],
        stepsEn: (va, amt) => [
          'Log in to your ibank Mandiri account and click "Multi Payment".',
          'Choose Service Provider and select "Duitku".',
          `Insert Virtual Account number ${va} and payment amount ${amt} according to the bill.`,
          'Choose "Continue" if the name and company displayed match.',
          'Insert your Mandiri PIN for confirmation until the transaction is complete.',
        ],
      },
      {
        key: 'bca',
        label: 'Mobile Banking BCA',
        stepsId: (va, amt) => [
          'Pilih menu "m-Transfer" > "Daftar Transfer - Antar Bank".',
          `Masukkan nomor Virtual Account ${va} pada kolom No. Rekening Tujuan, pilih Bank tujuan "Mandiri – 008", lalu tekan "Kirim".`,
          'Pilih menu "Transfer - Antar Bank" dan pilih Bank Tujuan "Mandiri - 008".',
          `Pilih nomor Virtual Account ${va} yang sudah didaftarkan dan masukkan jumlah pembayaran ${amt} sesuai tagihan.`,
        ],
        stepsEn: (va, amt) => [
          'Choose "m-Transfer" > "Transfer List - Interbank".',
          `Enter Virtual Account number ${va} as Destination Account, select Destination Bank "Mandiri – 008", then click "Send".`,
          'Choose "Transfer - Interbank" and select Destination Bank "Mandiri - 008".',
          `Select the registered Virtual Account number ${va} and enter payment amount ${amt}.`,
        ],
      },
      {
        key: 'prima',
        label: 'ATM Bersama / Prima',
        stepsId: (va, amt) => [
          'Masukkan kartu ke mesin ATM Bersama / ATM Prima lalu pilih "Transaksi Lainnya".',
          'Pilih menu "Transfer" > "Transfer ke Bank Lain".',
          `Masukkan kode Bank Mandiri "008" diikuti nomor Virtual Account ${va}.`,
          `Masukkan nominal transfer ${amt} sesuai tagihan, cek rincian di layar, lalu tekan "Ya".`,
        ],
        stepsEn: (va, amt) => [
          'Insert card into ATM Bersama / ATM Prima and choose "Other Transactions".',
          'Choose "Transfer" > "Transfer to Other Bank".',
          `Insert Bank Mandiri code "008" followed by Virtual Account number ${va}.`,
          `Insert transfer amount ${amt}, confirm details on screen, and press "Yes".`,
        ],
      },
    ],
  },
  {
    code: 'I1',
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
          `Pastikan nominal tagihan ${amt} dan nama Ixiera sudah sesuai, lalu masukkan password transaksi.`,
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
    code: 'SP',
    name: 'QRIS All Payment',
    shortName: 'QRIS',
    descId: 'Scan via M-Banking & E-Wallet',
    descEn: 'Scan via M-Banking & E-Wallet',
    category: 'coming_soon',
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
