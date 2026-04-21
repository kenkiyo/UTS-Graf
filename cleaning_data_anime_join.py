import pandas as pd
import numpy as np

print("🚀 [TAHAP 1] Membaca Data Mentah dari Dua Sumber...")
# Membaca kedua file yang sudah berhasil kamu dapatkan
df_wd = pd.read_csv('raw_data_anime.csv')
df_db = pd.read_csv('raw_data_anime_db.csv')

print(f"Total data Wikidata awal: {len(df_wd)} baris")
print(f"Total data DBpedia awal: {len(df_db)} baris")

# 1. Samakan nama kolom DBpedia agar cocok dengan Wikidata
df_db = df_db.rename(columns={
    'animeTitle': 'animeLabel',
    'genreName': 'genreLabel',
    'studioName': 'studioLabel',
    'networkName': 'networkLabel',
    'creatorName': 'creatorLabel',
    'directorName': 'directorLabel'
})

# 2. Bersihkan string kosong menjadi NaN agar terbaca sebagai "bolong"
df_wd.replace('', np.nan, inplace=True)
df_db.replace('', np.nan, inplace=True)

print("\n🔗 [TAHAP 2] Proses Data Joining (Inner Join)...")
# 3. INNER JOIN: Hanya mengambil anime yang ada di KEDUA file!
df_gabungan = pd.merge(df_wd, df_db, on='animeLabel', how='inner', suffixes=('_wd', '_db'))

print(f"Berhasil mengiris {df_gabungan['animeLabel'].nunique()} Judul Anime yang beririsan!")

print("\n✨ [TAHAP 3] Saling Melengkapi Data (Data Imputation)...")
# 4. KUNCI PENILAIAN 30%: Menambal data Wikidata yang bolong menggunakan data DBpedia!
df_final = pd.DataFrame()
df_final['animeTitle'] = df_gabungan['animeLabel']
df_final['genreName'] = df_gabungan['genreLabel_wd'].combine_first(df_gabungan['genreLabel_db'])
df_final['studioName'] = df_gabungan['studioLabel_wd'].combine_first(df_gabungan['studioLabel_db'])
df_final['networkName'] = df_gabungan['networkLabel_wd'].combine_first(df_gabungan['networkLabel_db'])
df_final['creatorName'] = df_gabungan['creatorLabel_wd'].combine_first(df_gabungan['creatorLabel_db'])
df_final['directorName'] = df_gabungan['directorLabel_wd'].combine_first(df_gabungan['directorLabel_db'])

# 5. Sisa data yang memang benar-benar tidak ada di kedua sumber, diisi "Unknown"
df_final = df_final.fillna('Unknown')

# 6. Hapus duplikat
df_final = df_final.drop_duplicates()

print(f"\n✅ [SUKSES BERAT] Dataset Gabungan siap! Total baris: {len(df_final)}")

# Simpan file yang sudah siap dianalisis graf
df_final.to_csv('anime_data_clean_joined.csv', index=False)
print("File 'anime_data_clean_joined.csv' sudah diperbarui dan siap diubah jadi Graf!")