"""
RC柱梁接合部 配筋シミュレーション（VBA移植版・作業初版）

元資料：配筋マクロのテキスト（2026-12-03受領）
単位：mm

重要：
- VBAの1始まり配列は、Pythonでは通常の0始まりリストに変換している。
- TP1～TP8の干渉回避処理、TP9・TP10のEF処理を関数化。
- 元VBAに存在する未初期化・参照順序の疑いがある箇所はコメントで明示。
- VBAとの完全一致を保証する前の移植初版。必ず元Excelとの数値照合を行うこと。
"""

from dataclasses import dataclass, asdict
from math import sqrt
from typing import Any


BAR_DATA = {
    10: (11, 43), 13: (15, 47), 16: (19, 51), 19: (22, 54),
    22: (26, 59), 25: (29, 67), 29: (33, 77), 32: (37, 85),
    35: (40, 93), 38: (43, 100), 41: (47, 109),
}
TIE_OUTER = {
    10: 11, 13: 14, 16: 18, 19: 22, 22: 26, 25: 29,
    29: 33, 32: 37, 35: 40, 38: 43, 41: 47,
}


@dataclass
class Inputs:
    column_bar: int = 19       # 柱主筋呼び名
    column_tie: int = 10       # 帯筋呼び名
    beam_bar: int = 19         # 梁主筋呼び名
    beam_tie: int = 10         # あばら筋呼び名
    cover: float = 40.0        # かぶり厚さ k
    column_width: float = 700  # 柱幅 c
    column_count: int = 8      # 柱筋本数 n
    beam_width: float = 700    # 梁幅 b
    beam_count: int = 8        # 梁筋本数 m
    center_offset: float = 0.0 # 部材芯オフセット Ebc


@dataclass
class Derived:
    Dc: float
    P1: float
    Dh: float
    Db: float
    P1A: float
    Dst: float
    P2: float
    P2A: float
    column_tie_bend_multiplier: float
    beam_tie_bend_multiplier: float
    Ebc: float
    b: float
    c: float
    k: float
    n: int
    m: int


def _validate(inp: Inputs):
    for name in ("column_bar", "beam_bar"):
        if getattr(inp, name) not in BAR_DATA:
            raise ValueError(f"{name}: 対応していない鉄筋径です。{sorted(BAR_DATA)}から選択してください。")
    for name in ("column_tie", "beam_tie"):
        if getattr(inp, name) not in TIE_OUTER:
            raise ValueError(f"{name}: 対応していない鉄筋径です。{sorted(TIE_OUTER)}から選択してください。")
    if inp.column_count < 2 or inp.beam_count < 2:
        raise ValueError("柱筋本数・梁筋本数は2本以上にしてください。")
    if inp.cover < 0 or inp.column_width <= 0 or inp.beam_width <= 0:
        raise ValueError("幅は正、かぶり厚さは0以上にしてください。")


def numerical_input(inp: Inputs) -> Derived:
    """VBA「数値入力」を移植。"""
    _validate(inp)
    Dc, P1 = BAR_DATA[inp.column_bar]
    Dh = TIE_OUTER[inp.column_tie]
    Db, P1A = BAR_DATA[inp.beam_bar]
    Dst = TIE_OUTER[inp.beam_tie]

    k, c, n = inp.cover, float(inp.column_width), int(inp.column_count)
    b, m = float(inp.beam_width), int(inp.beam_count)
    Ebc = float(inp.center_offset)

    # VBA 数値入力() の補正
    Ebc = max(Ebc, 0.5 * (b - c))
    Ebc = min(Ebc, 0.5 * (b + c))

    # 折り曲げ半径（内法）の倍率を主筋最外径の半分と比較して決定
    column_tie_bend_multiplier = (
        2.0 if 1.5 * inp.column_tie > Dc / 2 else 1.5
    )
    beam_tie_bend_multiplier = (
        2.0 if 1.5 * inp.beam_tie > Db / 2 else 1.5
    )

    column_bend_radius = column_tie_bend_multiplier * inp.column_tie
    beam_bend_radius = beam_tie_bend_multiplier * inp.beam_tie

    P2 = column_bend_radius + Dh - (2 * column_bend_radius - Dc) / (2 * sqrt(2))
    P2A = beam_bend_radius + Dst

    if 1.5 * inp.column_bar + 0.5 * Dc + (P2 - 0.5 * Dc - Dh) > P2 + k:
        P2 = 1.5 * inp.column_bar + 0.5 * Dc + (P2 - 0.5 * Dc - Dh) - k

    if 1.5 * inp.beam_bar + 0.5 * Db > P2A + k:
        P2A = 1.5 * inp.beam_bar + 0.5 * Db - k

    return Derived(
        Dc, P1, Dh, Db, P1A, Dst, P2, P2A,
        column_tie_bend_multiplier, beam_tie_bend_multiplier,
        Ebc, b, c, k, n, m
    )


