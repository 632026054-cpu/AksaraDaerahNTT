import streamlit as st
import os
import random
import zipfile
import io
import re
import numpy as np
from PIL import Image
from streamlit_drawable_canvas import st_canvas

# ==========================================
# 1. KONFIGURASI APLIKASI
# ==========================================

st.set_page_config(
    page_title="Aksara Daerah NTT",
    page_icon="✍️",
    layout="wide"
)

st.title("AKSARA DAERAH DI NUSA TENGGARA TIMUR")
st.markdown("""
Aplikasi untuk menggambar, menyimpan, dan menampilkan
aksara daerah Nusa Tenggara Timur.
""")

# ==========================================
# 2. MEMBUAT FOLDER PENYIMPANAN
# ==========================================

FOLDER_TIMUR = "AksaraTimur"
FOLDER_ENDE = "AksaraEnde"

os.makedirs(FOLDER_TIMUR, exist_ok=True)
os.makedirs(FOLDER_ENDE, exist_ok=True)

# ==========================================
# 3. SIDEBAR
# ==========================================

st.sidebar.title("MENU UTAMA")

pilihan_aksara = st.sidebar.selectbox(
    "Pilih Aksara:",
    ["AksaraTimur", "AksaraEnde"]
)

st.sidebar.markdown("---")
st.sidebar.subheader("Contoh Aksara")

if pilihan_aksara == "AksaraTimur":
    gambar_contoh = "AksaraTimur.png"
else:
    gambar_contoh = "AksaraEnde.png"

if os.path.exists(gambar_contoh):
    st.sidebar.image(
        gambar_contoh,
        caption=pilihan_aksara,
        use_container_width=True
    )
else:
    st.sidebar.warning(
        f"Gambar {gambar_contoh} belum tersedia."
    )

# ==========================================
# 4. DOWNLOAD SEMUA GAMBAR DALAM ZIP
# ==========================================

st.sidebar.markdown("---")
st.sidebar.subheader("Download Semua")

def buat_zip():
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(
        zip_buffer, "w", zipfile.ZIP_DEFLATED
    ) as zip_file:

        for folder in [FOLDER_TIMUR, FOLDER_ENDE]:
            for nama_file in os.listdir(folder):
                path_file = os.path.join(folder, nama_file)

                if os.path.isfile(path_file):
                    zip_file.write(
                        path_file,
                        arcname=os.path.join(folder, nama_file)
                    )

    zip_buffer.seek(0)
    return zip_buffer

file_zip = buat_zip()

st.sidebar.download_button(
    label="📥 Download hasil.zip",
    data=file_zip,
    file_name="hasil.zip",
    mime="application/zip",
    use_container_width=True
)

# ==========================================
# 5. MENENTUKAN FOLDER AKTIF
# ==========================================

if pilihan_aksara == "AksaraTimur":
    folder_aktif = FOLDER_TIMUR
else:
    folder_aktif = FOLDER_ENDE

# ==========================================
# 6. MEMBUAT TAB APLIKASI
# ==========================================

tab1, tab2 = st.tabs([
    "✍️ TAB 1 - GAMBAR AKSARA",
    "🖼️ TAB 2 - TAMPILKAN HASIL"
])

# ==========================================
# TAB 1: GAMBAR AKSARA
# ==========================================

