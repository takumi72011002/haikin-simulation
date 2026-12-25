import streamlit as st
import streamlit.components.v1 as components

from rebar_simulation import Inputs, run_simulation

# ==========================================================
# ページ設定
# ==========================================================
st.set_page_config(
    page_title="配筋シミュレーション",
    page_icon="🌸",
    layout="wide",
)
st.title("配筋シミュレーション")

# VBAの「数値入力」で使用している鉄筋径・外径
BAR_DATA = {
    "D10": {"diameter": 10, "max_diameter": 11},
    "D13": {"diameter": 13, "max_diameter": 15},
    "D16": {"diameter": 16, "max_diameter": 19},
    "D19": {"diameter": 19, "max_diameter": 22},
    "D22": {"diameter": 22, "max_diameter": 26},
    "D25": {"diameter": 25, "max_diameter": 29},
    "D29": {"diameter": 29, "max_diameter": 33},
    "D32": {"diameter": 32, "max_diameter": 37},
    "D35": {"diameter": 35, "max_diameter": 40},
    "D38": {"diameter": 38, "max_diameter": 43},
    "D41": {"diameter": 41, "max_diameter": 47},
}
TIE_DATA = {
    "D10": {"diameter": 10, "max_diameter": 11},
    "D13": {"diameter": 13, "max_diameter": 14},
    "D16": {"diameter": 16, "max_diameter": 18},
    "D19": {"diameter": 19, "max_diameter": 22},
    "D22": {"diameter": 22, "max_diameter": 26},
    "D25": {"diameter": 25, "max_diameter": 29},
    "D29": {"diameter": 29, "max_diameter": 33},
    "D32": {"diameter": 32, "max_diameter": 37},
    "D35": {"diameter": 35, "max_diameter": 40},
    "D38": {"diameter": 38, "max_diameter": 43},
    "D41": {"diameter": 41, "max_diameter": 47},
}

# ==========================================================
# 入力
# ==========================================================
with st.expander("配筋条件", expanded=True):
    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("部材幅")
        column_width = st.number_input("柱幅 (mm)", 300, 2000, 1200, 50)
        beam_width = st.number_input("梁幅 (mm)", 200, 2000, 750, 50)
        cover = st.number_input("かぶり厚さ (mm)", 0, 150, 40, 5)
        center_offset = st.number_input("中心軸偏差 Ebc (mm)", -500, 500, 50, 5)
    with c2:
        st.subheader("柱筋・帯筋")
        column_bar_name = st.selectbox("柱主筋", list(BAR_DATA), index=9)
        column_tie_name = st.selectbox("帯筋", list(TIE_DATA), index=1)
        column_count = st.number_input("柱筋本数", 2, 30, 8, 1)
    with c3:
        st.subheader("梁筋・あばら筋")
        beam_bar_name = st.selectbox("梁主筋", list(BAR_DATA), index=3)
        beam_tie_name = st.selectbox("あばら筋", list(TIE_DATA), index=1)
        beam_count = st.number_input("梁筋本数", 2, 30, 7, 1)

column_bar_d = BAR_DATA[column_bar_name]["diameter"]
column_bar_max_d = BAR_DATA[column_bar_name]["max_diameter"]
beam_bar_d = BAR_DATA[beam_bar_name]["diameter"]
beam_bar_max_d = BAR_DATA[beam_bar_name]["max_diameter"]
tie_bar_d = TIE_DATA[column_tie_name]["diameter"]
tie_bar_max_d = TIE_DATA[column_tie_name]["max_diameter"]
stirrup_d = TIE_DATA[beam_tie_name]["diameter"]
stirrup_max_d = TIE_DATA[beam_tie_name]["max_diameter"]

# ==========================================================
# 折り曲げ半径の倍率判定
# ==========================================================
column_tie_bend_multiplier = (
    2.0 if 1.5 * tie_bar_d < column_bar_max_d / 2 else 1.5
)
beam_tie_bend_multiplier = 1.5

st.subheader("鉄筋の折り曲げ半径（内法）")

if column_tie_bend_multiplier == 2.0:
    st.markdown(
        f'<span style="color:red; font-weight:bold;">帯筋の折り曲げ半径：呼び名 × {column_tie_bend_multiplier:g}</span>',
        unsafe_allow_html=True
    )
else:
    st.write(
        f"帯筋の折り曲げ半径：呼び名 × {column_tie_bend_multiplier:g}"
    )

st.write(
    "あばら筋の折り曲げ半径：呼び名 × 1.5"
)


# ==========================================================
# 計算
# ==========================================================
try:
    sim = run_simulation(Inputs(
        column_bar=column_bar_d,
        column_tie=tie_bar_d,
        beam_bar=beam_bar_d,
        beam_tie=stirrup_d,
        cover=float(cover),
        column_width=float(column_width),
        column_count=int(column_count),
        beam_width=float(beam_width),
        beam_count=int(beam_count),
        center_offset=float(center_offset),
    ))
except Exception as exc:
    st.error(f"計算できませんでした：{exc}")
    st.stop()

