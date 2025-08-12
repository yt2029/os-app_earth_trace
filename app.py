import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from skyfield.api import load, EarthSatellite, wgs84
from skyfield.framelib import itrs
from sgp4.api import Satrec
from datetime import datetime, timedelta
import math
from PIL import Image
import os

# 多言語対応用の文字列辞書
STRINGS = {
    "ja": {
        "title": "Earth Trace Lab - 衛星の軌跡を学ぼう",
        "tab_learn": "学ぶ",
        "tab_explore": "ためす",
        "language": "言語",
        "sidebar_title": "Earth Trace Lab",
        "learn_title": "🌍 Earth Trace (グラウンドトラック) について",
        "learn_intro": """
        **Earth Trace（グラウンドトラック）**とは、人工衛星が地球の上空を飛んでいるとき、
        その衛星の真下の地表の点が時間とともに描く軌跡のことです。
        
        衛星は地球の周りを回っていますが、地球も自転しているため、
        地表から見ると衛星の通る道は毎回違って見えます。
        """,
        "terms_title": "📚 重要な用語",
        "term_rotation": "**地球自転**: 地球が1日に1回、自分でくるくる回ること",
        "term_inclination": "**軌道傾斜角**: 衛星の軌道が赤道となす角度",
        "term_raan": "**昇交点赤経 (RAAN)**: 軌道が赤道を北向きに横切る点の位置",
        "term_period": "**周期**: 衛星が地球を1周するのにかかる時間",
        "term_subsatellite": "**サブサテライト点**: 衛星の真下の地表の点",
        "references_title": "📖 参考リンク",
        "references": """
        - [NASA - Satellite Orbits](https://earthobservatory.nasa.gov/features/OrbitsCatalog) - 軌道の基礎知識
        - [JAXA - 宇宙ステーション・きぼう](https://humans-in-space.jaxa.jp/iss/) - 国際宇宙ステーションについて
        - [NASA - Ground Track Tutorial](https://www.nasa.gov/audience/foreducators/index.html) - 教育向け資料
        - [JAXA - 宇宙教育センター](https://edu.jaxa.jp/) - 子ども向け宇宙教育
        """,
        "input_method": "入力方式",
        "manual_input": "手動入力",
        "tle_input": "TLE入力",
        "preset_orbits": "プリセット軌道",
        "preset_leo": "LEO (ISS風) - 400km",
        "preset_sso": "SSO (太陽同期) - 700km",
        "preset_meo": "MEO (中軌道) - 20000km",
        "preset_gto": "GTO (静止遷移)",
        "preset_geo": "GEO (静止軌道)",
        "preset_molniya": "Molniya (高離心率)",
        "altitude": "高度",
        "altitude_help": "地表からの高さ（キロメートル）",
        "inclination": "軌道傾斜角",
        "inclination_help": "赤道となす角度（度）",
        "raan": "昇交点赤経 (RAAN)",
        "raan_help": "軌道が赤道を北向きに横切る点の位置（度）",
        "eccentricity": "離心率",
        "eccentricity_help": "軌道の楕円の度合い（0=円、1に近いほど細長い）",
        "arg_perigee": "近地点引数 (ω)",
        "arg_perigee_help": "軌道の向き（度）",
        "true_anomaly": "真近点離角 (ν)",
        "true_anomaly_help": "衛星の現在位置（度）",
        "tle_line1": "TLE 1行目",
        "tle_line2": "TLE 2行目",
        "tle_help": "Two-Line Element形式の軌道要素データ",
        "analysis_window": "解析時間",
        "analysis_window_help": "シミュレーション時間（時間）",
        "time_step": "時間刻み",
        "time_step_help": "計算の時間間隔（秒）",
        "calculate": "計算する",
        "reset": "リセット",
        "visualization": "可視化",
        "3d_earth": "3D地球と軌道",
        "2d_map": "2D世界地図",
        "orbital_info": "軌道情報",
        "period": "軌道周期",
        "ground_speed": "地上速度",
        "max_latitude": "最大緯度",
        "satellite": "衛星",
        "ground_track": "地上軌跡",
        "orbit": "軌道",
        "error_title": "エラー",
        "error_tle": "TLEの形式が正しくありません。2行の文字列を入力してください。",
        "error_calculation": "計算中にエラーが発生しました。入力値を確認してください。",
        "error_altitude": "高度は100km以上にしてください。",
        "error_eccentricity": "離心率は0以上1未満にしてください。",
        "units_km": "km",
        "units_deg": "度",
        "units_min": "分",
        "units_km_s": "km/s"
    },
    "en": {
        "title": "Earth Trace Lab - Learn Satellite Tracks",
        "tab_learn": "Learn",
        "tab_explore": "Explore",
        "language": "Language",
        "sidebar_title": "Earth Trace Lab",
        "learn_title": "🌍 About Earth Trace (Ground Track)",
        "learn_intro": """
        **Earth Trace (Ground Track)** is the path traced by the point on Earth's surface 
        directly below a satellite as it orbits.
        
        While satellites orbit around Earth, Earth itself rotates, 
        so the ground track appears different each orbit when viewed from the surface.
        """,
        "terms_title": "📚 Important Terms",
        "term_rotation": "**Earth Rotation**: Earth spins once per day on its axis",
        "term_inclination": "**Orbital Inclination**: Angle between orbit and equator",
        "term_raan": "**RAAN**: Position where orbit crosses equator northward",
        "term_period": "**Period**: Time for satellite to complete one orbit",
        "term_subsatellite": "**Subsatellite Point**: Point on Earth directly below satellite",
        "references_title": "📖 References",
        "references": """
        - [NASA - Satellite Orbits](https://earthobservatory.nasa.gov/features/OrbitsCatalog) - Orbit fundamentals
        - [JAXA - International Space Station](https://humans-in-space.jaxa.jp/en/) - About ISS
        - [NASA - Ground Track Tutorial](https://www.nasa.gov/audience/foreducators/index.html) - Educational resources
        - [JAXA - Space Education Center](https://edu.jaxa.jp/en/) - Space education for kids
        """,
        "input_method": "Input Method",
        "manual_input": "Manual Input",
        "tle_input": "TLE Input",
        "preset_orbits": "Preset Orbits",
        "preset_leo": "LEO (ISS-like) - 400km",
        "preset_sso": "SSO (Sun-Synchronous) - 700km",
        "preset_meo": "MEO (Medium Orbit) - 20000km",
        "preset_gto": "GTO (Geostationary Transfer)",
        "preset_geo": "GEO (Geostationary)",
        "preset_molniya": "Molniya (High Eccentricity)",
        "altitude": "Altitude",
        "altitude_help": "Height above Earth's surface (kilometers)",
        "inclination": "Inclination",
        "inclination_help": "Angle with equator (degrees)",
        "raan": "RAAN",
        "raan_help": "Right Ascension of Ascending Node (degrees)",
        "eccentricity": "Eccentricity",
        "eccentricity_help": "Orbit shape (0=circle, closer to 1=more elliptical)",
        "arg_perigee": "Argument of Perigee (ω)",
        "arg_perigee_help": "Orbit orientation (degrees)",
        "true_anomaly": "True Anomaly (ν)",
        "true_anomaly_help": "Satellite position (degrees)",
        "tle_line1": "TLE Line 1",
        "tle_line2": "TLE Line 2",
        "tle_help": "Two-Line Element orbital data",
        "analysis_window": "Analysis Duration",
        "analysis_window_help": "Simulation time (hours)",
        "time_step": "Time Step",
        "time_step_help": "Calculation interval (seconds)",
        "calculate": "Calculate",
        "reset": "Reset",
        "visualization": "Visualization",
        "3d_earth": "3D Earth and Orbit",
        "2d_map": "2D World Map",
        "orbital_info": "Orbital Information",
        "period": "Orbital Period",
        "ground_speed": "Ground Speed",
        "max_latitude": "Maximum Latitude",
        "satellite": "Satellite",
        "ground_track": "Ground Track",
        "orbit": "Orbit",
        "error_title": "Error",
        "error_tle": "Invalid TLE format. Please enter two lines of TLE data.",
        "error_calculation": "Calculation error. Please check input values.",
        "error_altitude": "Altitude must be at least 100 km.",
        "error_eccentricity": "Eccentricity must be between 0 and 1.",
        "units_km": "km",
        "units_deg": "degrees",
        "units_min": "minutes",
        "units_km_s": "km/s"
    }
}