def _fit_center_offset(d: Derived) -> Derived:
    """VBA「配筋干渉」「ルールEF」冒頭の数値補正。"""
    b = min(d.b, d.c)
    ebc = d.Ebc
    ebc = max(ebc, 0.5 * (b - d.c))
    ebc = min(ebc, 0.5 * (d.c - b))
    return Derived(**{**asdict(d), "b": b, "Ebc": ebc})


def _initial_arrays(d: Derived, right_pack: bool):
    """柱・梁筋の初期座標を作成。座標は元VBAと同じく部材左端基準。"""
    pc = (d.c - 2 * (d.P2 + d.k)) / (d.n - 1)
    pb = (d.b - 2 * (d.P2A + d.k)) / (d.m - 1)
    cx1 = [d.P2 + d.k + pc * i for i in range(d.n)]
    bx1 = [0.5*d.c + d.Ebc - 0.5*d.b + d.P2A + d.k + pb*i for i in range(d.m)]

    # 梁コーナー筋を柱コーナー筋の内側へ移動
    bx1[0] = max(bx1[0], cx1[0] + 0.5*(d.Db+d.Dc))
    bx1[-1] = min(bx1[-1], cx1[-1] - 0.5*(d.Db+d.Dc))

    if not right_pack:
        return pc, pb, cx1, bx1, cx1.copy(), bx1.copy()

    # 柱筋右詰め
    cx2 = cx1.copy()
    for i in range(d.n-2, 0, -1):
        cx2[i] = cx2[i+1] - d.P1

    # 元VBA 456行付近は b_x2(m) を設定する前に参照している。
    # ここでは意図されたと思われる「補正後梁コーナー間の平均ピッチ」を採用。
    pb2 = (bx1[-1] - bx1[0]) / (d.m - 1)
    bx2 = bx1.copy()
    for j in range(d.m-2, 0, -1):
        bx2[j] = bx2[j+1] - d.P1A
    return pc, pb2, cx1, bx1, cx2, bx2


def _interference_map(cx, bx, d: Derived):
    """各梁筋について、干渉する柱筋番号を返す（VBAの右から左への探索）。"""
    half = 0.5 * (d.Dc + d.Db)
    beam_to_column = [None] * d.m
    column_to_beam = [None] * d.n
    for j in range(d.m-1, -1, -1):
        for i in range(d.n-1, -1, -1):
            delta = bx[j] - cx[i]
            if -half < delta < half:
                beam_to_column[j] = i
                column_to_beam[i] = j
                break
    return beam_to_column, column_to_beam


def _pack_left_of_conflict(arr, index, spacing):
    for p in range(index-1, 0, -1):
        arr[p] = arr[index] - spacing * (index-p)


