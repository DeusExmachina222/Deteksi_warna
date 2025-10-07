import streamlit as st
import pandas as pd
from PIL import Image
from streamlit_image_coordinates import streamlit_image_coordinates
import numpy as np

# ---- PENGATURAN & KONSTANTA ----
MAX_DISPLAY_WIDTH = 800

# ---- Konfigurasi Halaman Streamlit ----
st.set_page_config(
    page_title="Deteksi & Sampling Warna",
    layout="wide"
)

# ---- UI APLIKASI ----
st.title("🎨 Aplikasi Deteksi & Sampling Warna")
st.markdown(f"Gambar akan ditampilkan dengan lebar maksimal {MAX_DISPLAY_WIDTH}px. Klik di kiri untuk deteksi, gunakan panel kanan untuk sampling.")

uploaded_file = st.file_uploader(
    "Pilih file gambar...", 
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    original_img = Image.open(uploaded_file).convert("RGB")
    
    original_width, original_height = original_img.size
    if original_width > MAX_DISPLAY_WIDTH:
        display_width = MAX_DISPLAY_WIDTH
        aspect_ratio = original_height / original_width
        display_height = int(display_width * aspect_ratio)
        display_img = original_img.resize((display_width, display_height))
    else:
        display_width = original_width
        display_height = original_height
        display_img = original_img
        
    st.info(f"Ukuran asli: {original_width}×{original_height} px. Ditampilkan: {display_width}×{display_height} px.")
    
    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.subheader("Deteksi Warna per Piksel (Klik)")
        coords = streamlit_image_coordinates(display_img, key="local")

        if coords:
            scale_factor = original_width / display_width
            original_x = int(coords['x'] * scale_factor)
            original_y = int(coords['y'] * scale_factor)

            pixel_color = original_img.getpixel((original_x, original_y))
            r, g, b = pixel_color
            hex_color = f'#{r:02x}{g:02x}{b:02x}'
            
            # --- PERUBAHAN UTAMA DI BARIS INI ---
            st.success(f"Warna di posisi asli ({original_x},{original_y}) adalah **RGB: ({r}, {g}, {b})** | **HEX: {hex_color.upper()}**")
            
            st.color_picker("Pratinjau Warna:", value=hex_color, disabled=True)
        else:
            st.info("Klik pada gambar untuk memilih warna.")

    with col2:
        st.subheader("Tabel Sampel Warna")
        img_array = np.array(original_img)
        height, width, _ = img_array.shape
    
        step = st.slider("Ambil sampel warna setiap (pixel):", 10, 200, 50)
        
        coords_list, colors_list, hex_colors_list = [], [], []
        for y in range(0, height, step):
            for x in range(0, width, step):
                coords_list.append((x, y))
                color_tuple = tuple(img_array[y, x])
                colors_list.append(color_tuple)
                hex_colors_list.append("#{0:02x}{1:02x}{2:02x}".format(*color_tuple))
        
        df_long = pd.DataFrame({
            "X": [c[0] for c in coords_list],
            "Y": [c[1] for c in coords_list],
            "RGB": colors_list,
            "HEX": hex_colors_list
        })
        
        st.caption(f"Menampilkan {len(df_long)} sampel warna dari gambar:")
        st.dataframe(df_long, use_container_width=True)
        
        csv = df_long.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download Data Sampel (CSV)", data=csv, file_name="color_samples.csv", mime="text/csv", use_container_width=True)

else:
    st.info("Silakan unggah gambar untuk memulai.")