def get_text(key, lang="ja"):
    """多言語対応のテキスト取得関数"""
    return STRINGS.get(lang, STRINGS["ja"]).get(key, key)

def get_preset_orbits():
    """プリセット軌道のパラメータを返す"""
    return {
        "LEO_ISS": {
            "altitude": 400,
            "inclination": 51.6,
            "raan": 0,
            "eccentricity": 0.0,
            "arg_perigee": 0,
            "true_anomaly": 0
        },
        "SSO": {
            "altitude": 700,
            "inclination": 98,
            "raan": 0,
            "eccentricity": 0.0,
            "arg_perigee": 0,
            "true_anomaly": 0
        },
        "MEO": {
            "altitude": 20000,
            "inclination": 56,
            "raan": 0,
            "eccentricity": 0.0,
            "arg_perigee": 0,
            "true_anomaly": 0
        },
        "GTO": {
            "altitude": 35786,
            "inclination": 7,
            "raan": 0,
            "eccentricity": 0.73,
            "arg_perigee": 180,
            "true_anomaly": 0
        },
        "GEO": {
            "altitude": 35786,
            "inclination": 0,
            "raan": 0,
            "eccentricity": 0.0,
            "arg_perigee": 0,
            "true_anomaly": 0
        },
        "MOLNIYA": {
            "altitude": 39000,
            "inclination": 63.4,
            "raan": 0,
            "eccentricity": 0.74,
            "arg_perigee": 270,
            "true_anomaly": 0
        }
    }