def _tp1_8(d: Derived, tp: int):
    """VBA「配筋干渉」TP1～TP8。干渉部材の移動優先度をTPごとに切替。"""
    pc, pb, cx1, bx1, cx, bx = _initial_arrays(d, right_pack=True)
    half = 0.5 * (d.Dc + d.Db)
    # 右側梁コーナー筋と干渉する柱筋を移動
    b2c, _ = _interference_map(cx, bx, d)
    hit = b2c[-1]
    if hit is not None:
        cx2 = cx.copy()
        cx2[hit] = bx[-1] - half
        for i in range(hit+1, d.n):
            cx2[i] = cx[i]
        for i in range(hit-1, 0, -1):
            cx2[i] = cx2[i+1] - d.P1
        cx = cx2

    # 元VBAは「並び替え最初」へ戻るため、干渉がなくなるまで再走査する。
    # TP1～8の比較指標（梁側 b_b / 柱側 c_c）
    def margins(i, j):
        if tp == 1:
            return (cx[i] - (bx[j] - half), bx[j] - (cx[i] - half))
        if tp == 2:
            return ((cx[i] - (bx[j] - half))/d.Dc,
                    (bx[j] - (cx[i] - half))/d.Db)
        if tp == 3:
            return (bx[j] - bx[0] - d.P1A*(j-1),
                    cx[i] - (bx[0]-half) - d.P1*(i-1))
        if tp == 4:
            return ((bx[j]-bx[0]-d.P1A*(j-1))/d.Db,
                    (cx[i]-(bx[0]-half)-d.P1*(i-1))/d.Dc)
        if tp == 5:
            return ((bx[j]-bx[0])/(j), (cx[i]-(bx[0]-half))/(i))
        if tp == 6:
            return ((bx[j]-bx[0])/(d.Db*j),
                    (cx[i]-(bx[0]-half))/(d.Dc*i))
        be = (bx[-1]-bx[0])/(d.m-1)
        ce = (cx[-1]-cx[0])/(d.n-1)
        bxe = bx[0] + be*j
        cxe = cx[0] + ce*i
        if tp == 7:
            return bx[j]-bxe, cx[i]-cxe
        return (bx[j]-bxe)/d.Db, (cx[i]-cxe)/d.Dc

    max_iter = max(100, d.n*d.m*20)
    for _ in range(max_iter):
        changed = False
        for i in range(d.n-2, 0, -1):
            for j in range(d.m-2, 0, -1):
                if -half < bx[j]-cx[i] < half:
                    bm, cm = margins(i, j)
                    move_beam = bm > cm or (bm == cm and i >= j)
                    if move_beam:
                        bx[j] = cx[i] - half
                        _pack_left_of_conflict(bx, j, d.P1A)
                    else:
                        cx[i] = bx[j] - half
                        _pack_left_of_conflict(cx, i, d.P1)
                    changed = True
                    break
            if changed:
                break
        if not changed:
            break
    else:
        raise RuntimeError(f"TP{tp}: 干渉解消処理が規定回数内に収束しませんでした。")

    # 左側梁コーナー筋に干渉する柱筋を移動
    b2c, _ = _interference_map(cx, bx, d)
    hit = b2c[0]
    if hit is not None:
        cx3 = cx.copy()
        cx3[hit] = bx[0] - half
        for i in range(hit+1, d.n):
            cx3[i] = cx[i]
        for i in range(hit-1, 0, -1):
            cx3[i] = cx3[i+1] - d.P1
        cx = cx3

    return cx, bx, cx1, bx1, pc, pb


def _tp9_10(d: Derived, tp: int):
    """VBA「ルールEF」TP9・TP10。"""
    pc, pb, cx, bx, _, _ = _initial_arrays(d, right_pack=False)
    half = 0.5*(d.Dc+d.Db)
    b2c, _ = _interference_map(cx, bx, d)

    # 右梁コーナー筋
    hit = b2c[-1]
    if hit is not None:
        if cx[-1] - (bx[-1] + half) < (d.n-1-hit)*d.P1:
            cx[hit] = bx[-1] - half
        elif cx[hit] < bx[-1]:
            cx[hit] = bx[-1] - half
        else:
            cx[hit] = bx[-1] + half
            for i in range(hit+1, d.n-1):
                cx[i] = cx[i-1] + (cx[-1]-cx[hit])/(d.n-1-hit)

    # 左梁コーナー筋
    b2c, _ = _interference_map(cx, bx, d)
    hit = b2c[0]
    if hit is not None:
        if (bx[0]-half)-cx[0] < hit*d.P1:
            cx[hit] = bx[0] + half
        elif cx[hit] > bx[0]:
            cx[hit] = bx[0] + half
        else:
            cx[hit] = bx[0] - half
            for i in range(hit-1, -1, -1):
                cx[i] = cx[i+1] - (cx[hit]-cx[0])/hit

    # VBAのccr/ccl決定に相当
    ccr_candidates = [i for i, x in enumerate(cx) if bx[-1] > x]
    ccl_candidates = [i for i, x in enumerate(cx) if bx[0] < x]
    ccr = ccr_candidates[-1] if ccr_candidates else None
    ccl = ccl_candidates[0] if ccl_candidates else None

    # 交互に梁筋・柱筋を移動。VBAの「次の鉄筋」ラベルを状態ループに変換。
    if ccr is not None and ccl is not None:
        i, j = ccr, d.m-2
        for _ in range(d.n+d.m+10):
            if i == ccl-1 and j == 0:
                break
            if i < 0 or j < 0 or i+1 >= d.n or j+1 >= d.m:
                break
            if bx[j] > cx[i]:
                if bx[j+1]-d.P1A > cx[i+1]-half:
                    bx[j] = cx[i+1]-half
                else:
                    bx[j] = bx[j+1]-d.P1A
                j -= 1
            else:
                if cx[i+1]-d.P1 > bx[j+1]-half:
                    cx[i] = bx[j+1]-half
                else:
                    cx[i] = cx[i+1]-d.P1
                i -= 1

    # TP10のみVBAのF処理（TP9はEへジャンプしてFをスキップ）
    if tp == 10 and ccl is not None and ccr is not None:
        if ccl-1 >= 0 and d.n > 1 and d.m > 1:
            if cx[ccl-1] + pc < bx[0] + half:
                fl1c = bx[-1]-cx[ccl]
                fl2c = bx[-1]-bx[0]-half
                fl1b = bx[-1]-bx[1]
                fl2b = bx[-1]-bx[0]-pb
            else:
                fl1c = bx[-1]-cx[ccl]
                fl2c = bx[-1]-cx[ccl-1]-pc
                fl1b = bx[-1]-bx[1]
                fl2b = bx[-1]-bx[0]-pb
            fl1, fl2 = (fl1b, fl2b) if fl2b < fl2c else (fl1c, fl2c)
            if abs(fl1) > 1e-12:
                for i in range(ccl, ccr+1):
                    cx[i] = bx[-1] - (bx[-1]-cx[i])*fl2/fl1
                for j in range(1, d.m-1):
                    bx[j] = bx[-1] - (bx[-1]-bx[j])*fl2/fl1

    return cx, bx, pc, pb


