import customtkinter as ctk
from tkinter import messagebox

# --- Pengaturan Tema Aplikasi ---
ctk.set_appearance_mode("System")  # Mengikuti tema Windows (Dark/Light)
ctk.set_default_color_theme("blue") # Tema warna dasar tombol

class AplikasiKasir(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Pengaturan Jendela Utama
        self.title("🏪 Mini Market Cashier - Desktop Version")
        self.geometry("1000x600")
        self.resizable(False, False)

        # Data Awal Produk
        self.produk_awal = [
            {"id": 1, "nama": "Kopi Susu", "harga": 5000, "stok": 10},
            {"id": 2, "nama": "Mie Instan", "harga": 3500, "stok": 15},
            {"id": 3, "nama": "Roti Tawar", "harga": 8000, "stok": 5},
            {"id": 4, "nama": "Susu Kotak", "harga": 10000, "stok": 8},
            {"id": 5, "nama": "Air Mineral", "harga": 3000, "stok": 20}
        ]
        
        # Menyalin data awal ke data aktif aplikasi
        self.daftar_produk = [p.copy() for p in self.produk_awal]
        self.keranjang = {}
        self.total_harga = 0

        # Variabel untuk melacak input pembayaran secara real-time
        self.var_bayar = ctk.StringVar()
        self.var_bayar.trace_add("write", self.hitung_kembalian)

        # Membuat struktur grid utama (Kiri: Produk, Kanan: Billing)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        # Menyimpan referensi tombol produk untuk di-update nanti
        self.tombol_produk = {}

        self.buat_antarmuka()

    def buat_antarmuka(self):
        # === PANEL KIRI: DAFTAR PRODUK ===
        panel_kiri = ctk.CTkFrame(self, corner_radius=10)
        panel_kiri.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
        
        lbl_produk = ctk.CTkLabel(panel_kiri, text="Daftar Produk (Klik untuk Membeli)", font=ctk.CTkFont(size=16, weight="bold"))
        lbl_produk.pack(pady=15)

        # Container scrollable agar jika produk banyak, tampilan tetap rapi
        grid_produk = ctk.CTkScrollableFrame(panel_kiri, width=540, height=480)
        grid_produk.pack(padx=10, pady=5, fill="both", expand=True)
        
        # Mengatur grid 3 kolom di dalam container scrollable
        grid_produk.grid_columnconfigure((0, 1, 2), weight=1, pad=10)

        for idx, produk in enumerate(self.daftar_produk):
            baris = idx // 3
            kolom = idx % 3
            
            teks_tombol = f"{produk['nama']}\nRp {produk['harga']:,}\nStok: {produk['stok']}"
            
            btn = ctk.CTkButton(
                grid_produk, 
                text=teks_tombol, 
                font=ctk.CTkFont(size=12),
                height=90,
                command=lambda p_id=produk['id']: self.tambah_ke_keranjang(p_id)
            )
            btn.grid(row=baris, column=kolom, padx=5, pady=5, sticky="nsew")
            self.tombol_produk[produk['id']] = btn

        # === PANEL KANAN: KERANJANG & PEMBAYARAN ===
        panel_kanan = ctk.CTkFrame(self, corner_radius=10, fg_color=("#e2e8f0", "#1e293b"))
        panel_kanan.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")

        lbl_keranjang = ctk.CTkLabel(panel_kanan, text="Keranjang Belanja", font=ctk.CTkFont(size=16, weight="bold"))
        lbl_keranjang.pack(pady=10)

        # Textbox untuk menampilkan struk belanja digital (Read-Only)
        self.txt_struk = ctk.CTkTextbox(panel_kanan, height=180, font=ctk.CTkFont(family="Courier", size=12))
        self.txt_struk.pack(padx=15, pady=5, fill="x")
        self.update_struk_ui()

        # Informasi Total Harga
        self.lbl_total = ctk.CTkLabel(panel_kanan, text="Total Belanja: Rp 0", font=ctk.CTkFont(size=18, weight="bold"), anchor="w")
        self.lbl_total.pack(padx=15, pady=10, fill="x")

        # Input Uang Pembayaran
        lbl_bayar = ctk.CTkLabel(panel_kanan, text="Uang Pembayaran (Rp):", font=ctk.CTkFont(size=12), anchor="w")
        lbl_bayar.pack(padx=15, pady=2, fill="x")
        
        self.entry_bayar = ctk.CTkEntry(panel_kanan, textvariable=self.var_bayar, placeholder_text="Masukkan uang...", font=ctk.CTkFont(size=14))
        self.entry_bayar.pack(padx=15, pady=5, fill="x")

        # Informasi Uang Kembalian
        self.lbl_kembalian = ctk.CTkLabel(panel_kanan, text="Uang Kembalian: Rp 0", font=ctk.CTkFont(size=16, weight="bold"), text_color="#2ecc71", anchor="w")
        self.lbl_kembalian.pack(padx=15, pady=10, fill="x")

        # Tombol Reset
        btn_reset = ctk.CTkButton(panel_kanan, text="Reset Transaksi", fg_color="#e74c3c", hover_color="#c0392b", font=ctk.CTkFont(weight="bold"), command=self.reset_transaksi)
        btn_reset.pack(padx=15, pady=15, fill="x", side="bottom")

    def tambah_ke_keranjang(self, produk_id):
        # Cari produk berdasarkan ID
        produk = next((p for p in self.daftar_produk if p["id"] == produk_id), None)
        
        if produk and produk["stok"] > 0:
            # Potong stok di memori aplikasi
            produk["stok"] -= 1
            
            # Tambahkan atau update item di dalam dict keranjang
            if produk_id in self.keranjang:
                self.keranjang[produk_id]["qty"] += 1
                self.keranjang[produk_id]["subtotal"] += produk["harga"]
            else:
                self.keranjang[produk_id] = {
                    "nama": produk["nama"],
                    "harga": produk["harga"],
                    "qty": 1,
                    "subtotal": produk["harga"]
                }
            
            # Update Tampilan Tombol Produk (Mengubah sisa stok di layar)
            if produk["stok"] == 0:
                self.tombol_produk[produk_id].configure(text=f"{produk['nama']}\nRp {produk['harga']:,}\nHABIS", state="disabled")
            else:
                self.tombol_produk[produk_id].configure(text=f"{produk['nama']}\nRp {produk['harga']:,}\nStok: {produk['stok']}")
            
            self.update_struk_ui()

    def update_struk_ui(self):
        # Mengaktifkan edit sementara untuk menulis ulang isi struk
        self.txt_struk.configure(state="normal")
        self.txt_struk.delete("1.0", "end")
        
        # Judul Kolom Struk
        self.txt_struk.insert("end", f"{'Barang':<18} {'Qty':<5} {'Total':<12}\n")
        self.txt_struk.insert("end", "-" * 38 + "\n")
        
        self.total_harga = 0
        for item in self.keranjang.values():
            self.total_harga += item["subtotal"]
            nama_pendek = item["nama"][:16] # Membatasi teks nama barang agar rapi
            self.txt_struk.insert("end", f"{nama_pendek:<18} {str(item['qty'])+'x':<5} Rp{item['subtotal']:,}\n")
        
        # Mengunci kembali teks struk agar tidak bisa diketik manual oleh kasir
        self.txt_struk.configure(state="disabled")
        self.lbl_total.configure(text=f"Total Belanja: Rp {self.total_harga:,}")
        self.hitung_kembalian()

    def hitung_kembalian(self, *args):
        # Mengambil input teks aman dari stringvar
        raw_input = self.entry_bayar.get()
        try:
            uang_bayar = float(raw_input) if raw_input else 0
        except ValueError:
            uang_bayar = 0

        if self.total_harga == 0 and uang_bayar == 0:
            self.lbl_kembalian.configure(text="Uang Kembalian: Rp 0", text_color="#2ecc71")
            return

        if uang_bayar < self.total_harga:
            self.lbl_kembalian.configure(text="Uang pembayaran kurang!", text_color="#e74c3c")
        else:
            kembalian = uang_bayar - self.total_harga
            self.lbl_kembalian.configure(text=f"Uang Kembalian: Rp {int(kembalian):,}", text_color="#2ecc71")

    def reset_transaksi(self):
        # Reset data ke kondisi awal
        self.daftar_produk = [p.copy() for p in self.produk_awal]
        self.keranjang.clear()
        self.entry_bayar.delete(0, "end")
        
        # Reset estetika tombol produk ke stok semula
        for produk in self.daftar_produk:
            self.tombol_produk[produk["id"]].configure(
                text=f"{produk['nama']}\nRp {produk['harga']:,}\nStok: {produk['stok']}",
                state="normal"
            )
        
        self.update_struk_ui()

if __name__ == "__main__":
    app = AplikasiKasir()
    app.mainloop()