@st.cache_data
def compute_ground_track_from_elements(altitude_km, inclination_deg, raan_deg, 
                                      eccentricity, arg_perigee_deg, true_anomaly_deg,
                                      duration_hours, time_step_seconds):
    """ケプラー要素から地上軌跡を計算（簡易2体問題）"""
    
    # 地球の定数
    RE = 6371.0  # 地球半径 km
    MU = 398600.4418  # 地球の重力定数 km^3/s^2
    
    # 軌道要素から軌道パラメータを計算
    a = RE + altitude_km  # 長半径
    n = math.sqrt(MU / a**3)  # 平均運動
    period_seconds = 2 * math.pi / n
    
    # 時間配列の生成
    num_points = int(duration_hours * 3600 / time_step_seconds)
    times = np.linspace(0, duration_hours * 3600, num_points)
    
    # 地球の自転角速度 (rad/s)
    omega_earth = 2 * math.pi / 86400
    
    lats = []
    lons = []
    alts = []
    x_eci = []
    y_eci = []
    z_eci = []
    
    for t in times:
        # 簡易的な円軌道近似での位置計算
        M = n * t + np.radians(true_anomaly_deg)  # 平均近点角
        
        # 離心率が小さい場合の近似
        if eccentricity < 0.1:
            E = M + eccentricity * np.sin(M)  # 離心近点角
        else:
            E = M  # さらに簡略化
            
        # 真近点角
        nu = 2 * np.arctan2(np.sqrt(1 + eccentricity) * np.sin(E/2),
                            np.sqrt(1 - eccentricity) * np.cos(E/2))
        
        # 軌道面内での位置
        r = a * (1 - eccentricity**2) / (1 + eccentricity * np.cos(nu))
        
        # 軌道面内座標
        x_orbital = r * np.cos(nu)
        y_orbital = r * np.sin(nu)
        
        # ECI座標系への変換
        inc = np.radians(inclination_deg)
        raan = np.radians(raan_deg)
        omega = np.radians(arg_perigee_deg)
        
        # 回転行列の適用
        x = (np.cos(raan) * np.cos(omega) - np.sin(raan) * np.sin(omega) * np.cos(inc)) * x_orbital + \
            (-np.cos(raan) * np.sin(omega) - np.sin(raan) * np.cos(omega) * np.cos(inc)) * y_orbital
        y = (np.sin(raan) * np.cos(omega) + np.cos(raan) * np.sin(omega) * np.cos(inc)) * x_orbital + \
            (-np.sin(raan) * np.sin(omega) + np.cos(raan) * np.cos(omega) * np.cos(inc)) * y_orbital
        z = np.sin(omega) * np.sin(inc) * x_orbital + np.cos(omega) * np.sin(inc) * y_orbital
        
        x_eci.append(x / RE)  # 正規化
        y_eci.append(y / RE)
        z_eci.append(z / RE)
        
        # 地理座標への変換
        lon_rad = np.arctan2(y, x) - omega_earth * t
        lat_rad = np.arcsin(z / r)
        
        # 度に変換
        lat = np.degrees(lat_rad)
        lon = np.degrees(lon_rad)
        
        # 経度を-180〜180の範囲に正規化
        while lon > 180:
            lon -= 360
        while lon < -180:
            lon += 360
            
        lats.append(lat)
        lons.append(lon)
        alts.append(r - RE)
    
    # 軌道情報の計算
    period_minutes = period_seconds / 60
    ground_speed = 2 * math.pi * RE * np.cos(np.radians(inclination_deg)) / period_seconds
    max_latitude = min(inclination_deg, 90)
    
    return {
        'lats': lats,
        'lons': lons,
        'alts': alts,
        'x_eci': x_eci,
        'y_eci': y_eci,
        'z_eci': z_eci,
        'period_minutes': period_minutes,
        'ground_speed': ground_speed,
        'max_latitude': max_latitude
    }

