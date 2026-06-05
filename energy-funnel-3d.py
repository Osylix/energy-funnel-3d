import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
import time

# --- Arayüz ve Kök Tema Konfigürasyonu ---

st.set_page_config(layout="wide", initial_sidebar_state="expanded")

# State Management (Durum Yönetimi)
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'
if 'saved_runs' not in st.session_state:
    st.session_state.saved_runs = []
if 'run_counter' not in st.session_state:
    st.session_state.run_counter = 0
if 'history_df' not in st.session_state:
    st.session_state.history_df = pd.DataFrame()
if 'view_mode_selector' not in st.session_state:
    st.session_state.view_mode_selector = "3D Uzay"


def toggle_theme():
    st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'


def clear_history():
    st.session_state.run_counter = 0
    # Sadece Başlangıç Durumu (id=0) vektörlerini bellekte tut
    st.session_state.saved_runs = [run for run in st.session_state.saved_runs if run['id'] == 0]

    if not st.session_state.history_df.empty:
        cols_to_keep = ['Mevcut X [Å]', 'Mevcut Y [Å]', 'Başlangıç ΔG [kcal/mol]']
        st.session_state.history_df = st.session_state.history_df[
            [c for c in cols_to_keep if c in st.session_state.history_df.columns]]


# Yeşilden Maviye Renk Paleti (Derinlik = Mavi, Yükseklik = Yeşil)
custom_colorscale = [
    [0.0, '#08306b'],  # Derin Mavi (Global Minimum)
    [0.3, '#2879b9'],  # Orta Mavi
    [0.6, '#73c476'],  # Orta Yeşil
    [1.0, '#c7e9c0']  # Açık Yeşil (Bariyerler)
]

# CSS Enjeksiyonu ve Kapsamlı Canvas Filtrelemesi
if st.session_state.theme == 'dark':
    css_payload = """
    
    <style>
        .stApp { background-color: #131314; }
        .stApp, p, h1, h2, h3, h4, h5, h6, label, span { color: #E3E3E3 !important; }
        [data-testid="stHeader"] { background-color: rgba(19, 19, 20, 0) !important; }

        input, [data-baseweb="input"], [data-baseweb="base-input"] { 
            background-color: #1E1F20 !important; 
            color: #E3E3E3 !important; 
            border-color: #444444 !important; 
        }
        button { background-color: #1E1F20 !important; color: #E3E3E3 !important; border-color: #444444 !important; }
        button:hover { border-color: #666666 !important; }
        .stSlider div[data-testid="stThumbValue"] { color: #E3E3E3 !important; }

        /* Streamlit Canvas Data Editor / DataFrame Dark Mode Optimizasyonu */
        [data-testid="stDataFrame"] > div {
            filter: invert(0.9) hue-rotate(180deg) contrast(1.2);
        }
        /* Plotly Modebar - Dark Mode */
        .modebar-btn svg { fill: #E3E3E3 !important; }
        .modebar { background-color: rgba(19, 19, 20, 0.5) !important; border-radius: 5px; }
    </style>
    """
    surface_colorscale = custom_colorscale
    axis_color = '#444444'
    text_color = '#E3E3E3'
else:
    css_payload = """
    <style>
        .stApp { background-color: #F0F4F8; }
        .stApp, p, h1, h2, h3, h4, h5, h6, label, span { color: #1E1E1E !important; }
        [data-testid="stHeader"] { background-color: rgba(240, 244, 248, 0) !important; }

        input, [data-baseweb="input"], [data-baseweb="base-input"], [data-testid="stDataFrame"] > div { 
            background-color: #FFFFFF !important; 
            color: #1E1E1E !important; 
            border-color: #CCCCCC !important; 
        }
        button { background-color: #FFFFFF !important; color: #1E1E1E !important; border-color: #CCCCCC !important; }

        [data-testid="stDataFrame"] > div { filter: none; }
        /* Plotly Modebar - Light Mode */
        .modebar-btn svg { fill: #1E1E1E !important; }
        .modebar { background-color: rgba(240, 244, 248, 0.5) !important; border-radius: 5px; }
    </style>
    """
    surface_colorscale = custom_colorscale
    axis_color = '#CCCCCC'
    text_color = '#1E1E1E'

