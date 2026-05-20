import datetime

# Database barang mini market (ID: [Nama, Harga, Stok])
produk = {
    "001": {"nama": "Aqua 600ml", "harga": 3500, "stok": 50},
    "002": {"nama": "Indomie Goreng", "harga": 3100, "stok": 100},
    "003": {"nama": "Roti Tawar Sari", "harga": 15000, "stok": 15},
    "004": {"nama": "Susu UHT Ultra 250ml", "harga": 6500, "stok": 30},
    "005": {"nama": "Chitato Lay's", "harga": 11500, "stok": 20}
}

def tampilkan_produk():
    print("\n================ DAFTAR BARANG ================")
    print(f"{'ID':<5} | {'Nama Barang':<22} | {'Harga':<10} | {'Stok':<5}")
    print("-" * 50)
    for kode, info in produk.items():
        print(f"{kode:<5} | {info['nama']:<22} | Rp{info['harga']:<8} | {info['stok']:<5}")
    print("===============================================")

def transaksi():
    keranjang = {}
    total_bayar = 0

    while True:
        tampilkan_produk()
        kode = input("\nMasukkan ID Barang (atau ketik 'selesai' untuk bayar): ").strip()
        
        if kode.lower() == 'selesai':
            if not keranjang:
                print("Keranjang masih kosong!")
                continue
            break
        
        if kode in produk:
            if produk[kode]['stok'] <= 0:
                print("❌ Stok barang ini habis!")
                continue
                
            try:
                jumlah = int(input(f"Masukkan jumlah untuk {produk[kode]['nama']}: "))
                if jumlah <= 0:
                    print("❌ Jumlah harus lebih dari 0!")
                    continue
                if jumlah > produk[kode]['stok']:
                    print(f"❌ Stok tidak cukup! Sisa stok: {produk[kode]['stok']}")
                    continue
                
                # Update stok sementara dan keranjang
                produk[kode]['stok'] -= jumlah
                if kode in keranjang:
                    keranjang[kode]['jumlah'] += jumlah
                else:
                    keranjang[kode] = {'nama': produk[kode]['nama'], 'harga': produk[kode]['harga'], 'jumlah': jumlah}
                
                total_bayar += produk[kode]['harga'] * jumlah
                print(f"✅ {produk[kode]['nama']} ({jumlah} pcs) berhasil ditambahkan.")
            
            except ValueError:
                print("❌ Masukkan angka yang valid!")
        else:
            print("❌ ID Barang tidak ditemukan!")

    # Proses Pembayaran
    print(f"\nTotal yang harus dibayar: Rp{total_bayar:,}")
    while True:
        try:
            bayar = int(input("Masukkan nominal uang pembayaran: Rp"))
            if bayar < total_bayar:
                print(f"❌ Uang tidak cukup! Kurang Rp{total_bayar - bayar:,}")
            else:
                kembalian = bayar - total_bayar
                cetak_struk(keranjang, total_bayar, bayar, kembalian)
                break
        except ValueError:
            print("❌ Masukkan nominal angka yang valid!")

def cetak_struk(keranjang, total, bayar, kembalian):
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("\n" + "="*40)
    print("           MINI MARKET GEMINI           ")
    print("        Jl. Raya Teknologi No. 45       ")
    print(f" Waktu : {waktu}")
    print("="*40)
    print(f"{'Barang':<18} {'Qty':<4} {'Harga':<8} {'Total':<8}")
    print("-"*40)
    
    for kode, item in keranjang.items():
        subtotal = item['harga'] * item['jumlah']
        print(f"{item['nama'][:18]:<18} {item['jumlah']:<4} {item['harga']:<8} {subtotal:<8}")
        
    print("-"*40)
    print(f"TOTAL BAALANJA : Rp{total:,}")
    print(f"TUNAI          : Rp{bayar:,}")
    print(f"KEMBALIAN      : Rp{kembalian:,}")
    print("="*40)
    print("    Terima Kasih Telah Berbelanja!   ")
    print("="*40 + "\n")

# Main Program Loop
if __name__ == "__main__":
    print("Selamat Datang di Sistem Kasir Mini Market")
    while True:
        pilihan = input("Ketik '1' untuk Transaksi Baru, atau 'q' untuk Keluar: ").strip()
        if pilihan == '1':
            transaksi()
        elif pilihan.lower() == 'q':
            print("Terima kasih! Sampai jumpa.")
            break
        else:
            print("Pilihan tidak valid.")