@st.cache_data
def compute_ground_track_from_tle(tle_line1, tle_line2, duration_hours, time_step_seconds):
    """TLEから地上軌跡を計算"""
    try:
        # TLEから衛星オブジェクトを作成
        ts = load.timescale()
        satellite = EarthSatellite(tle_line1, tle_line2, 'Satellite', ts)
        
        # 時刻配列の生成
        start_time = ts.now()
        num_points = int(duration_hours * 3600 / time_step_seconds)
        times = [start_time + timedelta(seconds=i*time_step_seconds) 
                for i in range(num_points)]
        
        lats = []
        lons = []
        alts = []
        x_eci = []
        y_eci = []
        z_eci = []
        
        RE = 6371.0  # 地球半径 km
        
        for t in times:
            # 衛星の位置を計算
            geocentric = satellite.at(t)
            subpoint = wgs84.subpoint(geocentric)
            
            # 地理座標
            lats.append(subpoint.latitude.degrees)
            lons.append(subpoint.longitude.degrees)
            alts.append(subpoint.elevation.km)
            
            # ECI座標（正規化）
            position = geocentric.position.km
            x_eci.append(position[0] / RE)
            y_eci.append(position[1] / RE)
            z_eci.append(position[2] / RE)
        
        # 軌道情報の計算
        model = satellite.model
        n = model.no_kozai  # 平均運動 (rad/min)
        period_minutes = 2 * math.pi / n
        inclination_deg = np.degrees(model.inclo)
        ground_speed = 2 * math.pi * RE / (period_minutes * 60)
        max_latitude = min(inclination_deg, 90)
        
        return {
            'lats': lats,
            'lons': lons,
            'alts': alts,
            'x_eci': x_eci,
            'y_eci': y_eci,
            'z_eci': z_eci,
            'period_minutes': period_minutes,
            'ground_speed': ground_speed,
            'max_latitude': max_latitude
        }
    except Exception as e:
        st.error(f"TLE解析エラー: {str(e)}")
        return None

