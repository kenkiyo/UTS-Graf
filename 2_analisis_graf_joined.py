import pandas as pd
import networkx as nx
import community.community_louvain as community_louvain
import os
import random

# ==========================================
# FUNGSI A: MEMBANGUN GRAF (HIGH PERFORMANCE)
# ==========================================
def build_graph(csv_file):
    print("⏳ [PROSES] Merakit Graf dari Data Bersih...")
    
    if not os.path.exists(csv_file):
        raise FileNotFoundError(f"Error: File '{csv_file}' tidak ditemukan!")
        
    df = pd.read_csv(csv_file)
    G = nx.Graph()

    # Menggunakan itertuples() karena jauh lebih cepat daripada iterrows()
    for row in df.itertuples(index=False):
        # Gunakan getattr untuk mengambil nilai berdasarkan nama kolom yang valid
        anime = getattr(row, 'animeTitle')
        G.add_node(anime, type='Anime') 
        
        # Mapping relasi dengan atributnya
        attributes = [
            (getattr(row, 'genreName', 'Unknown'), 'Genre'),
            (getattr(row, 'studioName', 'Unknown'), 'Studio'),
            (getattr(row, 'networkName', 'Unknown'), 'Network'),
            (getattr(row, 'creatorName', 'Unknown'), 'Creator'),
            (getattr(row, 'directorName', 'Unknown'), 'Director')
        ]
        
        for attr_val, attr_type in attributes:
            # Validasi ketat: abaikan nilai kosong (NaN/float) atau 'Unknown'
            if pd.notna(attr_val) and str(attr_val).strip() != 'Unknown':
                G.add_node(attr_val, type=attr_type)
                G.add_edge(anime, attr_val)

    print(f"✅ [SUKSES] Graf Selesai Dirakit! Node: {G.number_of_nodes()} | Edge: {G.number_of_edges()}")
    return G, df

# ==========================================
# FUNGSI B: DEGREE CENTRALITY (ADVANCED INSIGHT)
# ==========================================
def run_degree_centrality(G):
    print("\n📊 --- HASIL DEGREE CENTRALITY ---")
    degree_dict = nx.degree_centrality(G)
    
    # Memisahkan entitas teratas berdasarkan Tipe Node agar insight laporan lebih kaya
    categories = ['Anime', 'Studio', 'Genre', 'Creator']
    
    for category in categories:
        # Filter node berdasarkan kategori
        category_nodes = {n: deg for n, deg in degree_dict.items() if G.nodes[n].get('type') == category}
        if not category_nodes:
            continue
            
        # Urutkan dan ambil top 3
        sorted_nodes = sorted(category_nodes.items(), key=lambda x: x[1], reverse=True)[:3]
        
        print(f"🏆 Top 3 {category} Paling Dominan/Terkoneksi:")
        for node, score in sorted_nodes:
            # Mengkalikan score dengan jumlah total node - 1 untuk mendapatkan jumlah relasi asli (Degree murni)
            koneksi_asli = int(round(score * (G.number_of_nodes() - 1)))
            print(f"   - {node} (Centrality: {score:.4f} | Total Relasi: {koneksi_asli})")

# ==========================================
# FUNGSI C: JACCARD SIMILARITY (SAFE EXECUTION)
# ==========================================
def run_jaccard_similarity(G, anime_A, anime_B):
    # Defensive programming: Cek apakah node benar-benar ada di graf
    if anime_A not in G or anime_B not in G:
        print(f"❌ Peringatan: Salah satu atau kedua anime ('{anime_A}', '{anime_B}') tidak ditemukan di graf.")
        return

    neighbors_A = set(G.neighbors(anime_A))
    neighbors_B = set(G.neighbors(anime_B))
    
    irisan = len(neighbors_A.intersection(neighbors_B))
    gabungan = len(neighbors_A.union(neighbors_B))
    skor_jaccard = irisan / gabungan if gabungan != 0 else 0

    print(f"Membandingkan: '{anime_A}' 🤝 '{anime_B}'")
    print(f"   > Atribut yang sama (Irisan) : {irisan}")
    print(f"   > Total atribut unik (Gabungan): {gabungan}")
    print(f"   🌟 Skor Kemiripan Jaccard: {skor_jaccard:.4f}")

# ==========================================
# FUNGSI D: LOUVAIN METHOD (REPRODUCIBLE)
# ==========================================
def run_louvain_community(G):
    print("\n🌐 --- HASIL LOUVAIN METHOD (COMMUNITY DETECTION) ---")
    
    # Menambahkan random_state agar hasil komunitas konsisten setiap kali di-run
    partition = community_louvain.best_partition(G, random_state=42)
    jumlah_komunitas = len(set(partition.values()))
    
    print(f"Total faksi/subkultur yang terdeteksi: {jumlah_komunitas} Komunitas")

    # Menganalisis 3 komunitas terbesar
    from collections import Counter
    community_counts = Counter(partition.values())
    top_3_communities = [com for com, count in community_counts.most_common(3)]
    
    for target_com in top_3_communities:
        # Ambil anggota komunitas yang tipe nodenya adalah 'Anime'
        anggota_anime = [node for node, com_id in partition.items() 
                         if com_id == target_com and G.nodes[node].get('type') == 'Anime']
        
        print(f"\n📂 Mengintip Komunitas {target_com} (Berisi {len(anggota_anime)} Anime):")
        # Tampilkan maksimal 5 anime sebagai representasi
        for a in anggota_anime[:5]:
            print(f"   - {a}")
        if len(anggota_anime) > 5:
            print("   - ... (dan lainnya)")

# ==========================================
# BLOK EKSEKUSI UTAMA (MAIN ROUTINE)
# ==========================================
if __name__ == "__main__":
    # NAMA FILE WAJIB DISESUAIKAN DENGAN HASIL INTEGRASI TERAKHIRMU
    FILE_DATA = 'anime_data_clean_joined.csv' 
    
    try:
        # 1. Bangun Graf
        Graf_Anime, dataframe = build_graph(FILE_DATA)
        
        # 2. Eksekusi Centrality
        run_degree_centrality(Graf_Anime)
        
        # 3. Eksekusi Similarity (PILIH 3 PASANG ANIME SECARA ACAK)
        print("\n🎲 --- HASIL JACCARD SIMILARITY (3 PASANG ACAK) ---")
        
        # Ambil semua daftar judul anime dari dataframe unik
        semua_judul_anime = dataframe['animeTitle'].unique().tolist()
        
        # Lakukan perulangan sebanyak 3 kali
        for i in range(1, 4):
            # Mengambil 2 judul anime acak yang tidak sama
            pasangan_acak = random.sample(semua_judul_anime, 2)
            anime_tes_1 = pasangan_acak[0]
            anime_tes_2 = pasangan_acak[1]
            
            print(f"\n[Pengujian Acak ke-{i}]")
            run_jaccard_similarity(Graf_Anime, anime_tes_1, anime_tes_2)
        
        # 4. Eksekusi Community Detection
        run_louvain_community(Graf_Anime)
        
        print("\n✨ SEMUA ALGORITMA BERHASIL DIEKSEKUSI TANPA ERROR!")
        
    except Exception as e:
        print(f"\n❌ TERJADI KESALAHAN KRITIKAL: {e}")