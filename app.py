import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# 스트림릿 페이지 설정
st.set_page_config(page_title="Solar System Hohmann Sim", layout="wide")

st.title("🌌 태양계 전 행성 호만 전이 궤도 시뮬레이터")
st.write("지구(1.0 AU)를 출발하여 태양계의 다른 행성으로 이동할 때의 최적 궤도와 물리량을 실시간으로 계산합니다.")

# 태양계 행성 데이터 (행성 이름: [태양으로부터의 거리 AU, 색상, 한국어 이름])
planet_data = {
    "Mercury": [0.39, "#888888", "수성"],
    "Venus": [0.72, "#e3bb7b", "금성"],
    "Mars": [1.52, "#d62728", "화성"],
    "Jupiter": [5.20, "#9f7d61", "목성"],
    "Saturn": [9.58, "#e2bf7d", "토성"],
    "Uranus": [19.22, "#4b70dd", "천왕성"],
    "Neptune": [30.05, "#274687", "해왕성"]
}

# 사이드바에서 목적지 행성 선택
st.sidebar.header("🚀 여정 설정")
target_planet = st.sidebar.selectbox(
    "목적지 행성을 선택하세요:",
    list(planet_data.keys()),
    format_func=lambda x: f"{planet_data[x][2]} ({x})"
)

# 데이터 추출
r1 = 1.0  # 지구
r2, p_color, p_name_ko = planet_data[target_planet]

# 호만 전이 물리 법칙 연산
a = (r1 + r2) / 2          # 전이 궤도 장반경
f_dist = abs(r2 - r1) / 2  # 초점 거리 오프셋
# 내행성으로 갈 때와 외행성으로 갈 때의 기하학적 보정
if r2 > r1:
    center_x = -f_dist
    theta_trans = np.linspace(0, np.pi, 100) # 외행성은 위쪽 반바퀴
else:
    center_x = f_dist
    theta_trans = np.linspace(repr(np.pi), 2*np.pi, 100) # 내행성은 아래쪽 반바퀴

b = np.sqrt(a**2 - f_dist**2) # 단반경
T_years = a**1.5              # 케플러 제3법칙에 의한 우주선의 전체 주기
T_travel_days = (T_years / 2) * 365.25 # 편도 비행시간 (일 단위)

# 화면 분할 (왼쪽: 수치 결과, 오른쪽: 그래프)
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader(f"📊 지구 ➡️ {p_name_ko} 이동 리포트")
    st.metric("지구-목적지 거리", f"{abs(r2 - r1):.2f} AU")
    st.metric("전이 궤도 장반경 (a)", f"{a:.3f} AU")
    st.metric("예상 편도 비행시간", f"{T_travel_days:.1f} 일 (약 {T_travel_days/30.4:.1f}개월)")
    
    st.markdown("""
    ### 💡 물리학 II 팁
    * **내행성 이동:** 지구보다 태양과 가깝기 때문에 감속 분사를 통해 역학적 에너지를 낮추어 아래쪽 타원 궤도로 진입합니다.
    * **외행성 이동:** 지구보다 태양과 멀기 때문에 가속 분사를 통해 역학적 에너지를 높여 위쪽 타원 궤도로 진입합니다.
    """)

with col2:
    # 그래프 시각화
    fig, ax = plt.subplots(figsize=(8, 8), facecolor='#0e1117')
    ax.set_facecolor('#0e1117')
    
    # 태양 설정
    ax.scatter(0, 0, color='#ff7f0e', s=400, zorder=5, label='Sun', edgecolors='white', lw=1)
    
    # 1. 지구 궤도 그리기
    theta = np.linspace(0, 2*np.pi, 200)
    ax.plot(r1*np.cos(theta), r1*np.sin(theta), color='#1f77b4', linestyle=':', alpha=0.6, label='Earth Orbit')
    ax.scatter(-r1 if r2>r1 else r1, 0, color='#1f77b4', s=120, zorder=4)
    
    # 2. 목적지 행성 궤도 그리기
    ax.plot(r2*np.cos(theta), r2*np.sin(theta), color=p_color, linestyle=':', alpha=0.8, label=f'{p_name_ko} Orbit')
    ax.scatter(r2 if r2>r1 else -r2, 0, color=p_color, s=120, zorder=4)
    
    # 3. 호만 전이 궤도 그리기
    x_trans = a * np.cos(theta_trans) + center_x
    y_trans = b * np.sin(theta_trans)
    ax.plot(x_trans, y_trans, color='#2ca02c', linestyle='--', linewidth=3, label='Hohmann Transfer Path')
    
    # 방향 화살표 추가
    arrow_idx = 50
    ax.annotate('', xy=(x_trans[arrow_idx+1], y_trans[arrow_idx+1]), xytext=(x_trans[arrow_idx], y_trans[arrow_idx]),
                arrowprops=dict(arrowstyle="->", color='#2ca02c', lw=3, mutation_scale=15))

    # 그래프 스타일 지정
    max_val = max(r1, r2) * 1.2
    ax.set_xlim(-max_val, max_val)
    ax.set_ylim(-max_val, max_val)
    ax.set_aspect('equal')
    
    # 테두리 및 축 색상 변경 (다크모드 지원)
    ax.spines['bottom'].set_color('white')
    ax.spines['top'].set_color('white')
    ax.spines['left'].set_color('white')
    ax.spines['right'].set_color('white')
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    ax.tick_params(axis='x', colors='white')
    ax.tick_params(axis='y', colors='white')
    
    ax.set_xlabel("X Position (AU)", fontsize=10)
    ax.set_ylabel("Y Position (AU)", fontsize=10)
    ax.grid(True, linestyle='--', alpha=0.2)
    ax.legend(loc='upper right', facecolor='#1e222b', edgecolor='none', labelcolor='white')
    
    st.pyplot(fig)
