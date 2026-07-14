import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# 스트림릿 페이지 설정
st.set_page_config(page_title="Solar System Hohmann Sim", layout="wide")

st.title("🌌 태양계 전 행성 호만 전이 궤도 시뮬레이터")
st.write("지구(1.0 AU)를 출발하여 태양계의 다른 행성으로 이동할 때의 최적 궤도와 물리량을 실시간으로 계산합니다.")

# 태양계 행성 데이터 (행성 이름: [태양으로부터의 거리 AU, 색상, 한국어 이름, 영어 이름])
planet_data = {
    "Mercury": [0.39, "#888888", "수성", "Mercury"],
    "Venus": [0.72, "#e3bb7b", "금성", "Venus"],
    "Mars": [1.52, "#d62728", "화성", "Mars"],
    "Jupiter": [5.20, "#9f7d61", "목성", "Jupiter"],
    "Saturn": [9.58, "#e2bf7d", "토성", "Saturn"],
    "Uranus": [19.22, "#4b70dd", "천왕성", "Uranus"],
    "Neptune": [30.05, "#274687", "해왕성", "Neptune"]
}

# 사이드바에서 목적지 행성 선택
st.sidebar.header("🚀 여정 설정")
target_planet = st.sidebar.selectbox(
    "목적지 행성을 선택하세요:",
    list(planet_data.keys()),
    format_func=lambda x: f"{planet_data[x][2]} ({x})"
)

# 데이터 추출
r1 = 1.0  # 지구 궤도 반경
r2, p_color, p_name_ko, p_name_en = planet_data[target_planet]

# 호만 전이 물리 법칙 연산
a = (r1 + r2) / 2          # 전이 궤도 장반경
f_dist = abs(r2 - r1) / 2  # 초점 거리 오프셋

# [수정 포인트] 모든 전이 궤도의 출발점을 오른쪽(x = r1)으로 완벽 고정
if r2 > r1:
    # 외행성 전이: 출발지는 오른쪽 r1, 도착지는 왼쪽 -r2
    center_x = (r1 - r2) / 2
    theta_trans = np.linspace(0.0, np.pi, 100) # 위쪽 반바퀴 타원
    dest_x = -r2
else:
    # 내행성 전이: 출발지는 오른쪽 r1, 도착지는 왼쪽 -r2 (내행성 궤도 기준)
    center_x = (r1 - r2) / 2
    theta_trans = np.linspace(0.0, -np.pi, 100) # 아래쪽 반바퀴 타원
    dest_x = -r2

b = np.sqrt(a**2 - f_dist**2) # 단반경
T_years = a**1.5              # 케플러 제3법칙
T_travel_days = (T_years / 2) * 365.25 # 편도 비행시간

# 화면 분할 레이아웃
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader(f"📊 지구 ➡️ {p_name_ko}({p_name_en}) 이동 리포트")
    st.metric("지구-목적지 거리", f"{abs(r2 - r1):.2f} AU")
    st.metric("전이 궤도 장반경 (a)", f"{a:.3f} AU")
    st.metric("예상 편도 비행시간", f"{T_travel_days:.1f} 일 (약 {T_travel_days/30.4:.1f}개월)")
    
    st.markdown("""
    ### 💡 물리학 II 핵심 요약
    * **내행성 이동:** 지구보다 내측 궤도로 진입해야 하므로 **감속 분사**를 통해 역학적 에너지를 낮춥니다.
    * **외행성 이동:** 지구보다 외측 궤도로 탈출해야 하므로 **가속 분사**를 통해 역학적 에너지를 높입니다.
    """)

with col2:
    # 맷플롯립 다크 테마 시각화
    fig, ax = plt.subplots(figsize=(8, 8), facecolor='#0e1117')
    ax.set_facecolor('#0e1117')
    
    # 태양 (중심 초점)
    ax.scatter(0, 0, color='#ff7f0e', s=400, zorder=5, label='Sun', edgecolors='white', lw=1)
    
    # 1. 지구 궤도 (파란색 원)
    theta = np.linspace(0, 2*np.pi, 200)
    ax.plot(r1*np.cos(theta), r1*np.sin(theta), color='#1f77b4', linestyle=':', alpha=0.6, label='Earth Orbit')
    # 지구 출발 위치 표시 (오른쪽 r1 지점)
    ax.scatter(r1, 0, color='#1f77b4', s=150, zorder=4, label='Earth (Start)')
    
    # 2. 목적지 행성 궤도
    ax.plot(r2*np.cos(theta), r2*np.sin(theta), color=p_color, linestyle=':', alpha=0.8, label=f'{p_name_en} Orbit')
    # 목적지 도착 위치 표시 (왼쪽 -r2 지점)
    ax.scatter(dest_x, 0, color=p_color, s=150, zorder=4, label=f'{p_name_en} (Destination)')
    
    # 3. 호만 전이 타원 궤도 기하 구조 (출발점 r1과 도착점 dest_x를 매끄럽게 연결)
    x_trans = a * np.cos(theta_trans) + center_x
    y_trans = b * np.sin(theta_trans)
    ax.plot(x_trans, y_trans, color='#2ca02c', linestyle='--', linewidth=3, label='Hohmann Path')
    
    # 이동 방향성 화살표 표시
    arrow_idx = 50
    ax.annotate('', xy=(x_trans[arrow_idx+1], y_trans[arrow_idx+1]), xytext=(x_trans[arrow_idx], y_trans[arrow_idx]),
                arrowprops=dict(arrowstyle="->", color='#2ca02c', lw=3, mutation_scale=15))

    # 그래프 축 및 스케일 자동 정규화
    max_val = max(r1, r2) * 1.2
    ax.set_xlim(-max_val, max_val)
    ax.set_ylim(-max_val, max_val)
    ax.set_aspect('equal')
    
    # 스타일 세팅 (축 색상 등 흰색 변경)
    ax.spines['bottom'].set_color('white')
    ax.spines['top'].set_color('white')
    ax.spines['left'].set_color('white')
    ax.spines['right'].set_color('white')
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    ax.tick_params(axis='x', colors='white')
    ax.tick_params(axis='y', colors='white')
    
    ax.grid(True, linestyle='--', alpha=0.2)
    # 한글 깨짐 방지를 위해 영문 라벨 표시 적용
    ax.legend(loc='upper right', facecolor='#1e222b', edgecolor='none', labelcolor='white')
    
    st.pyplot(fig)
