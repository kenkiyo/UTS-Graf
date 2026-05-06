import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import matplotlib.patches as mpatches
import community.community_louvain as community_louvain
import warnings

warnings.filterwarnings("ignore")

print("🎨 [PROSES] Merakit Visualisasi Graf 'The Masterpiece'...")

# ==========================================
# 1. BACA DATA & KONSTRUKSI GRAF
# ==========================================
df = pd.read_csv('anime_data_clean_joined.csv') 
G = nx.Graph()

for index, row in df.iterrows():
    anime = row['animeTitle']
    G.add_node(anime, type='Anime') # Menyimpan tipe entitas
    
    # Mapping tipe entitas
    attributes = [
        (row.get('genreName', 'Unknown'), 'Genre'),
        (row.get('studioName', 'Unknown'), 'Studio'),
        (row.get('networkName', 'Unknown'), 'Network'),
        (row.get('creatorName', 'Unknown'), 'Creator'),
        (row.get('directorName', 'Unknown'), 'Director')
    ]
    
    for attr_val, attr_type in attributes:
        if pd.notna(attr_val) and str(attr_val).strip() != 'Unknown':
            G.add_node(attr_val, type=attr_type)
            G.add_edge(anime, attr_val)

# ==========================================
# 2. METRIK: UKURAN & WARNA (LOUVAIN)
# ==========================================
centrality = nx.degree_centrality(G)
partition = community_louvain.best_partition(G, random_state=42)
cmap = plt.get_cmap('tab20')

# ==========================================
# 3. KANVAS & LAYOUT
# ==========================================
plt.figure(figsize=(22, 16)) # Kanvas super besar
plt.gcf().set_facecolor('#f9f9f9') # Latar abu-abu sangat muda (elegan)
plt.title("Peta Anatomi Industri Animasi Jepang\n(Multi-Dimensional Knowledge Graph)", fontsize=24, fontweight='bold', pad=25, color='#2c3e50')

print("⚙️ Mengkalkulasi penyebaran titik (Physics Layout)...")
pos = nx.spring_layout(G, k=0.9, iterations=120, seed=42)

# Menggambar Garis (Edges) terlebih dahulu agar berada di belakang Node
nx.draw_networkx_edges(G, pos, alpha=0.15, edge_color='#bdc3c7', width=1.2)

# ==========================================
# 4. MENGGAMBAR NODE BERDASARKAN BENTUK (SHAPE)
# ==========================================
print("🔺 Memetakan bentuk berdasarkan Tipe Entitas...")
shape_mapping = {
    'Anime': 'o',      # Bulat
    'Studio': 's',     # Kotak (Square)
    'Genre': '^',      # Segitiga (Triangle)
    'Network': 'D',    # Wajik (Diamond)
    'Creator': '*',    # Bintang
    'Director': '*'    # Bintang
}

# Kita gambar berulang-ulang untuk setiap bentuk
for ent_type, shape in shape_mapping.items():
    # Kumpulkan node yang tipenya sesuai
    nodes_of_type = [n for n, attr in G.nodes(data=True) if attr.get('type') == ent_type]
    
    if not nodes_of_type: continue
    
    # Tarik ukuran dan warna khusus untuk kelompok ini
    node_sizes = [centrality[n] * 8000 + 50 for n in nodes_of_type] # +50 agar node terkecil tetap terlihat
    node_colors = [cmap(partition[n] % 20) for n in nodes_of_type]
    
    # Gambar kelompok ini
    nx.draw_networkx_nodes(G, pos, nodelist=nodes_of_type, node_size=node_sizes, 
                           node_color=node_colors, node_shape=shape, 
                           alpha=0.9, edgecolors='white', linewidths=1.5)

# ==========================================
# 5. LABELING (HANYA PENGUASA INDUSTRI)
# ==========================================
# Ambil Top 18 entitas paling sentral
top_nodes = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:18]
labels = {n[0]: n[0] for n in top_nodes}

# Geser posisi label ke atas sedikit
pos_labels = {node: [coords[0], coords[1] + 0.035] for node, coords in pos.items()}

# Gambar label dengan desain badge profesional
nx.draw_networkx_labels(G, pos_labels, labels=labels, font_size=11, font_weight='bold', font_color='#1a1a1a', 
                        bbox=dict(facecolor='#ffffff', edgecolor='#dddddd', alpha=0.7, pad=0.4, boxstyle='round,pad=0.3'))

# ==========================================
# 6. MASTER LEGEND (DIBAGI 2 SEGMEN)
# ==========================================
print("📝 Merakit Master Legend...")
legend_handles = []

# --- Segmen 1: Warna Faksi ---
kamus_faksi = {
    2: "Faksi Sastra Klasik (WMT)",
    1: "Faksi Aksi Retro (Tatsunoko)",
    4: "Faksi Mecha & Sci-Fi"
}

# HAPUS fontdict di sini
legend_handles.append(mlines.Line2D([], [], color='none', label='📌 WARNA (KOMUNITAS)'))
for com_id, nama_faksi in kamus_faksi.items():
    warna_faksi = cmap(com_id % 20)
    legend_handles.append(mpatches.Patch(color=warna_faksi, label=f"  {nama_faksi}"))
legend_handles.append(mpatches.Patch(color='#cccccc', label="  Faksi Lainnya"))

# Spasi kosong pemisah legend
legend_handles.append(mlines.Line2D([], [], color='none', label=' '))

# --- Segmen 2: Bentuk Entitas ---
# HAPUS fontdict di sini juga
legend_handles.append(mlines.Line2D([], [], color='none', label='📌 BENTUK (TIPE ENTITAS)'))
legend_handles.append(mlines.Line2D([], [], color='gray', marker='o', linestyle='None', markersize=10, label='  Anime'))
legend_handles.append(mlines.Line2D([], [], color='gray', marker='s', linestyle='None', markersize=10, label='  Studio'))
legend_handles.append(mlines.Line2D([], [], color='gray', marker='^', linestyle='None', markersize=10, label='  Genre'))
legend_handles.append(mlines.Line2D([], [], color='gray', marker='D', linestyle='None', markersize=10, label='  Jaringan TV'))
legend_handles.append(mlines.Line2D([], [], color='gray', marker='*', linestyle='None', markersize=14, label='  Kreator'))

# Pasang Legend Utama
plt.legend(handles=legend_handles, loc='upper right', fontsize=11, framealpha=0.9, edgecolor='#bdc3c7', shadow=True, borderpad=1.5)

# Tambahan teks keterangan ukuran di pojok kiri bawah
plt.text(0.01, 0.01, "Ukuran Node mencerminkan nilai Degree Centrality (Pengaruh).", transform=plt.gca().transAxes, fontsize=11, color='#555555', style='italic')# ==========================================
# 7. PENYELESAIAN
# ==========================================
plt.axis('off')
plt.tight_layout()

file_output = 'visualisasi_anime.png'
plt.savefig(file_output, dpi=300, facecolor='#f9f9f9')
print(f"✅ Visualisasi telah diciptakan: '{file_output}'!")

plt.show()