with tab1:

    st.header("Gambar Aksara Daerah")

    st.write(
        f"Kategori aksara yang dipilih: **{pilihan_aksara}**"
    )

    daftar_huruf = [
        "a", "i", "u", "e", "o",
        "ba", "bi", "bu", "be", "bo",
        "ca", "ci", "cu", "ce", "co",
        "da", "di", "du", "de", "do",
        "ga", "gi", "gu", "ge", "go",
        "ka", "ki", "ku", "ke", "ko",
        "ma", "mi", "mu", "me", "mo",
        "na", "ni", "nu", "ne", "no",
        "pa", "pi", "pu", "pe", "po",
        "ra", "ri", "ru", "re", "ro",
        "sa", "si", "su", "se", "so",
        "ta", "ti", "tu", "te", "to",
        "wa", "wi", "wu", "we", "wo",
        "ya", "yi", "yu", "ye", "yo"
    ]

    huruf = st.selectbox(
        "Pilih huruf yang akan digambar:",
        daftar_huruf
    )

    st.write("Silakan gambar huruf menggunakan mouse.")

    # Pengaturan ukuran garis
    ketebalan = st.slider(
        "Ketebalan garis:",
        min_value=1,
        max_value=15,
        value=4
    )

    # State untuk reset canvas
    if "reset_canvas" not in st.session_state:
        st.session_state.reset_canvas = 0

    # Membuat canvas
    canvas_result = st_canvas(
        fill_color="rgba(255, 255, 255, 0)",
        stroke_width=ketebalan,
        stroke_color="#000000",
        background_color="#FFFFFF",
        height=400,
        width=700,
        drawing_mode="freedraw",
        key=f"canvas_{st.session_state.reset_canvas}",
        display_toolbar=True
    )

    st.markdown("---")

    col1, col2 = st.columns(2)

    # TOMBOL RESET
    with col1:
        if st.button(
            "🗑️ RESET GAMBAR",
            use_container_width=True
        ):
            st.session_state.reset_canvas += 1
            st.rerun()

    # TOMBOL SIMPAN
    with col2:
        if st.button(
            "💾 SIMPAN GAMBAR",
            use_container_width=True
        ):

            if canvas_result.image_data is not None:

                gambar_array = canvas_result.image_data

                # Mengubah array menjadi gambar PIL
                gambar = Image.fromarray(
                    gambar_array.astype("uint8")
                ).convert("RGB")

                # Membuat nama file aman
                nama_huruf = re.sub(
                    r"[^a-zA-Z0-9_-]",
                    "_",
                    huruf
                )

                # Menentukan nomor urut otomatis
                pola = re.compile(
                    rf"^{re.escape(nama_huruf)}_(\d+)\.png$"
                )

                nomor = 1

                for nama_file in os.listdir(folder_aktif):
                    cocok = pola.match(nama_file)

                    if cocok:
                        nomor = max(
                            nomor,
                            int(cocok.group(1)) + 1
                        )

                nama_file = f"{nama_huruf}_{nomor:03d}.png"

                lokasi_simpan = os.path.join(
                    folder_aktif,
                    nama_file
                )

                gambar.save(lokasi_simpan)

                st.success(
                    f"Gambar berhasil disimpan: {nama_file}"
                )

                st.info(
                    f"Lokasi penyimpanan: {lokasi_simpan}"
                )

            else:
                st.warning("Silakan gambar huruf terlebih dahulu.")

# ==========================================
# TAB 2: TAMPILKAN HASIL
# ==========================================

with tab2:

    st.header("Galeri Hasil Gambar Aksara")

    st.write(
        "Menampilkan gambar aksara yang sudah disimpan."
    )

    # Pilihan folder galeri
    kategori_galeri = st.selectbox(
        "Pilih kategori aksara:",
        ["AksaraTimur", "AksaraEnde"],
        key="kategori_galeri"
    )

    if kategori_galeri == "AksaraTimur":
        folder_galeri = FOLDER_TIMUR
    else:
        folder_galeri = FOLDER_ENDE

    # Mengambil daftar gambar
    daftar_gambar = [
        nama for nama in os.listdir(folder_galeri)
        if nama.lower().endswith(".png")
        and os.path.isfile(os.path.join(folder_galeri, nama))
    ]

    jumlah_tersedia = len(daftar_gambar)

    st.write(
        f"Jumlah gambar tersedia: **{jumlah_tersedia}**"
    )

    # Input jumlah gambar random
    jumlah_random = st.number_input(
        "Masukkan jumlah gambar yang ingin ditampilkan:",
        min_value=1,
        max_value=100,
        value=min(5, max(1, jumlah_tersedia)),
        step=1
    )

    if st.button(
        "🎲 TAMPILKAN GAMBAR RANDOM",
        use_container_width=True
    ):

        if jumlah_tersedia == 0:
            st.warning(
                "Belum ada gambar yang tersimpan."
            )

        else:
            jumlah_tampil = min(
                int(jumlah_random),
                jumlah_tersedia
            )

            gambar_random = random.sample(
                daftar_gambar,
                jumlah_tampil
            )

            st.session_state.hasil_random = (
                kategori_galeri,
                gambar_random
            )

            if jumlah_random > jumlah_tersedia:
                st.warning(
                    f"Jumlah yang diminta {jumlah_random}, "
                    f"tetapi hanya tersedia {jumlah_tersedia} gambar. "
                    "Semua gambar yang tersedia akan ditampilkan."
                )

    # Menampilkan hasil random
    if "hasil_random" in st.session_state:

        kategori_sebelumnya, gambar_random = (
            st.session_state.hasil_random
        )

        if kategori_sebelumnya == kategori_galeri:

            st.markdown("---")
            st.subheader("Hasil Gambar Random")

            kolom = st.columns(3)

            for indeks, nama_gambar in enumerate(gambar_random):

                lokasi_gambar = os.path.join(
                    folder_galeri,
                    nama_gambar
                )

                with kolom[indeks % 3]:
                    st.image(
                        lokasi_gambar,
                        caption=nama_gambar,
                        use_container_width=True
                    )

    # Tombol refresh
    if st.button("🔄 REFRESH GALERI"):
        st.rerun()

# ==========================================
# 7. FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    "<center>AKSARA DAERAH DI NUSA TENGGARA TIMUR"
    "<br> Aplikasi Pembelajaran dan Dokumentasi Aksara Daerah"
    "</center>",
    unsafe_allow_html=True
)
