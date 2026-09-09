import streamlit as st
import streamlit.components.v1 as components


# ==========================================================
# ページ設定
# ==========================================================

st.set_page_config(
    page_title="配筋シミュレーション",
    page_icon="🌸",
    layout="centered"
)

st.title("配筋シミュレーション")



st.subheader("部材幅")

COLUMN_WIDTH = st.number_input(
    "柱幅 (mm)",
    min_value=300,
    max_value=2000,
    value=1200,
    step=50
)

COLUMN_HEIGHT = COLUMN_WIDTH

BEAM_WIDTH = st.number_input(
    "梁幅 (mm)",
    min_value=200,
    max_value=2000,
    value=750,
    step=50
)


# ==========================================================
# 鉄筋種類
# ==========================================================
#鉄筋データ
BAR_DATA = {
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
#主筋鉄筋データ
BAR_DATA_M = {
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



st.subheader("鉄筋")

# ----------------------------------------------------------
# 柱筋
# ----------------------------------------------------------

column_bar_name = st.selectbox(
    "柱筋",
    list(BAR_DATA_M.keys()),
    index=list(BAR_DATA_M.keys()).index("D38")
)

COLUMN_BAR_D = BAR_DATA_M[column_bar_name]["diameter"]
COLUMN_BAR_MAX_D = BAR_DATA_M[column_bar_name]["max_diameter"]


# ----------------------------------------------------------
# 梁筋
# ----------------------------------------------------------

beam_bar_name = st.selectbox(
    "梁筋",
    list(BAR_DATA_M.keys()),
    index=list(BAR_DATA_M.keys()).index("D19")
)

BEAM_BAR_D = BAR_DATA_M[beam_bar_name]["diameter"]
BEAM_BAR_MAX_D = BAR_DATA_M[beam_bar_name]["max_diameter"]


# ----------------------------------------------------------
# 帯筋
# ----------------------------------------------------------

tie_bar_name = st.selectbox(
    "帯筋",
    list(BAR_DATA.keys()),
    index=list(BAR_DATA.keys()).index("D13")
)

TIE_BAR_D = BAR_DATA[tie_bar_name]["diameter"]
TIE_BAR_MAX_D = BAR_DATA[tie_bar_name]["max_diameter"]


# ----------------------------------------------------------
# あばら筋
# ----------------------------------------------------------

stirrup_name = st.selectbox(
    "あばら筋",
    list(BAR_DATA.keys()),
    index=list(BAR_DATA.keys()).index("D13")
)

STIRRUP_D = BAR_DATA[stirrup_name]["diameter"]
STIRRUP_MAX_D = BAR_DATA[stirrup_name]["max_diameter"]













# ==========================================================
# 配筋条件
# ------------------------------
# 柱
# ------------------------------
# COLUMN_WIDTH = 1200
# COLUMN_HEIGHT = 1200
# COLUMN_BAR_D = 38
# TIE_BAR_D = 13
COLUMN_BARS = [85,226,384,522,677,874,995,1115]
# ------------------------------
# 梁
# ------------------------------
# BEAM_WIDTH = 750
# BEAM_BAR_D = 19
# STIRRUP_D = 13
BEAM_BARS = [259,351,453,554,644,744,842]
# ------------------------------
# 中心軸偏差
# ------------------------------
e = 50
# ==========================================================

# 梁上下端長さ
BEAM_LENGTH_TOP = 250
BEAM_LENGTH_BOTTOM = 250

# ==========================================================
# 座標文字設定
# ==========================================================
# 柱の上下方向座標
COLUMN_TOP = 0
COLUMN_BOTTOM = COLUMN_HEIGHT
# 梁の左右方向座標
BEAM_LEFT = (COLUMN_WIDTH - BEAM_WIDTH) / 2 - e
BEAM_RIGHT = BEAM_LEFT + BEAM_WIDTH
# 梁の上下方向座標
TOP_BEAM_TOP = -BEAM_LENGTH_TOP
TOP_BEAM_BOTTOM = 0
BOTTOM_BEAM_TOP = COLUMN_HEIGHT
BOTTOM_BEAM_BOTTOM = COLUMN_HEIGHT + BEAM_LENGTH_BOTTOM

#柱筋ｙ座標
COLUMN_BAR_Y_TOP = 85
COLUMN_BAR_Y_BOTTOM = COLUMN_HEIGHT - 85


# ==========================================================
# SVG
# ==========================================================
svg = f"""
<svg
    xmlns="http://www.w3.org/2000/svg"
    width="100%"
    height="100%"
    viewBox="-300 -775 1875 2750"
    preserveAspectRatio="xMidYMid meet"
    style="max-width:100%; max-height:100%;"
>

<!-- ======================================================
     コンクリート外形
     ====================================================== -->

<path
    d="
        M {BEAM_LEFT} {TOP_BEAM_TOP}
        H {BEAM_RIGHT}
        V 0
        H {COLUMN_WIDTH}
        V {COLUMN_HEIGHT}
        H {BEAM_RIGHT}
        V {BOTTOM_BEAM_BOTTOM}
        H {BEAM_LEFT}
        V {COLUMN_HEIGHT}
        H 0
        V 0
        H {BEAM_LEFT}
        Z
    "
    fill="#eeeeee"
    stroke="black"
    stroke-width="4"
/>
"""
# 梁と柱の境界線をグレーで消す
svg += f"""
<line
    x1="{BEAM_LEFT+2}"
    y1="{TOP_BEAM_TOP}"
    x2="{BEAM_RIGHT-2}"
    y2="{TOP_BEAM_TOP}"
    stroke="#eeeeee"
    stroke-width="8"
/>
<line
    x1="{BEAM_LEFT+2}"
    y1="{BOTTOM_BEAM_BOTTOM}"
    x2="{BEAM_RIGHT-2}"
    y2="{BOTTOM_BEAM_BOTTOM}"
    stroke="#eeeeee"
    stroke-width="8"
/>
"""


# ==========================================================
# 帯筋
# ==========================================================
#
# 正方形の柱の中に配置
#
# ==========================================================

TIE_LEFT = 85 - TIE_BAR_D * 1.5 - TIE_BAR_D * 0.5
TIE_RIGHT = COLUMN_WIDTH - (85 - TIE_BAR_D * 1.5 - TIE_BAR_D * 0.5)

TIE_TOP = 85 - TIE_BAR_D * 0.5 - COLUMN_BAR_D*0.5
TIE_BOTTOM = COLUMN_HEIGHT - (85 - TIE_BAR_D * 0.5 - COLUMN_BAR_D*0.5)

# 帯筋の角の曲げ半径
TIE_RADIUS = TIE_BAR_D * 1.5 + TIE_BAR_D*0.5

svg += f"""
<rect
    x="{TIE_LEFT}"
    y="{TIE_TOP}"
    width="{TIE_RIGHT - TIE_LEFT}"
    height="{TIE_BOTTOM - TIE_TOP}"
    fill="none"
    stroke="#333333"
    stroke-width="{TIE_BAR_D}"
    rx="{TIE_RADIUS}"
    ry="{TIE_RADIUS}"
/>
"""




# ==========================================================
# 梁筋
# ==========================================================
#
# ★重要
#
# 梁筋は
#
# 上梁
#   ↓
# 柱の中
#   ↓
# 下梁
#
# まで連続して描く
#
# ==========================================================

for x in BEAM_BARS:

    svg += f"""
    <rect
        x="{x - BEAM_BAR_D / 2}"
        y="{TOP_BEAM_TOP}"
        width="{BEAM_BAR_D}"
        height="{BOTTOM_BEAM_BOTTOM - TOP_BEAM_TOP}"
        fill="#222222"
    />
    """


# ==========================================================
# 柱筋
# ==========================================================
#
# ExcelのX座標をそのまま使用
#
# 上側：Y=85
# 下側：Y=1115
#
# ==========================================================

COLUMN_BAR_RADIUS = COLUMN_BAR_D / 2


for x in COLUMN_BARS:

    # 上側

    svg += f"""
    <circle
        cx="{x}"
        cy="{COLUMN_BAR_Y_TOP}"
        r="{COLUMN_BAR_RADIUS}"
        fill="#666666"
        stroke="black"
        stroke-width="1"
    />
    """


    # 下側

    svg += f"""
    <circle
        cx="{x}"
        cy="{COLUMN_BAR_Y_BOTTOM}"
        r="{COLUMN_BAR_RADIUS}"
        fill="#666666"
        stroke="black"
        stroke-width="1"
    />
    """




# ==========================================================
# 寸法線
# ==========================================================

DIM_COLOR = "#ff0000"
DIM_STROKE = 2
DIM_FONT_SIZE = 24
ARROW_SIZE = 8


# ----------------------------------------------------------
# 寸法線を描く関数
# ----------------------------------------------------------

def draw_dimension(x1, x2, y, value):

    svg = f"""
    <!-- 寸法線 -->
    <line
        x1="{x1}"
        y1="{y}"
        x2="{x2}"
        y2="{y}"
        stroke="{DIM_COLOR}"
        stroke-width="{DIM_STROKE}"
    />

    <!-- 左矢印 -->
    <path
        d="M {x1} {y}
           L {x1 + ARROW_SIZE} {y - ARROW_SIZE / 2}
           L {x1 + ARROW_SIZE} {y + ARROW_SIZE / 2}
           Z"
        fill="{DIM_COLOR}"
    />

    <!-- 右矢印 -->
    <path
        d="M {x2} {y}
           L {x2 - ARROW_SIZE} {y - ARROW_SIZE / 2}
           L {x2 - ARROW_SIZE} {y + ARROW_SIZE / 2}
           Z"
        fill="{DIM_COLOR}"
    />

    <!-- 寸法値 -->
    <text
        x="{(x1 + x2) / 2}"
        y="{y - 12}"
        text-anchor="middle"
        font-size="{DIM_FONT_SIZE}"
        fill="black"
    >
        {value:.0f}
    </text>
    """

    return svg


# ==========================================================
# 上側：柱筋の寸法
# ==========================================================

COLUMN_DIM_Y = -330

# 柱端 + 柱筋位置 + 柱端
COLUMN_DIM_POINTS = [0] + COLUMN_BARS + [COLUMN_WIDTH]

# 寸法補助線
for x in COLUMN_DIM_POINTS[1:-1]:

    svg += f"""
    <line
        x1="{x}"
        y1="{COLUMN_BAR_Y_TOP}"
        x2="{x}"
        y2="{COLUMN_DIM_Y - 10}"
        stroke="{DIM_COLOR}"
        stroke-width="{DIM_STROKE}"
    />
    """

# 各区間の寸法
for i in range(len(COLUMN_DIM_POINTS) - 1):

    x1 = COLUMN_DIM_POINTS[i]
    x2 = COLUMN_DIM_POINTS[i + 1]

    value = x2 - x1

    svg += draw_dimension(
        x1,
        x2,
        COLUMN_DIM_Y,
        value
    )


# ----------------------------------------------------------
# 柱全幅 1200
# ----------------------------------------------------------

COLUMN_TOTAL_DIM_Y = -420

# 左端：縦の補助線を1本にする
svg += f"""
<line
    x1="0"
    y1="0"
    x2="0"
    y2="{COLUMN_TOTAL_DIM_Y -10}"
    stroke="{DIM_COLOR}"
    stroke-width="{DIM_STROKE}"
/>
"""

# 右端：縦の補助線を1本にする
svg += f"""
<line
    x1="{COLUMN_WIDTH}"
    y1="0"
    x2="{COLUMN_WIDTH}"
    y2="{COLUMN_TOTAL_DIM_Y - 10}"
    stroke="{DIM_COLOR}"
    stroke-width="{DIM_STROKE}"
/>
"""

svg += draw_dimension(
    0,
    COLUMN_WIDTH,
    COLUMN_TOTAL_DIM_Y,
    COLUMN_WIDTH
)


# ==========================================================
# 下側：梁筋の寸法
# ==========================================================

BEAM_DIM_Y = BOTTOM_BEAM_BOTTOM + 60

# 梁端 + 梁筋位置 + 梁端
BEAM_DIM_POINTS = [BEAM_LEFT] + BEAM_BARS + [BEAM_RIGHT]

# 寸法補助線
for x in BEAM_DIM_POINTS:

    svg += f"""
    <line
        x1="{x}"
        y1="{BOTTOM_BEAM_BOTTOM}"
        x2="{x}"
        y2="{BEAM_DIM_Y + 10}"
        stroke="{DIM_COLOR}"
        stroke-width="{DIM_STROKE}"
    />
    """

# 各区間の寸法
for i in range(len(BEAM_DIM_POINTS) - 1):

    x1 = BEAM_DIM_POINTS[i]
    x2 = BEAM_DIM_POINTS[i + 1]

    value = x2 - x1

    svg += draw_dimension(
        x1,
        x2,
        BEAM_DIM_Y,
        value
    )


# ==========================================================
# 下側：柱端～梁端～梁端～柱端
#       225 | 750 | 225 のような寸法線
# ==========================================================

BEAM_TOTAL_DIM_Y = BOTTOM_BEAM_BOTTOM + 180

# 柱左端
svg += f"""
<line
    x1="0"
    y1="{COLUMN_HEIGHT}"
    x2="0"
    y2="{BEAM_TOTAL_DIM_Y + 10}"
    stroke="{DIM_COLOR}"
    stroke-width="{DIM_STROKE}"
/>
"""

# 梁左端
svg += f"""
<line
    x1="{BEAM_LEFT}"
    y1="{BOTTOM_BEAM_BOTTOM}"
    x2="{BEAM_LEFT}"
    y2="{BEAM_TOTAL_DIM_Y + 10}"
    stroke="{DIM_COLOR}"
    stroke-width="{DIM_STROKE}"
/>
"""

# 梁右端
svg += f"""
<line
    x1="{BEAM_RIGHT}"
    y1="{BOTTOM_BEAM_BOTTOM}"
    x2="{BEAM_RIGHT}"
    y2="{BEAM_TOTAL_DIM_Y + 10}"
    stroke="{DIM_COLOR}"
    stroke-width="{DIM_STROKE}"
/>
"""

# 柱右端
svg += f"""
<line
    x1="{COLUMN_WIDTH}"
    y1="{COLUMN_HEIGHT}"
    x2="{COLUMN_WIDTH}"
    y2="{BEAM_TOTAL_DIM_Y + 10}"
    stroke="{DIM_COLOR}"
    stroke-width="{DIM_STROKE}"
/>
"""

# 左側：柱端 → 梁端
svg += draw_dimension(
    0,
    BEAM_LEFT,
    BEAM_TOTAL_DIM_Y,
    BEAM_LEFT
)

# 中央：梁幅
svg += draw_dimension(
    BEAM_LEFT,
    BEAM_RIGHT,
    BEAM_TOTAL_DIM_Y,
    BEAM_WIDTH
)

# 右側：梁端 → 柱端
svg += draw_dimension(
    BEAM_RIGHT,
    COLUMN_WIDTH,
    BEAM_TOTAL_DIM_Y,
    COLUMN_WIDTH - BEAM_RIGHT
)


# ==========================================================
# SVG終了
# ==========================================================

svg += """
</svg>
"""


# ==========================================================
# Streamlitに表示
# ==========================================================

components.html(
    f"""
    <div style="
        width: 100%;
        height: 100vh;
        display: flex;
        justify-content: center;
        align-items: center;
        overflow: hidden;
    ">
        {svg}
    </div>
    """,
    height=800,
    scrolling=False
)