import pandas as pd
import numpy as np

print("Memulai pembersihan data raksasa dari Wikidata...")

# 1. Baca data mentah
df = pd.read_csv('raw_data_anime.csv')
print(f"Data awal ditarik: {len(df)} baris")

# 2. Pastikan sel yang kosong benar-benar terdeteksi sebagai NaN
df.replace('', np.nan, inplace=True)

# 3. Hapus baris jika Judul atau Genre kosong (Pondasi graf)
df = df.dropna(subset=['animeLabel', 'genreLabel'])

# 4. Isi kolom opsional yang bolong dengan "Unknown"
kolom_opsional = ['studioLabel', 'networkLabel', 'creatorLabel', 'directorLabel']
for col in kolom_opsional:
    if col in df.columns:
        df[col] = df[col].fillna('Unknown')
    else:
        df[col] = 'Unknown'

# 5. Hapus duplikat murni
df = df.drop_duplicates()

# 6. Ganti nama kolom agar COCOK dengan script Tahap 3 (Algoritma Graf Harya)
df = df.rename(columns={
    'animeLabel': 'animeTitle',
    'genreLabel': 'genreName',
    'studioLabel': 'studioName',
    'networkLabel': 'networkName',
    'creatorLabel': 'creatorName',
    'directorLabel': 'directorName'
})

# 7. Simpan file bersih
df.to_csv('anime_data_clean.csv', index=False)
print(f"BIM SALABIM! Data bersih berhasil disiapkan.")
print(f"Total baris valid yang siap masuk Graf: {len(df)} baris!")