st.markdown(css_payload, unsafe_allow_html=True)

col_title, col_theme = st.columns([5, 1])
with col_title:
    st.title("Konformasyonel Uzay Analizi")
with col_theme:
    st.write("")
    st.button("Tema Değiştir (Global)", on_click=toggle_theme, use_container_width=True)


# --- Matematiksel Modeller ---

def energy_function(x, y, seed, roughness):
    np.random.seed(int(seed))
    z = -20 * np.exp(-((x ** 2) / 8 + (y ** 2) / 8))
    z += roughness * (np.sin(5 * x) * np.cos(5 * y))

    num_local = np.random.randint(20, 40)
    for _ in range(num_local):
        cx, cy = np.random.uniform(-5, 5, 2)
        sig_x, sig_y = np.random.uniform(0.15, 0.6, 2)
        depth = np.random.uniform(1, 6)
        z -= depth * np.exp(-(((x - cx) ** 2) / (2 * sig_x ** 2) + ((y - cy) ** 2) / (2 * sig_y ** 2)))

    z += 0.5 * (x ** 2 + y ** 2)
    return z


def initialize_particles(num_poses, seed_val, roughness_val):
    np.random.seed(int(time.time() * 1000) % 100000)
    x = np.random.uniform(-5, 5, num_poses)
    y = np.random.uniform(-5, 5, num_poses)
    z = np.vectorize(lambda x, y: energy_function(x, y, seed_val, roughness_val))(x, y)

    df = pd.DataFrame({
        'Mevcut X [Å]': x,
        'Mevcut Y [Å]': y,
        'Başlangıç ΔG [kcal/mol]': z
    }, index=[f"Poz {i + 1}" for i in range(num_poses)])

    st.session_state.history_df = df

    # Başlangıç verisinin görsel bellek dizisine enjeksiyonu
    st.session_state.run_counter = 0
    st.session_state.saved_runs = [{
        'id': 0,
        'name': "Başlangıç Durumu",
        'x': x.copy(),
        'y': y.copy(),
        'color': '#FFFFFF'  # Kontrast sağlaması için beyaz
    }]

    return x, y


def get_transparent_layout(x_title, y_title, z_title):
    return dict(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color=text_color),
        scene=dict(
            bgcolor='rgba(0,0,0,0)',
            xaxis=dict(title=x_title, gridcolor=axis_color, zerolinecolor=axis_color, showbackground=False),
            yaxis=dict(title=y_title, gridcolor=axis_color, zerolinecolor=axis_color, showbackground=False),
            zaxis=dict(title=z_title, gridcolor=axis_color, zerolinecolor=axis_color, showbackground=False),
            camera=dict(eye=dict(x=1.3, y=1.3, z=1.0))
        ),
        margin=dict(l=0, r=0, b=0, t=0),
        height=700
    )


history_colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22',
                  '#17becf']

tab1, tab2 = st.tabs(["Sekme 1: Dinamik Monte Carlo Simülasyonu", "Sekme 2: Empirik Yerleştirme (Docking) Verisi"])