def standard_deviation(cx, bx, cx_equal, bx_equal):
    """VBA「標準偏差2」。"""
    lc = cx_equal[-1]-cx_equal[0]
    lb = bx_equal[-1]-bx_equal[0]
    if abs(lc) < 1e-12 or abs(lb) < 1e-12:
        raise ValueError("標準偏差の基準長さが0です。")
    cxe = [cx_equal[0] + (cx_equal[-1]-cx_equal[0])*i/(len(cx_equal)-1)
           for i in range(len(cx_equal))]
    bxe = [bx_equal[0] + (bx_equal[-1]-bx_equal[0])*j/(len(bx_equal)-1)
           for j in range(len(bx_equal))]
    stc = sqrt(sum((x-y)**2 for x, y in zip(cxe, cx))/len(cx))/lc
    stb = sqrt(sum((x-y)**2 for x, y in zip(bxe, bx))/len(bx))/lb
    return stc+stb, stc, stb


def run_simulation(inp: Inputs) -> dict[str, Any]:
    """TP1～TP10を計算し、座標・余裕・判定・標準偏差を返す。"""
    base = numerical_input(inp)
    results = []
    for tp in range(1, 11):
        d = _fit_center_offset(base)
        if tp <= 8:
            cx, bx, cx1, bx1, pc, pb = _tp1_8(d, tp)
        else:
            cx, bx, pc, pb = _tp9_10(d, tp)
            # EFルールの標準偏差基準用初期座標
            _, _, cx1, bx1, _, _ = _initial_arrays(d, right_pack=False)

        ac = cx[1]-cx[0]-d.P1
        ab = bx[1]-bx[0]-d.P1A
        st, stc, stb = standard_deviation(cx, bx, cx1, bx1)
        results.append({
            "TP": tp,
            "column_coordinates": cx,
            "beam_coordinates": bx,
            "column_margin": ac,
            "beam_margin": ab,
            "judgement": "〇" if ac >= 0 and ab >= 0 else "×",
            "ST": st,
            "STc": stc,
            "STb": stb,
            "column_min_spacing": d.P1,
            "beam_min_spacing": d.P1A,
        })
    return {"derived": asdict(base), "results": results}


if __name__ == "__main__":
    # 動作確認用の仮入力。実際の設計条件に置き換えてください。
    sample = Inputs()
    output = run_simulation(sample)
    for item in output["results"]:
        print(
            f"TP{item['TP']:02d}: {item['judgement']}  "
            f"柱余裕={item['column_margin']:.2f} mm  "
            f"梁余裕={item['beam_margin']:.2f} mm  "
            f"ST={item['ST']:.6f}"
        )