def plot_3d_earth_and_orbit(track_data, lang="ja"):
    """3D地球と軌道の可視化"""
    fig = go.Figure()
    
    # 地球を球として表示
    u, v = np.mgrid[0:2*np.pi:100j, 0:np.pi:50j]
    x = np.cos(u) * np.sin(v)
    y = np.sin(u) * np.sin(v)
    z = np.cos(v)
    
    fig.add_trace(go.Surface(
        x=x, y=y, z=z,
        colorscale=[[0, '#1E90FF'], [1, '#1E90FF']],
        showscale=False,
        opacity=0.5,
        name=get_text("3d_earth", lang)
    ))
    
    # 軌道の表示
    fig.add_trace(go.Scatter3d(
        x=track_data['x_eci'],
        y=track_data['y_eci'],
        z=track_data['z_eci'],
        mode='lines',
        line=dict(color='red', width=3),
        name=get_text("orbit", lang)
    ))
    
    # 衛星の現在位置
    fig.add_trace(go.Scatter3d(
        x=[track_data['x_eci'][-1]],
        y=[track_data['y_eci'][-1]],
        z=[track_data['z_eci'][-1]],
        mode='markers',
        marker=dict(size=8, color='yellow'),
        name=get_text("satellite", lang)
    ))
    
    # 地上軌跡の投影
    ground_x = [np.cos(np.radians(lon)) * np.cos(np.radians(lat)) 
                for lat, lon in zip(track_data['lats'], track_data['lons'])]
    ground_y = [np.sin(np.radians(lon)) * np.cos(np.radians(lat))
                for lat, lon in zip(track_data['lats'], track_data['lons'])]
    ground_z = [np.sin(np.radians(lat)) for lat in track_data['lats']]
    
    fig.add_trace(go.Scatter3d(
        x=ground_x,
        y=ground_y,
        z=ground_z,
        mode='lines',
        line=dict(color='lightgreen', width=2),
        name=get_text("ground_track", lang)
    ))
    
    fig.update_layout(
        scene=dict(
            xaxis=dict(showgrid=False, showticklabels=False, title=''),
            yaxis=dict(showgrid=False, showticklabels=False, title=''),
            zaxis=dict(showgrid=False, showticklabels=False, title=''),
            aspectmode='cube'
        ),
        showlegend=True,
        height=500,
        margin=dict(l=0, r=0, t=0, b=0)
    )
    
    return fig

def plot_2d_ground_track(track_data, lang="ja"):
    """2D世界地図上の地上軌跡"""
    
    # 日付変更線をまたぐ処理
    lons = track_data['lons']
    lats = track_data['lats']
    
    # 軌跡を分割
    segments = []
    current_segment_lons = []
    current_segment_lats = []
    
    for i in range(len(lons)):
        if i > 0 and abs(lons[i] - lons[i-1]) > 180:
            # 日付変更線をまたいだ
            if current_segment_lons:
                segments.append((current_segment_lons, current_segment_lats))
            current_segment_lons = [lons[i]]
            current_segment_lats = [lats[i]]
        else:
            current_segment_lons.append(lons[i])
            current_segment_lats.append(lats[i])
    
    if current_segment_lons:
        segments.append((current_segment_lons, current_segment_lats))
    
    # プロット作成
    fig = go.Figure()
    
    # 各セグメントを描画
    for seg_lons, seg_lats in segments:
        fig.add_trace(go.Scattergeo(
            lon=seg_lons,
            lat=seg_lats,
            mode='lines',
            line=dict(width=2, color='red'),
            showlegend=False
        ))
    
    # サブサテライト点
    fig.add_trace(go.Scattergeo(
        lon=lons[::10],  # 間引いて表示
        lat=lats[::10],
        mode='markers',
        marker=dict(size=3, color='yellow', opacity=0.5),
        name=get_text("subsatellite_point", lang) if lang == "ja" else "Subsatellite Points"
    ))
    
    # 最新位置
    fig.add_trace(go.Scattergeo(
        lon=[lons[-1]],
        lat=[lats[-1]],
        mode='markers',
        marker=dict(size=10, color='red'),
        name=get_text("satellite", lang)
    ))
    
    fig.update_layout(
        geo=dict(
            projection_type='equirectangular',
            showland=True,
            landcolor='rgb(243, 243, 243)',
            coastlinecolor='rgb(204, 204, 204)',
            showocean=True,
            oceancolor='rgb(200, 220, 250)',
            showlakes=True,
            lakecolor='rgb(200, 220, 250)',
            showcountries=True,
            countrycolor='rgb(204, 204, 204)'
        ),
        height=400,
        margin=dict(l=0, r=0, t=0, b=0)
    )
    
    return fig

