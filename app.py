import streamlit as st
import pandas as pd
import numpy as np
import time
import random
from datetime import datetime

# --- Kofigurasi Halaman ---
st.set_page_config(
    page_title="CityShield - Disaster Response",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Simulasi Database (Session State) ---
# Karena ini prototipe tanpa DB eksternal, kita gunakan session_state untuk menyimpan data sementara.

if 'alerts' not in st.session_state:
    # Data awal dummy (Simulasi data yang sudah ada di DB)
    st.session_state['alerts'] = [
        {'id': 101, 'user': 'Warga A', 'type': 'BANJIR', 'lat': -6.1751, 'lon': 106.8650, 'status': 'Open', 'time': '09:00'},
        {'id': 102, 'user': 'Warga B', 'type': 'MEDIS', 'lat': -6.1800, 'lon': 106.8200, 'status': 'Evacuated', 'time': '08:30'},
        {'id': 103, 'user': 'Warga C', 'type': 'RERUNTUHAN', 'lat': -6.1900, 'lon': 106.8300, 'status': 'Open', 'time': '09:15'},
    ]

if 'logistics' not in st.session_state:
    st.session_state['logistics'] = pd.DataFrame({
        'shelter_id': ['Shelter_A1', 'Shelter_A1', 'Shelter_B2', 'Shelter_C3'],
        'item_name': ['Mie Instan', 'Air Mineral', 'Obat Luka', 'Selimut'],
        'quantity': [200, 10, 50, 5],
        'unit': ['Dus', 'Galon', 'Pcs', 'Pcs'],
        'status': ['Aman', 'Kritis', 'Aman', 'Kritis']
    })

# --- Fungsi Utilitas ---

def simulate_mesh_network():
    """Simulasi pengiriman data lewat jaringan Mesh (Estafet)"""
    with st.spinner('Mencari node tetangga (Bluetooth LE)...'):
        time.sleep(1)
    
    mesh_nodes = random.randint(2, 5)
    progress_text = "Relaying packet via Mesh Nodes..."
    my_bar = st.progress(0, text=progress_text)

    for percent_complete in range(100):
        time.sleep(0.01)
        my_bar.progress(percent_complete + 1, text=f"Melompati Node ke-{random.randint(1, mesh_nodes)}...")
    
    my_bar.empty()
    st.toast(f"✅ Data terkirim via {mesh_nodes} hops ke Gateway LoRa terdekat!", icon="📡")

# --- Modul 1: Interface Warga (Citizen App) ---
def render_citizen_ui():
    st.title("📱 Mode Darurat: Warga")
    st.markdown("---")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Status Anda")
        st.info("📡 Terhubung ke Mesh Network (Offline Mode)")
        
        # Tombol SOS Besar
        st.markdown("### KIRIM SINYAL SOS")
        sos_type = st.selectbox("Jenis Bahaya:", ["BANJIR", "RERUNTUHAN", "MEDIS", "KEBAKARAN"])
        
        # Simulasi GPS
        current_lat = -6.2088 + (random.uniform(-0.01, 0.01))
        current_lon = 106.8456 + (random.uniform(-0.01, 0.01))
        
        if st.button("🚨 TEKAN UNTUK BANTUAN 🚨", type="primary", use_container_width=True):
            simulate_mesh_network()
            
            new_alert = {
                'id': len(st.session_state['alerts']) + 101,
                'user': 'Saya (User)',
                'type': sos_type,
                'lat': current_lat,
                'lon': current_lon,
                'status': 'Open',
                'time': datetime.now().strftime("%H:%M")
            }
            st.session_state['alerts'].append(new_alert)
            st.error(f"SOS TERKIRIM! Lokasi: {current_lat:.4f}, {current_lon:.4f}")

        st.markdown("---")
        if st.button("✅ Saya Selamat (Safety Check)", type="secondary", use_container_width=True):
            simulate_mesh_network()
            st.success("Status 'Selamat' telah disebar ke keluarga via Mesh.")

    with col2:
        st.subheader("Peta Evakuasi Offline")
        # Visualisasi Peta Sederhana menggunakan koordinat dummy
        # Dalam realita ini menggunakan Mapbox Offline SDK
        map_data = pd.DataFrame(st.session_state['alerts'])
        st.map(map_data, latitude='lat', longitude='lon', size=20, color='#ff0000')
        st.caption("*Titik merah menunjukkan lokasi bahaya lain di sekitar Anda.*")

# --- Modul 2: Interface Relawan (Rescuer App) ---
def render_rescuer_ui():
    st.title("⛑️ Mode Operasi: Tim SAR")
    st.markdown("---")
    
    # Filter Data
    df_alerts = pd.DataFrame(st.session_state['alerts'])
    open_cases = df_alerts[df_alerts['status'] == 'Open']
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader(f"📋 Misi Aktif ({len(open_cases)})")
        if not open_cases.empty:
            for index, row in open_cases.iterrows():
                with st.expander(f"🆘 {row['type']} - {row['time']} ({row['user']})"):
                    st.write(f"**Koordinat:** {row['lat']}, {row['lon']}")
                    st.write(f"**Jarak:** {random.randint(100, 900)} meter")
                    
                    c1, c2 = st.columns(2)
                    if c1.button("Terima Misi", key=f"accept_{row['id']}"):
                        st.toast("Navigasi dimulai...", icon="🗺️")
                    
                    if c2.button("Tandai Selesai (Evakuasi)", key=f"done_{row['id']}"):
                        # Update status di session state
                        for alert in st.session_state['alerts']:
                            if alert['id'] == row['id']:
                                alert['status'] = 'Evacuated'
                        st.rerun()
        else:
            st.success("Tidak ada panggilan darurat aktif di area ini.")

    with col2:
        st.subheader("Navigasi Taktis")
        st.map(open_cases, latitude='lat', longitude='lon', size=40, color='#ff4b4b')
        st.info("Peta menampilkan zona merah yang belum dievakuasi.")

# --- Modul 3: Command Center (Dashboard) ---
def render_command_center():
    st.title("🏢 CityShield Command Center")
    st.markdown("### Real-time Situational Awareness")
    
    # 1. KPI Metrics
    df = pd.DataFrame(st.session_state['alerts'])
    total_sos = len(df)
    evacuated = len(df[df['status'] == 'Evacuated'])
    pending = total_sos - evacuated
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Sinyal SOS", total_sos, "+2 baru saja")
    m2.metric("Berhasil Dievakuasi", evacuated, "40% rate")
    m3.metric("Menunggu Tim SAR", pending, "-5 (On Progress)", delta_color="inverse")
    m4.metric("Status Mesh Network", "98% Online", "Latency 500ms")
    
    # 2. Peta Sebaran (Heatmap Simulation)
    st.markdown("### 🗺️ Peta Sebaran Insiden")
    st.map(df, latitude='lat', longitude='lon', size=20, color='#0044ff')
    
    # 3. Manajemen Logistik
    st.markdown("### 📦 Manajemen Logistik Posko (Real-time)")
    
    edited_df = st.data_editor(
        st.session_state['logistics'],
        num_rows="dynamic",
        column_config={
            "quantity": st.column_config.NumberColumn(
                "Jumlah Stok",
                help="Stok saat ini di gudang",
                min_value=0,
                step=1,
            ),
            "status": st.column_config.SelectboxColumn(
                "Status",
                options=["Aman", "Menipis", "Kritis"],
                required=True
            )
        },
        use_container_width=True,
        key="logistics_editor"
    )
    
    # Update Session State jika diedit
    st.session_state['logistics'] = edited_df
    
    # Warning jika ada stok kritis
    critical_items = edited_df[edited_df['status'] == 'Kritis']
    if not critical_items.empty:
        st.warning(f"⚠️ PERINGATAN: {len(critical_items)} item logistik dalam status KRITIS! Segera lakukan restock.")
        st.dataframe(critical_items[['shelter_id', 'item_name', 'quantity']])

# --- Main App Routing ---
def main():
    st.sidebar.title("🛡️ CityShield")
    st.sidebar.markdown("**Hyper-Local Disaster Response**")
    
    menu = st.sidebar.radio(
        "Pilih Peran (Role):",
        ["🏠 Menu Utama", "🆘 Warga (Citizen)", "⛑️ Relawan (Rescuer)", "🏢 Command Center"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.caption("Sistem: v1.0 (Prototype)")
    st.sidebar.caption("Mode: Hybrid-Mesh Demo")

    if menu == "🏠 Menu Utama":
        st.title("Selamat Datang di CityShield")
        st.image("https://images.unsplash.com/photo-1599236712368-245c380b263e?auto=format&fit=crop&q=80&w=1000", caption="Disaster Response Network")
        st.markdown("""
        ### Sistem Tanggap Darurat Terpadu
        Silakan pilih peran Anda di sidebar sebelah kiri untuk simulasi:
        
        1. **Warga**: Gunakan saat keadaan darurat untuk mengirim SOS tanpa internet.
        2. **Relawan**: Untuk menerima tugas evakuasi dan navigasi.
        3. **Command Center**: Untuk pemantauan strategis dan logistik.
        
        *Sistem ini menggunakan simulasi Mobile Ad-Hoc Network (MANET) pada backend.*
        """)
        
    elif menu == "🆘 Warga (Citizen)":
        render_citizen_ui()
        
    elif menu == "⛑️ Relawan (Rescuer)":
        render_rescuer_ui()
        
    elif menu == "🏢 Command Center":
        render_command_center()

if __name__ == "__main__":
    main()