# ==========================================================
# SVG作成
# ==========================================================
def draw_dimension(x1, x2, y, value, color="#e53935"):
    arrow = 7
    mid = (x1 + x2) / 2
    return f'''<g>
      <line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{color}" stroke-width="2"/>
      <path d="M {x1} {y} l {arrow} {-arrow/2} v {arrow} z" fill="{color}"/>
      <path d="M {x2} {y} l {-arrow} {-arrow/2} v {arrow} z" fill="{color}"/>
      <text x="{mid}" y="{y-10}" text-anchor="middle" font-size="22" fill="#111">{value:.0f}</text>
    </g>'''


def make_svg(result):
    c = float(column_width)
    b = min(float(beam_width), c)
    h = c
    ebc = sim["derived"]["Ebc"]
    beam_left = (c - b) / 2 + ebc
    beam_right = beam_left + b
    top_len = 250
    bottom_len = 250
    top_y, bottom_y = -top_len, h + bottom_len
    cx = result["column_coordinates"]
    bx = result["beam_coordinates"]

    # 表示範囲を部材寸法に合わせて確保
    view_x = min(-220, beam_left - 160)
    view_w = max(c + 440, beam_right - view_x + 180)
    view_y = -500
    view_h = h + 1050

    s = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%"
        viewBox="{view_x} {view_y} {view_w} {view_h}" preserveAspectRatio="xMidYMid meet">
        <rect x="{beam_left}" y="{top_y}" width="{b}" height="{top_len}" fill="#eee" stroke="#222" stroke-width="3"/>
        <rect x="0" y="0" width="{c}" height="{h}" fill="#eee" stroke="#222" stroke-width="3"/>
         <rect x="{beam_left}" y="{h}" width="{b}" height="{bottom_len}" fill="#eee" stroke="#222" stroke-width="3"/>''']
         # 柱と梁の境界線を灰色の点線にする
    s.append(
        f'<path d="M {beam_left} 0 H {beam_right} '
        f'M {beam_left} {h} H {beam_right}" '
        f'fill="none" stroke="#eee" stroke-width="5"/>'
    )
    s.append(
        f'<path d="M {beam_left} 0 H {beam_right} '
        f'M {beam_left} {h} H {beam_right}" '
        f'fill="none" stroke="#888" stroke-width="2" '
        f'stroke-dasharray="8 6"/>'
    )


    # 上下の梁の外側の横線をコンクリート色で隠す
    s.append(
        f'<line x1="{beam_left}" y1="{top_y}" '
        f'x2="{beam_right}" y2="{top_y}" '
        f'stroke="#eee" stroke-width="5"/>'
    )
    s.append(
        f'<line x1="{beam_left}" y1="{bottom_y}" '
        f'x2="{beam_right}" y2="{bottom_y}" '
        f'stroke="#eee" stroke-width="5"/>'
    )



       # 帯筋（柱断面内）：四隅を円弧で曲げ、柱コーナー筋に接触させる

        # 帯筋（柱断面内）

    # 帯筋の折り曲げ半径（変更なし）
    tie_inner_r = sim["derived"]["column_tie_bend_multiplier"] * tie_bar_d
    tie_r = tie_inner_r + tie_bar_d / 2

    # P2
    P2 = sim["derived"]["P2"]

    # 柱コーナー筋の中心座標
    y_top_bar = sim["derived"]["P2"] + cover
    y_bottom_bar = h - y_top_bar

    # 帯筋の直線部分の座標
    tie_x = cx[0] - P2 + tie_bar_max_d / 2
    tie_right = cx[-1] + P2 - tie_bar_max_d / 2

    tie_y = y_top_bar - P2 + tie_bar_max_d / 2
    tie_bottom = y_bottom_bar + P2 - tie_bar_max_d / 2

    # 四隅を円弧で接続
    s.append(
        f'<path d="'
        f'M {tie_x + tie_r} {tie_y} '
        f'L {tie_right - tie_r} {tie_y} '
        f'A {tie_r} {tie_r} 0 0 1 {tie_right} {tie_y + tie_r} '
        f'L {tie_right} {tie_bottom - tie_r} '
        f'A {tie_r} {tie_r} 0 0 1 {tie_right - tie_r} {tie_bottom} '
        f'L {tie_x + tie_r} {tie_bottom} '
        f'A {tie_r} {tie_r} 0 0 1 {tie_x} {tie_bottom - tie_r} '
        f'L {tie_x} {tie_y + tie_r} '
        f'A {tie_r} {tie_r} 0 0 1 {tie_x + tie_r} {tie_y} '
        f'Z" fill="none" stroke="#333" '
        f'stroke-width="{tie_bar_d}"/>'
    )

    # 梁主筋は上梁から柱内を通り下梁まで連続
    for x in bx:
        s.append(f'<rect x="{x-beam_bar_d/2}" y="{top_y}" width="{beam_bar_d}" height="{bottom_y-top_y}" fill="#222"/>')

   
    # 柱主筋：上端・下端
    y_top = sim["derived"]["P2"] + cover
    y_bottom = h - (sim["derived"]["P2"] + cover)

    # コーナー筋以外の移動量
    corner_shift = (
        sim["derived"]["column_tie_bend_multiplier"] * tie_bar_d
        - (
            2 * sim["derived"]["column_tie_bend_multiplier"] * tie_bar_d
            - column_bar_max_d
        ) / (2 * (2 ** 0.5))
        - column_bar_max_d / 2
    )

    for i, x in enumerate(cx):
        for j, y in enumerate((y_top, y_bottom)):

            # コーナー筋以外を外側に移動
            if i != 0 and i != len(cx) - 1:
                if j == 0:
                    y -= corner_shift
                else:
                    y += corner_shift

            s.append(
                f'<circle cx="{x}" cy="{y}" '
                f'r="{column_bar_max_d/2}" '
                f'fill="#777" stroke="#111" stroke-width="1.5"/>'
            )

    # 上側の柱筋寸法
    dim_y = -300
    pts = [0] + cx + [c]
    for x in pts[1:-1]:
        s.append(f'<line x1="{x}" y1="{y_top}" x2="{x}" y2="{dim_y-10}" stroke="#e53935" stroke-width="1.5"/>')
    for x1, x2 in zip(pts[:-1], pts[1:]):
        s.append(draw_dimension(x1, x2, dim_y, x2-x1))
    s.append(f'<line x1="0" y1="0" x2="0" y2="-420" stroke="#e53935" stroke-width="1.5"/>')
    s.append(f'<line x1="{c}" y1="0" x2="{c}" y2="-420" stroke="#e53935" stroke-width="1.5"/>')
    s.append(draw_dimension(0, c, -410, c))

    # 下側の梁筋寸法
    beam_dim_y = bottom_y + 65
    bpts = [beam_left] + bx + [beam_right]
    for x in bpts:
        s.append(f'<line x1="{x}" y1="{bottom_y}" x2="{x}" y2="{beam_dim_y+10}" stroke="#e53935" stroke-width="1.5"/>')
    for x1, x2 in zip(bpts[:-1], bpts[1:]):
        s.append(draw_dimension(x1, x2, beam_dim_y, x2-x1))

    total_y = bottom_y + 175
    for x in (0, beam_left, beam_right, c):
        s.append(f'<line x1="{x}" y1="{h}" x2="{x}" y2="{total_y+10}" stroke="#e53935" stroke-width="1.5"/>')
    for x1, x2 in ((0, beam_left), (beam_left, beam_right), (beam_right, c)):
        s.append(draw_dimension(x1, x2, total_y, x2-x1))
    s.append('</svg>')
    return ''.join(s)

# ==========================================================
# 結果一覧
# ==========================================================
st.subheader("TP1～TP10 計算結果")
st.caption("〇：柱筋・梁筋の最小あき条件を満たす／×：満たさない")
rows = []
for r in sim["results"]:
    rows.append({
        "ルール": f"TP{r['TP']}",
        "判定": r["judgement"],
        "柱側余裕 (mm)": round(r["column_margin"], 2),
        "梁側余裕 (mm)": round(r["beam_margin"], 2),
        "ST": round(r["ST"], 6),
    })
# pandasを必要とするst.dataframe()は使わず、HTMLテーブルで表示する
headers = ["ルール", "判定", "柱側余裕 (mm)", "梁側余裕 (mm)", "ST"]
header_html = "".join(
    f"<th style='padding:8px 12px; border-bottom:1px solid #bbb; text-align:center;'>{h}</th>"
    for h in headers
)
body_html = "".join(
    "<tr>" + "".join(
        f"<td style='padding:8px 12px; border-bottom:1px solid #ddd; text-align:center;'>{row[key]}</td>"
        for key in ("ルール", "判定", "柱側余裕 (mm)", "梁側余裕 (mm)", "ST")
    ) + "</tr>"
    for row in rows
)
st.markdown(
    f"<div style='overflow-x:auto;'><table style='width:100%; border-collapse:collapse;'>"
    f"<thead><tr>{header_html}</tr></thead><tbody>{body_html}</tbody></table></div>",
    unsafe_allow_html=True,
)

# 計算条件の確認
with st.expander("計算に使用した値"):
    st.json(sim["derived"])

# ==========================================================
# TP別断面図
# ==========================================================
tabs = st.tabs([f"TP{i}" for i in range(1, 11)])
for tab, result in zip(tabs, sim["results"]):
    with tab:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("判定", result["judgement"])
        m2.metric("柱側余裕", f"{result['column_margin']:.2f} mm")
        m3.metric("梁側余裕", f"{result['beam_margin']:.2f} mm")
        m4.metric("ST", f"{result['ST']:.6f}")
        svg = make_svg(result)
        components.html(
            f'<div style="width:100%;height:760px;display:flex;justify-content:center;align-items:center;overflow:hidden">{svg}</div>',
            height=780,
            scrolling=False,
        )
        with st.expander("鉄筋座標"):
            st.write("柱筋 X座標 (mm)")
            st.write([round(x, 3) for x in result["column_coordinates"]])
            st.write("梁筋 X座標 (mm)")
            st.write([round(x, 3) for x in result["beam_coordinates"]])

st.divider()