def render_learning_tab(lang):
    """学習タブの内容を表示"""
    st.header(get_text("learn_title", lang))
    st.markdown(get_text("learn_intro", lang))
    
    st.subheader(get_text("terms_title", lang))
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("- " + get_text("term_rotation", lang))
        st.markdown("- " + get_text("term_inclination", lang))
        st.markdown("- " + get_text("term_raan", lang))
    
    with col2:
        st.markdown("- " + get_text("term_period", lang))
        st.markdown("- " + get_text("term_subsatellite", lang))
    
    st.subheader(get_text("references_title", lang))
    st.markdown(get_text("references", lang))

def render_explore_tab(lang):
    """探索タブの内容を表示"""
    
    col_left, col_right = st.columns([1, 2])
    
    with col_left:
        st.subheader(get_text("preset_orbits", lang))
        
        # プリセットボタン
        presets = get_preset_orbits()
        
        if st.button(get_text("preset_leo", lang)):
            st.session_state.update(presets["LEO_ISS"])
            
        if st.button(get_text("preset_sso", lang)):
            st.session_state.update(presets["SSO"])
            
        if st.button(get_text("preset_meo", lang)):
            st.session_state.update(presets["MEO"])
            
        if st.button(get_text("preset_gto", lang)):
            st.session_state.update(presets["GTO"])
            
        if st.button(get_text("preset_geo", lang)):
            st.session_state.update(presets["GEO"])
            
        if st.button(get_text("preset_molniya", lang)):
            st.session_state.update(presets["MOLNIYA"])
        
        st.divider()
        
        # 入力方式選択
        input_method = st.radio(
            get_text("input_method", lang),
            [get_text("manual_input", lang), get_text("tle_input", lang)],
            key="input_method_radio"
        )
        
        if input_method == get_text("manual_input", lang):
            # 手動入力フォーム
            altitude = st.number_input(
                f"{get_text('altitude', lang)} ({get_text('units_km', lang)})",
                min_value=100.0,
                max_value=50000.0,
                value=float(st.session_state.get('altitude', 400)),
                step=10.0,
                help=get_text("altitude_help", lang)
            )
            
            inclination = st.number_input(
                f"{get_text('inclination', lang)} ({get_text('units_deg', lang)})",
                min_value=0.0,
                max_value=180.0,
                value=float(st.session_state.get('inclination', 51.6)),
                step=0.1,
                help=get_text("inclination_help", lang)
            )
            
            raan = st.number_input(
                f"{get_text('raan', lang)} ({get_text('units_deg', lang)})",
                min_value=0.0,
                max_value=360.0,
                value=float(st.session_state.get('raan', 0)),
                step=1.0,
                help=get_text("raan_help", lang)
            )
            
            eccentricity = st.number_input(
                get_text("eccentricity", lang),
                min_value=0.0,
                max_value=0.99,
                value=float(st.session_state.get('eccentricity', 0.0)),
                step=0.01,
                help=get_text("eccentricity_help", lang)
            )
            
            arg_perigee = st.number_input(
                f"{get_text('arg_perigee', lang)} ({get_text('units_deg', lang)})",
                min_value=0.0,
                max_value=360.0,
                value=float(st.session_state.get('arg_perigee', 0)),
                step=1.0,
                help=get_text("arg_perigee_help", lang)
            )
            
            true_anomaly = st.number_input(
                f"{get_text('true_anomaly', lang)} ({get_text('units_deg', lang)})",
                min_value=0.0,
                max_value=360.0,
                value=float(st.session_state.get('true_anomaly', 0)),
                step=1.0,
                help=get_text("true_anomaly_help", lang)
            )
            
        else:
            # TLE入力
            tle_line1 = st.text_input(
                get_text("tle_line1", lang),
                value="1 25544U 98067A   21275.52501419  .00002182  00000-0  41420-4 0  9990",
                help=get_text("tle_help", lang)
            )
            
            tle_line2 = st.text_input(
                get_text("tle_line2", lang),
                value="2 25544  51.6461 339.9979 0002882 55.9514 304.1930 15.48919393303435",
                help=get_text("tle_help", lang)
            )
        
        st.divider()
        
        # 解析パラメータ
        duration_hours = st.slider(
            f"{get_text('analysis_window', lang)} (h)",
            min_value=0.5,
            max_value=6.0,
            value=2.0,
            step=0.5,
            help=get_text("analysis_window_help", lang)
        )
        
        time_step = st.slider(
            f"{get_text('time_step', lang)} (s)",
            min_value=10,
            max_value=60,
            value=30,
            step=10,
            help=get_text("time_step_help", lang)
        )
        
        # ボタン
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            calculate_btn = st.button(get_text("calculate", lang), type="primary")
        with col_btn2:
            if st.button(get_text("reset", lang)):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()
    
    with col_right:
        if calculate_btn:
            with st.spinner("計算中..." if lang == "ja" else "Calculating..."):
                try:
                    if input_method == get_text("manual_input", lang):
                        # 入力値チェック
                        if altitude < 100:
                            st.error(get_text("error_altitude", lang))
                            return
                        if not (0 <= eccentricity < 1):
                            st.error(get_text("error_eccentricity", lang))
                            return
                            
                        track_data = compute_ground_track_from_elements(
                            altitude, inclination, raan, eccentricity,
                            arg_perigee, true_anomaly, duration_hours, time_step
                        )
                    else:
                        if not tle_line1 or not tle_line2:
                            st.error(get_text("error_tle", lang))
                            return
                            
                        track_data = compute_ground_track_from_tle(
                            tle_line1.strip(), tle_line2.strip(),
                            duration_hours, time_step
                        )
                    
                    if track_data:
                        st.session_state['track_data'] = track_data
                        
                except Exception as e:
                    st.error(get_text("error_calculation", lang))
                    st.error(str(e))
        
        # 可視化表示
        if 'track_data' in st.session_state:
            track_data = st.session_state['track_data']
            
            st.subheader(get_text("visualization", lang))
            
            # 3D表示
            st.markdown(f"**{get_text('3d_earth', lang)}**")
            fig_3d = plot_3d_earth_and_orbit(track_data, lang)
            st.plotly_chart(fig_3d, use_container_width=True)
            
            # 2D表示
            st.markdown(f"**{get_text('2d_map', lang)}**")
            fig_2d = plot_2d_ground_track(track_data, lang)
            st.plotly_chart(fig_2d, use_container_width=True)
            
            # 軌道情報表示
            st.subheader(get_text("orbital_info", lang))
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    get_text("period", lang),
                    f"{track_data['period_minutes']:.1f} {get_text('units_min', lang)}"
                )
            
            with col2:
                st.metric(
                    get_text("ground_speed", lang),
                    f"{track_data['ground_speed']:.2f} {get_text('units_km_s', lang)}"
                )
            
            with col3:
                st.metric(
                    get_text("max_latitude", lang),
                    f"±{track_data['max_latitude']:.1f} {get_text('units_deg', lang)}"
                )

def main():
    """メインアプリケーション"""
    
    # ページ設定
    st.set_page_config(
        page_title="Earth Trace Lab",
        page_icon="favicon.ico",
        layout="wide",
        initial_sidebar_state="collapsed"  # サイドバーをデフォルトで非表示
    )
    
    # セッション状態の初期化
    if 'language' not in st.session_state:
        st.session_state.language = 'ja'
    
    # サイドバー
    with st.sidebar:
        # ロゴ表示
        if os.path.exists("logo.png"):
            st.image("logo.png", use_column_width=True)
        
        st.title(get_text("sidebar_title", st.session_state.language))
        
        # 言語選択
        language = st.selectbox(
            get_text("language", st.session_state.language),
            ["日本語", "English"],
            index=0 if st.session_state.language == 'ja' else 1
        )
        st.session_state.language = 'ja' if language == "日本語" else 'en'
    
    # メインコンテンツ
    lang = st.session_state.language
    st.title(get_text("title", lang))
    
    # タブ作成
    tab1, tab2 = st.tabs([get_text("tab_learn", lang), get_text("tab_explore", lang)])
    
    with tab1:
        render_learning_tab(lang)
    
    with tab2:
        render_explore_tab(lang)

if __name__ == "__main__":
    main()