# --- SEKME 1: SENTETİK SİMÜLASYON ---
with tab1:
    col_controls1, col_plot1 = st.columns([1, 3])

    with col_controls1:
        st.subheader("Simülasyon Parametreleri")
        seed_val = st.number_input("Harita Seed Değeri:", value=9, step=1, key="t1_seed")
        roughness_val = st.slider("Yüzey Pürüzlülüğü:", min_value=0.0, max_value=5.0, value=2.0, step=0.5,
                                  key="t1_rough")
        num_poses = st.number_input("Başlangıç Poz Sayısı:", value=9, step=5, min_value=1)
        temperature = st.slider("Sıcaklık (RT Katsayısı) [kcal/mol]:", min_value=0.1, max_value=5.0, value=0.6,
                                step=0.1)
        exhaustiveness_ui = st.slider("Exhaustiveness:", min_value=8, max_value=128, value=32, step=8)
        exhaustiveness = exhaustiveness_ui * 150
        st.caption(f"**Aktif İterasyon Hacmi:** {exhaustiveness} adım *(Bağıntı: Exhaustiveness × 150)*")
        step_size = st.slider("Maksimum Adım Büyüklüğü [Å]:", min_value=0.5, max_value=5.0, value=1.0, step=0.5)

        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("Topografyayı Sıfırla", use_container_width=True):
                st.session_state.poses_x, st.session_state.poses_y = initialize_particles(int(num_poses), seed_val,
                                                                                          roughness_val)
                st.session_state.initialized = True
        with col_btn2:
            run_simulation = st.button("Simülasyonu Oynat", type="primary", use_container_width=True)

        st.markdown("---")
        st.subheader("Geçmiş Görselleştirme Yönetimi")

        run_options = [run['name'] for run in st.session_state.saved_runs]
        selected_runs = st.multiselect("Görünür Simülasyon Verileri:", options=run_options, default=run_options)

        st.button("Geçmiş Çizimleri Temizle", on_click=clear_history, use_container_width=True)

    if 'initialized' not in st.session_state or len(st.session_state.get('poses_x', [])) != num_poses:
        st.session_state.poses_x, st.session_state.poses_y = initialize_particles(int(num_poses), seed_val,
                                                                                  roughness_val)
        st.session_state.initialized = True

    grid_resolution = 80
    x_grid = np.linspace(-6, 6, grid_resolution)
    y_grid = np.linspace(-6, 6, grid_resolution)
    X, Y = np.meshgrid(x_grid, y_grid)
    Z = np.vectorize(lambda x, y: energy_function(x, y, seed_val, roughness_val))(X, Y)

    with col_plot1:
    # GÖRSEL SEÇİCİ BURAYA GELMELİ
        view_mode = st.radio(
            "Görünüm Modu:",
            ["3D Uzay", "2D Kontur Haritası"],
            horizontal=True,
            key="view_mode_selector"
        )

        plot_placeholder = st.empty()


        def create_figure1(p_x, p_y):
            fig = go.Figure()

            # Görünüm Modu Kontrolü
            if st.session_state.view_mode_selector == "3D Uzay":
                # 3D Surface Çizimi
                fig.add_trace(go.Surface(z=Z, x=x_grid, y=y_grid, colorscale=surface_colorscale, opacity=0.8, showscale=False))

                # Geçmiş ve Aktif Pozlar (3D Scatter)
                for run in st.session_state.saved_runs:
                    if run['name'] in selected_runs:
                        run_z = np.vectorize(lambda x, y: energy_function(x, y, seed_val, roughness_val))(run['x'], run['y'])
                        fig.add_trace(go.Scatter3d(x=run['x'], y=run['y'], z=run_z, mode='markers',
                                                   marker=dict(size=4, color=run['color'],
                                                               line=dict(color=text_color, width=1)), name=run['name']))

                p_z = np.vectorize(lambda x, y: energy_function(x, y, seed_val, roughness_val))(p_x, p_y)
                fig.add_trace(go.Scatter3d(x=p_x, y=p_y, z=p_z, mode='markers',
                                           marker=dict(size=6, color='red', line=dict(color=text_color, width=1)),
                                           name='Aktif Pozlar'))

                layout_dict = get_transparent_layout('X [Å]', 'Y [Å]', 'Gibbs Enerjisi (ΔG) [kcal/mol]')

            else:
                # 2D Kontur Haritası Çizimi
                fig.add_trace(go.Contour(z=Z, x=x_grid, y=y_grid, colorscale=surface_colorscale, contours_coloring='fill',
                                         showscale=False))

                # Geçmiş ve Aktif Pozlar (2D Scatter)
                for run in st.session_state.saved_runs:
                    if run['name'] in selected_runs:
                        fig.add_trace(go.Scatter(x=run['x'], y=run['y'], mode='markers',
                                                 marker=dict(size=5, color=run['color'], line=dict(color=text_color, width=1)),
                                                 name=run['name']))

                fig.add_trace(go.Scatter(x=p_x, y=p_y, mode='markers',
                                         marker=dict(size=7, color='red', line=dict(color=text_color, width=1)),
                                         name='Aktif Pozlar'))

                # 2D İçin Özel Layout
                layout_dict = {
                    "template": plotly_template if st.session_state.theme == 'dark' else "plotly_white",
                    "xaxis": dict(title='X [Å]', gridcolor=axis_color),
                    "yaxis": dict(title='Y [Å]', gridcolor=axis_color, scaleanchor="x", scaleratio=1),
                    "paper_bgcolor": 'rgba(0,0,0,0)', "plot_bgcolor": 'rgba(0,0,0,0)',
                    "font": dict(color=text_color)
                }

            layout_dict['legend'] = dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
            fig.update_layout(
                template="plotly_dark" if st.session_state.theme == 'dark' else "plotly_white",
                xaxis=dict(title="X [Å]", gridcolor=axis_color),
                yaxis=dict(title="Y [Å]", gridcolor=axis_color, scaleanchor="x", scaleratio=1),
                margin=dict(l=40, r=40, t=40, b=40),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color=text_color)
            )
            return fig

        if not run_simulation:
            fig1 = create_figure1(st.session_state.poses_x, st.session_state.poses_y)
            plot_placeholder.plotly_chart(fig1, use_container_width=True, key="plot_static_initial")

        if run_simulation:
            current_x, current_y = np.copy(st.session_state.poses_x), np.copy(st.session_state.poses_y)
            progress_bar = st.progress(0)
            # Animasyonun tarayıcıyı kilitlemesini önleyen dinamik kare atlama mantığı
            # Bu satır, exhaustiveness her değiştiğinde animasyon hızını otomatik dengeler
            render_freq = max(1, exhaustiveness // 25)
            for iteration in range(exhaustiveness):
                delta_x = np.random.uniform(-step_size, step_size, len(current_x))
                delta_y = np.random.uniform(-step_size, step_size, len(current_y))
                new_x, new_y = np.clip(current_x + delta_x, -6, 6), np.clip(current_y + delta_y, -6, 6)

                current_energy = np.vectorize(lambda x, y: energy_function(x, y, seed_val, roughness_val))(current_x,
                                                                                                           current_y)
                new_energy = np.vectorize(lambda x, y: energy_function(x, y, seed_val, roughness_val))(new_x, new_y)

                delta_e = new_energy - current_energy
                acceptance_prob = np.exp(-delta_e / max(temperature, 0.001))
                random_chance = np.random.rand(len(current_x))

                accept_mask = (delta_e < 0) | (random_chance < acceptance_prob)
                current_x[accept_mask], current_y[accept_mask] = new_x[accept_mask], new_y[accept_mask]

                # Eski sabit değerli koşulu render_freq ile değiştirin
                if iteration % render_freq == 0 or iteration == int(exhaustiveness) - 1:
                    fig1 = create_figure1(current_x, current_y)
                    plot_placeholder.plotly_chart(fig1, use_container_width=True, key=f"plot_anim_iter_{iteration}")

                progress_bar.progress((iteration + 1) / int(exhaustiveness))
                # time.sleep(0.01) satırını tamamen silin (Hesaplama kapasitesini yapay olarak yavaşlatır).

                # --- Simülasyon Sonu Veri Kaydı ---
            st.session_state.poses_x, st.session_state.poses_y = current_x, current_y
            st.session_state.run_counter += 1
            final_energy = np.vectorize(lambda x, y: energy_function(x, y, seed_val, roughness_val))(current_x,
                                                                                                     current_y)

            # DataFrame Güncellemesi
            st.session_state.history_df['Mevcut X [Å]'] = current_x
            st.session_state.history_df['Mevcut Y [Å]'] = current_y
            st.session_state.history_df[f'Simülasyon {st.session_state.run_counter} ΔG'] = final_energy

            st.session_state.saved_runs.append({
                'id': st.session_state.run_counter,
                'name': f"Simülasyon {st.session_state.run_counter}",
                'x': current_x.copy(),
                'y': current_y.copy(),
                'color': history_colors[(st.session_state.run_counter - 1) % len(history_colors)]
            })
            st.rerun()

    # --- Partikül Enerji ve Konum Tablosu ---
    st.markdown("---")
    st.subheader("Partikül Enerji ve Konum İstatistiği")
    st.caption("Her noktanın başlangıç ve simülasyon sonrası ΔG (kcal/mol) evrimi.")
    st.dataframe(st.session_state.history_df.style.format("{:.2f}"), use_container_width=True, height=250)

# --- SEKME 2: EMPİRİK VERİ ---
with tab2:
    col_controls2, col_plot2 = st.columns([1, 3])

    with col_controls2:
        st.subheader("Veri Girişi")

        uploaded_file = st.file_uploader("Yerleştirme (Docking) CSV Dosyasını Yükleyin", type=['csv'])

        if uploaded_file is not None:
            raw_data = pd.read_csv(uploaded_file)
            if 'Num Poses' in raw_data.columns:
                display_data = raw_data.drop(columns=['Num Poses'])
            else:
                display_data = raw_data
        else:
            display_data = pd.DataFrame(
                columns=["Ligand", "Exhaustiveness", "Seed", "Best Score (kcal/mol)", "Status", "Error"])

        edited_df = st.data_editor(display_data, num_rows="dynamic", use_container_width=True)

        st.markdown("---")
        st.subheader("Görselleştirme Parametreleri")
        bg_seed = st.number_input("Arkaplan Harita Seed Değeri:", value=9, step=1, key="t2_seed")
        bg_rough = st.slider("Arkaplan Pürüzlülüğü:", min_value=0.0, max_value=5.0, value=1.0, step=0.5, key="t2_rough")

    with col_plot2:
        Z_bg = np.vectorize(lambda x, y: energy_function(x, y, bg_seed, bg_rough))(X, Y)
        fig2 = go.Figure()

        fig2.add_trace(
            go.Surface(z=Z_bg, x=x_grid, y=y_grid, colorscale=surface_colorscale, opacity=0.4, showscale=False,
                       name="Enerji Yüzeyi"))

        if not edited_df.empty and 'Exhaustiveness' in edited_df.columns and 'Best Score (kcal/mol)' in edited_df.columns:
            valid_df = edited_df.dropna(subset=['Exhaustiveness', 'Best Score (kcal/mol)'])
            unique_exh = valid_df['Exhaustiveness'].unique()

            for i, exh_val in enumerate(unique_exh):
                subset = valid_df[valid_df['Exhaustiveness'] == exh_val]
                np.random.seed(int(exh_val))
                x_synth = np.random.uniform(-4, 4, len(subset))
                y_synth = np.random.uniform(-4, 4, len(subset))
                z_empirical = subset['Best Score (kcal/mol)'].values

                fig2.add_trace(go.Scatter3d(
                    x=x_synth, y=y_synth, z=z_empirical,
                    mode='markers',
                    marker=dict(size=8, color=history_colors[i % len(history_colors)],
                                line=dict(color=text_color, width=1)),
                    name=f'Exhaustiveness: {exh_val}'
                ))

        layout_dict2 = get_transparent_layout('Sentetik X [Å]', 'Sentetik Y [Å]', 'Best Score [kcal/mol]')
        layout_dict2['legend'] = dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
        fig2.update_layout(**layout_dict2)

        st.plotly_chart(fig2, use_container_width=True)
