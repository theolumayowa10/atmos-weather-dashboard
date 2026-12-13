"""Atmos Planning: "Why this recommendation?" report-page tooltip visuals (320x240).

One Deneb visual per tooltip page. Fields (display names): verdict measure, test measure,
Pln Rule Status, Pln Rule Source, Pln Rule Limitation, Pln Tip Caveat.
Each page is filtered on Dim_Rule[RuleID] (Spray AG1-AG3, Field work AG5, Heat AG6, Maize AG7).
Lines: verdict / test parts (split on " · ") / Status / Source / Limitation (wrapped) / caveat.
Wrapping uses a greedy regex in Vega expressions; lineBreak "\n" renders the lines.
"""
import json

PAGES = {
    "spray": ("Pln Tip Spray Verdict", "Pln Tip Spray Test"),
    "fw": ("Pln Tip FW Verdict", "Pln Tip FW Test"),
    "heat": ("Pln Tip Heat Verdict", "Pln Tip Heat Test"),
    "maize": ("Pln Tip Maize Verdict", "Pln Tip Maize Test"),
}
BG, INK, SUB, DIM, RULE = "#111C30", "#FFFFFF", "#C9D3E0", "#8E9BB0", "rgba(255,255,255,0.12)"
WRAP = 58      # characters per line at 10 px in 292 px
LH = 13        # line height


def wrap(f):
    return (f"split(trim(replace(datum['{f}'] + '', regexp('(.{{1,{WRAP}}})(\\\\s+|$)', 'g'), '$1\\n')), '\\n')")


def spec(verdict, test):
    tf = [
        {"window": [{"op": "row_number", "as": "__rn"}]},
        {"filter": "datum.__rn == 1"},
        {"calculate": f"isValid(datum['{verdict}']) ? datum['{verdict}'] : 'No forecast for this cell'", "as": "_v"},
        {"calculate": f"isValid(datum['{test}']) ? join(split(datum['{test}'], ' · '), '\\n') : ''", "as": "_t"},
        {"calculate": f"isValid(datum['{test}']) ? length(split(datum['{test}'], ' · ')) : 0", "as": "_tn"},
        {"calculate": f"'Status: ' + datum['Pln Rule Status']", "as": "_s0"},
        {"calculate": wrap("_s0"), "as": "_sa"},
        {"calculate": f"'Source: ' + datum['Pln Rule Source']", "as": "_r0"},
        {"calculate": wrap("_r0"), "as": "_ra"},
        {"calculate": f"'Limitation: ' + datum['Pln Rule Limitation']", "as": "_l0"},
        {"calculate": wrap("_l0"), "as": "_la"},
        {"calculate": "join(datum._sa, '\\n')", "as": "_s"},
        {"calculate": "join(datum._ra, '\\n')", "as": "_r"},
        {"calculate": "join(datum._la, '\\n')", "as": "_l"},
        {"calculate": "14", "as": "_yv"},
        {"calculate": "36", "as": "_yt"},
        {"calculate": f"datum._yt + datum._tn * {LH} + 8", "as": "_yline"},
        {"calculate": "datum._yline + 8", "as": "_ys"},
        {"calculate": f"datum._ys + length(datum._sa) * {LH} + 3", "as": "_yr"},
        {"calculate": f"datum._yr + length(datum._ra) * {LH} + 3", "as": "_yl"},
    ]

    def t(field, yfield, size=10, col=SUB, weight=None, style=None):
        m = {"type": "text", "align": "left", "baseline": "top", "fontSize": size, "color": col,
             "lineBreak": "\n", "lineHeight": LH}
        if weight:
            m["fontWeight"] = weight
        if style:
            m["fontStyle"] = style
        return {"mark": m, "encoding": {"x": {"value": 14}, "y": {"field": yfield, "type": "quantitative", "scale": None},
                                        "text": {"field": field}}}

    layers = [
        {"mark": {"type": "rect", "color": BG, "cornerRadius": 10},
         "encoding": {"x": {"value": 0}, "x2": {"value": {"expr": "width"}}, "y": {"value": 0},
                      "y2": {"value": {"expr": "height"}}}},
        {"mark": {"type": "text", "align": "left", "baseline": "top", "fontSize": 12, "fontWeight": 600, "color": INK,
                  "limit": 292},
         "encoding": {"x": {"value": 14}, "y": {"value": 14}, "text": {"field": "_v"}}},
        t("_t", "_yt", 10, SUB),
        {"mark": {"type": "rule", "color": RULE},
         "encoding": {"x": {"value": 14}, "x2": {"value": {"expr": "width - 14"}},
                      "y": {"field": "_yline", "type": "quantitative", "scale": None}}},
        t("_s", "_ys", 10, INK, 600),
        t("_r", "_yr", 10, SUB),
        t("_l", "_yl", 10, SUB),
        {"mark": {"type": "text", "align": "left", "baseline": "bottom", "fontSize": 9.5, "fontStyle": "italic",
                  "color": DIM},
         "encoding": {"x": {"value": 14}, "y": {"value": {"expr": "height - 12"}}, "text": {"field": "Pln Tip Caveat"}}},
    ]
    return {"$schema": "https://vega.github.io/schema/vega-lite/v5.json", "data": {"name": "dataset"},
            "width": "container", "height": "container", "padding": 0,
            "config": {"view": {"stroke": None}, "font": "Segoe UI", "background": None},
            "transform": tf, "layer": layers}


if __name__ == "__main__":
    for k, (v, t_) in PAGES.items():
        s = spec(v, t_)
        json.dump(s, open(f"pln_tip_{k}.json", "w"), indent=1, ensure_ascii=False)
        json.dump(s, open(f"pln_tip_{k}.min.json", "w"), separators=(",", ":"), ensure_ascii=False)
    print("ok")
