import pandas as pd
from SPARQLWrapper import SPARQLWrapper, JSON

print("🚀 [PROSES EKSTRAKSI MASIF] Menarik Semua Atribut Anime dari DBpedia...")

sparql = SPARQLWrapper("http://dbpedia.org/sparql")

# Kueri ini menggunakan trik GROUP_CONCAT agar server tidak meledak!
kueri = """
PREFIX dbo: <http://dbpedia.org/ontology/>
PREFIX rdfs: <http://www.w3.org/2000/02/rdf-schema#>

SELECT ?animeTitle 
       (GROUP_CONCAT(DISTINCT ?genreName; separator=", ") AS ?genreList)
       (GROUP_CONCAT(DISTINCT ?studioName; separator=", ") AS ?studioList)
       (GROUP_CONCAT(DISTINCT ?networkName; separator=", ") AS ?networkList)
       (GROUP_CONCAT(DISTINCT ?creatorName; separator=", ") AS ?creatorList)
       (GROUP_CONCAT(DISTINCT ?directorName; separator=", ") AS ?directorList)
WHERE {
  # 1. Ambil entitas Anime dan Judulnya
  ?anime a dbo:Anime ;
         rdfs:label ?animeTitle .
  FILTER(lang(?animeTitle) = "en")

  # 2. Ambil Atribut Lainnya (Gunakan Property Path '/' agar lebih cepat)
  OPTIONAL { ?anime dbo:genre/rdfs:label ?genreName . FILTER(lang(?genreName) = "en") }
  OPTIONAL { ?anime dbo:productionCompany/rdfs:label ?studioName . FILTER(lang(?studioName) = "en") }
  OPTIONAL { ?anime dbo:network/rdfs:label ?networkName . FILTER(lang(?networkName) = "en") }
  OPTIONAL { ?anime dbo:creator/rdfs:label ?creatorName . FILTER(lang(?creatorName) = "en") }
  OPTIONAL { ?anime dbo:director/rdfs:label ?directorName . FILTER(lang(?directorName) = "en") }
}
# KUNCI UTAMA: Kelompokkan berdasarkan Judul agar tidak terjadi Cartesian Explosion
GROUP BY ?animeTitle
LIMIT 5000
"""

sparql.setQuery(kueri)
sparql.setReturnFormat(JSON)

try:
    print("⏳ Menunggu server memproses relasi graf kompleks (tunggu 10-20 detik)...")
    hasil = sparql.query().convert()
    data_list = []
    
    for row in hasil["results"]["bindings"]:
        data_list.append({
            # Ambil datanya, jika kosong biarkan string kosong
            "animeTitle": row.get("animeTitle", {}).get("value", ""),
            "genreName": row.get("genreList", {}).get("value", ""),
            "studioName": row.get("studioList", {}).get("value", ""),
            "networkName": row.get("networkList", {}).get("value", ""),
            "creatorName": row.get("creatorList", {}).get("value", ""),
            "directorName": row.get("directorList", {}).get("value", "")
        })
        
    df = pd.DataFrame(data_list)
    
    if len(df) > 0:
        # Simpan ke CSV
        df.to_csv("raw_data_anime_db.csv", index=False)
        print("\n=======================================================")
        print(f"✅ [SUKSES BERAT!] Berhasil mengekstrak {len(df)} anime dengan SELURUH ATRIBUTNYA!")
        print("File 'raw_data_anime_db.csv' sudah diperbarui secara masif.")
        print("=======================================================")
    else:
        print("\n⚠️ Data kosong. Server mungkin sedang sibuk.")

except Exception as e:
    print(f"\n❌ [GAGAL KONEKSI] Server DBpedia kelelahan. Detail error: {e}")