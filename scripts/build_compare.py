"""Atmos Compare page — one Deneb (Vega-Lite) visual: selected location | Lagos | Abuja.
Each column: monthly chart (complete ERA5 months) + summary card. Pixel layout from width/height, scale:null.
Fields (Power BI display names): MonthYearKey, Selected Location, Cmp Selected Metric, Cmp Obs, Cmp Normal,
Cmp Obs Lagos, Cmp Normal Lagos, Cmp Obs Abuja, Cmp Normal Abuja, Cmp Card, Cmp Card Lagos, Cmp Card Abuja, Cmp Caption.
"""
import json, sys

THEMES = {
    "dark": dict(INK="#FFFFFF", SUB="#C9D3E0", RAIN="#4FA3FF", NORM="#C9D3E0", WARM="#FF9F43", COOL="#4FA3FF",
                 COLBG="rgba(255,255,255,0.04)", COLSTROKE=None, CARD="#0B1426", CARDOP=0.25, CARDSTROKE=None,
                 ZERO="rgba(255,255,255,0.35)", GRID="rgba(255,255,255,0.08)", NORMWORD="grey"),
    "light": dict(INK="#0B1426", SUB="#5B6B80", RAIN="#1F6FD1", NORM="#0B1426", WARM="#F59A45", COOL="#1F6FD1",
                  COLBG="rgba(255,255,255,0.35)", COLSTROKE="#FFFFFF", CARD="#FFFFFF", CARDOP=0.55, CARDSTROKE="#FFFFFF",
                  ZERO="rgba(11,20,38,0.35)", GRID="rgba(11,20,38,0.08)", NORMWORD="dark"),
}

MONTHS = "['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']"


def card_split(field, i):
    return f"isValid(datum['{field}']) ? split(datum['{field}'],'|')[{i}] : ''"


def build(theme):
    T = THEMES[theme]
    tf = [
        {"calculate": "datum['Selected Location']", "as": "selName"},
        {"calculate": "datum['Cmp Selected Metric']", "as": "m"},
        {"calculate": "datum.m=='Day temperature' || datum.m=='Night temperature'", "as": "isTemp"},
        {"calculate": "[{k:0,role:'SELECTED',o:datum['Cmp Obs'],n:datum['Cmp Normal'],card:datum['Cmp Card']},"
                      "{k:1,role:'BENCHMARK',o:datum['Cmp Obs Lagos'],n:datum['Cmp Normal Lagos'],card:datum['Cmp Card Lagos']},"
                      "{k:2,role:'BENCHMARK',o:datum['Cmp Obs Abuja'],n:datum['Cmp Normal Abuja'],card:datum['Cmp Card Abuja']}]",
         "as": "slots"},
        {"flatten": ["slots"]},
        {"calculate": "datum.slots.k", "as": "k"},
        {"calculate": "datum.slots.role", "as": "role"},
        {"calculate": "datum.slots.o", "as": "o"},
        {"calculate": "datum.slots.n", "as": "n"},
        {"calculate": "datum.slots.card", "as": "card"},
        {"calculate": "isValid(datum.card) ? split(datum.card,'|')[0] : ''", "as": "name"},
        # drop a benchmark column when the selected location is that benchmark
        {"filter": "datum.k==0 || datum.name != datum.selName"},
        {"filter": "isValid(datum.o) && isValid(datum.n)"},
        {"calculate": "isValid(datum.card) ? split(datum.card,'|')[1] : ''", "as": "cLabel"},
        {"calculate": "isValid(datum.card) ? split(datum.card,'|')[2] : ''", "as": "cValue"},
        {"calculate": "isValid(datum.card) ? split(datum.card,'|')[3] : ''", "as": "cDetail"},
        {"calculate": "indexof(datum.cDetail, ' · ') >= 0 ? substring(datum.cDetail, 0, indexof(datum.cDetail, ' · ')) : datum.cDetail", "as": "dA"},
        {"calculate": "indexof(datum.cDetail, ' · ') >= 0 ? substring(datum.cDetail, indexof(datum.cDetail, ' · ') + 3) : ''", "as": "dB"},
        {"window": [{"op": "dense_rank", "as": "pi"}], "sort": [{"field": "k"}]},
        {"window": [{"op": "dense_rank", "as": "mi"}], "sort": [{"field": "MonthYearKey"}]},
        {"calculate": "datum.isTemp ? datum.o - datum.n : datum.o", "as": "v"},
        {"calculate": "datum.isTemp ? abs(datum.o - datum.n) : max(datum.o, datum.n)", "as": "reach"},
        {"joinaggregate": [{"op": "max", "field": "pi", "as": "np"}, {"op": "max", "field": "mi", "as": "nm"},
                           {"op": "max", "field": "reach", "as": "rmax"},
                           {"op": "max", "field": "v", "as": "vmax"}, {"op": "min", "field": "v", "as": "vmin"}]},
        # one shared scale for all columns. Display choices: temperature span at least 1.0 °C,
        # 15% room above/below for labels; rain from 0 with 15% headroom.
        {"calculate": "max(datum.vmax, 0)", "as": "tTop"},
        {"calculate": "min(datum.vmin, 0)", "as": "tBot"},
        {"calculate": "max(datum.tTop - datum.tBot, 1)", "as": "tSpan"},
        {"calculate": "datum.isTemp ? datum.tTop + 0.15*datum.tSpan : max(datum.rmax, 1) * 1.15", "as": "hi"},
        {"calculate": "datum.isTemp ? datum.tBot - 0.15*datum.tSpan : 0", "as": "lo"},
        # geometry
        {"calculate": "24", "as": "gap"},
        {"calculate": "(width - (datum.np-1)*datum.gap) / datum.np", "as": "pw"},
        {"calculate": "(datum.pi-1)*(datum.pw+datum.gap)", "as": "px0"},
        {"calculate": "datum.px0 + datum.pw", "as": "px1"},
        {"calculate": "16", "as": "pad"},
        {"calculate": "datum.px0 + 16", "as": "pxi0"},
        {"calculate": "datum.px1 - 16", "as": "pxi1"},
        {"calculate": "datum.px0 + 8", "as": "cx0"},
        {"calculate": "datum.px1 - 8", "as": "cx1"},
        {"calculate": "(datum.pw - 2*datum.pad) / datum.nm", "as": "bw"},
        {"calculate": "datum.px0 + datum.pad + (datum.mi-0.5)*datum.bw", "as": "xc"},
        {"calculate": "datum.xc - datum.bw*0.3", "as": "xa"},
        {"calculate": "datum.xc + datum.bw*0.3", "as": "xb"},
        {"calculate": "datum.xc - datum.bw*0.4", "as": "na"},
        {"calculate": "datum.xc + datum.bw*0.4", "as": "nb"},
        {"calculate": "height - 22", "as": "capY"},
        {"calculate": "height - 36", "as": "cy1"},
        {"calculate": "datum.cy1 - 132", "as": "cy0"},
        {"calculate": "datum.cy0 - 14", "as": "monY"},
        {"calculate": "datum.monY - 22", "as": "pBot"},
        {"calculate": "64", "as": "pTop"},
        {"calculate": "datum.pBot - (datum.v - datum.lo)/(datum.hi - datum.lo)*(datum.pBot - datum.pTop)", "as": "yv"},
        {"calculate": "datum.pBot - (0 - datum.lo)/(datum.hi - datum.lo)*(datum.pBot - datum.pTop)", "as": "y0"},
        {"calculate": "datum.pBot - (datum.n - datum.lo)/(datum.hi - datum.lo)*(datum.pBot - datum.pTop)", "as": "yn"},
        {"calculate": "datum.isTemp ? (datum.v >= 0 ? datum.yv - 4 : datum.yv + 4) : min(datum.yv, datum.yn) - 4", "as": "ylab"},
        {"calculate": "datum.isTemp ? (datum.v >= 0 ? 'bottom' : 'top') : 'bottom'", "as": "lbase"},
        {"calculate": "datum.isTemp ? (datum.v >= 0 ? '" + T["WARM"] + "' : '" + T["COOL"] + "') : '" + T["RAIN"] + "'", "as": "col"},
        {"calculate": "round(datum.v*10)/10", "as": "vr"},
        {"calculate": "datum.isTemp ? ((datum.vr > 0 ? '+' : (datum.vr < 0 ? '−' : '')) + format(abs(datum.vr), '.1f')) : (datum.m=='Rain days' ? format(datum.o, 'd') : format(datum.o, ',.0f'))", "as": "lab"},
        {"calculate": MONTHS + "[(datum.MonthYearKey % 100) - 1]", "as": "mon"},
        {"calculate": "datum.mon + ' ' + floor(datum.MonthYearKey/100)", "as": "monFull"},
        {"calculate": "datum.m=='Rainfall' ? ' mm' : (datum.m=='Rain days' ? ' days' : '°C')", "as": "unit"},
        {"calculate": "datum.m=='Rain days' ? format(datum.o,'d') + datum.unit : format(datum.o, datum.isTemp ? '.1f' : ',.1f') + datum.unit", "as": "tObs"},
        {"calculate": "format(datum.n, datum.isTemp ? '.1f' : (datum.m=='Rain days' ? '.1f' : ',.1f')) + datum.unit", "as": "tNorm"},
        {"calculate": "datum.isTemp ? ((datum.o-datum.n>=0?'+':'') + format(datum.o-datum.n,'.1f') + '°C') : (datum.n > 0 ? format(datum.o/datum.n, '.0%') + ' of normal' : 'normal is 0')", "as": "tDiff"},
    ]

    first_month = "datum.mi==1"
    first_row = "datum.mi==1"
    rect_col = {"type": "rect", "color": T["COLBG"], "cornerRadius": 12}
    if T["COLSTROKE"]:
        rect_col.update({"stroke": T["COLSTROKE"], "strokeOpacity": 0.6, "strokeWidth": 1})
    rect_card = {"type": "rect", "color": T["CARD"], "opacity": T["CARDOP"], "cornerRadius": 12}
    if T["CARDSTROKE"]:
        rect_card.update({"stroke": T["CARDSTROKE"], "strokeWidth": 1, "strokeOpacity": 0.9})

    def xy(x="xa", x2="xb", y="yv", y2="y0"):
        return {"x": {"field": x, "type": "quantitative", "scale": None}, "x2": {"field": x2},
                "y": {"field": y, "type": "quantitative", "scale": None}, "y2": {"field": y2}}

    tooltip = [{"field": "name", "title": "Location"}, {"field": "monFull", "title": "Month"},
               {"field": "tObs", "title": "Observed (ERA5)"}, {"field": "tNorm", "title": "1991–2020 normal"},
               {"field": "tDiff", "title": "Difference"}]

    layer = [
        # column background
        {"transform": [{"filter": first_month}], "mark": rect_col,
         "encoding": {"x": {"field": "px0", "type": "quantitative", "scale": None}, "x2": {"field": "px1"},
                      "y": {"value": 0}, "y2": {"value": {"expr": "height - 34"}}}},
        # role tag
        {"transform": [{"filter": first_month}],
         "mark": {"type": "text", "align": "left", "baseline": "top", "fontSize": 11, "fontWeight": 600,
                  "color": T["SUB"], "letterSpacing": 0.6},
         "encoding": {"x": {"field": "px0", "type": "quantitative", "scale": None}, "xOffset": {"value": 16},
                      "y": {"value": 14}, "text": {"field": "role"}}},
        # location name
        {"transform": [{"filter": first_month}],
         "mark": {"type": "text", "align": "left", "baseline": "top", "fontSize": 17, "fontWeight": 600,
                  "color": T["INK"], "limit": {"expr": "datum.pw - 32"}},
         "encoding": {"x": {"field": "px0", "type": "quantitative", "scale": None}, "xOffset": {"value": 16},
                      "y": {"value": 30}, "text": {"field": "name"}}},
        # zero / baseline rule
        {"transform": [{"filter": first_month}],
         "mark": {"type": "rule", "color": T["ZERO"], "strokeWidth": 1},
         "encoding": {"x": {"field": "pxi0", "type": "quantitative", "scale": None},
                      "x2": {"field": "pxi1"},
                      "y": {"field": "y0", "type": "quantitative", "scale": None}}},
        # bars
        {"params": [{"name": "hv", "select": {"type": "point", "on": "mouseover", "clear": "mouseout",
                                               "fields": ["MonthYearKey", "pi"]}}],
         "mark": {"type": "rect", "cornerRadius": 3},
         "encoding": {**xy(), "color": {"field": "col", "type": "nominal", "scale": None},
                      "opacity": {"condition": {"param": "hv", "empty": True, "value": 0.95}, "value": 0.45},
                      "tooltip": tooltip}},
        # normal tick (rain metrics only)
        {"transform": [{"filter": "!datum.isTemp"}],
         "mark": {"type": "rule", "color": T["NORM"], "strokeWidth": 2, "opacity": 0.9},
         "encoding": {"x": {"field": "na", "type": "quantitative", "scale": None}, "x2": {"field": "nb"},
                      "y": {"field": "yn", "type": "quantitative", "scale": None}, "tooltip": tooltip}},
        # value labels
        {"transform": [{"filter": "datum.lbase=='bottom'"}],
         "mark": {"type": "text", "align": "center", "baseline": "bottom", "fontSize": 11, "color": T["SUB"]},
         "encoding": {"x": {"field": "xc", "type": "quantitative", "scale": None},
                      "y": {"field": "ylab", "type": "quantitative", "scale": None}, "text": {"field": "lab"}}},
        {"transform": [{"filter": "datum.lbase=='top'"}],
         "mark": {"type": "text", "align": "center", "baseline": "top", "fontSize": 11, "color": T["SUB"]},
         "encoding": {"x": {"field": "xc", "type": "quantitative", "scale": None},
                      "y": {"field": "ylab", "type": "quantitative", "scale": None}, "text": {"field": "lab"}}},
        # month labels
        {"mark": {"type": "text", "align": "center", "baseline": "bottom", "fontSize": 11, "color": T["SUB"]},
         "encoding": {"x": {"field": "xc", "type": "quantitative", "scale": None},
                      "y": {"field": "monY", "type": "quantitative", "scale": None}, "text": {"field": "mon"}}},
        # card block
        {"transform": [{"filter": first_month}], "mark": rect_card,
         "encoding": {"x": {"field": "cx0", "type": "quantitative", "scale": None},
                      "x2": {"field": "cx1"},
                      "y": {"field": "cy0", "type": "quantitative", "scale": None}, "y2": {"field": "cy1"}}},
        {"transform": [{"filter": first_month}],
         "mark": {"type": "text", "align": "left", "baseline": "top", "fontSize": 11, "fontWeight": 600,
                  "color": T["SUB"], "letterSpacing": 0.6},
         "encoding": {"x": {"field": "px0", "type": "quantitative", "scale": None}, "xOffset": {"value": 24},
                      "y": {"field": "cy0", "type": "quantitative", "scale": None}, "yOffset": {"value": 16},
                      "text": {"field": "cLabel"}}},
        {"transform": [{"filter": first_month}],
         "mark": {"type": "text", "align": "left", "baseline": "top", "fontSize": 30, "font": "Segoe UI Light",
                  "color": T["INK"]},
         "encoding": {"x": {"field": "px0", "type": "quantitative", "scale": None}, "xOffset": {"value": 24},
                      "y": {"field": "cy0", "type": "quantitative", "scale": None}, "yOffset": {"value": 36},
                      "text": {"field": "cValue"}}},
        {"transform": [{"filter": first_month}],
         "mark": {"type": "text", "align": "left", "baseline": "bottom", "fontSize": 12, "color": T["SUB"],
                  "limit": {"expr": "datum.pw - 48"}},
         "encoding": {"x": {"field": "px0", "type": "quantitative", "scale": None}, "xOffset": {"value": 24},
                      "y": {"field": "cy1", "type": "quantitative", "scale": None}, "yOffset": {"value": -34},
                      "text": {"field": "dA"}}},
        {"transform": [{"filter": first_month}],
         "mark": {"type": "text", "align": "left", "baseline": "bottom", "fontSize": 12, "color": T["SUB"],
                  "limit": {"expr": "datum.pw - 48"}},
         "encoding": {"x": {"field": "px0", "type": "quantitative", "scale": None}, "xOffset": {"value": 24},
                      "y": {"field": "cy1", "type": "quantitative", "scale": None}, "yOffset": {"value": -16},
                      "text": {"field": "dB"}}},
        # caption (bottom-left) and legend (bottom-right), once
        {"transform": [{"filter": "datum.mi==1 && datum.pi==1"}],
         "mark": {"type": "text", "align": "left", "baseline": "bottom", "fontSize": 11, "color": T["SUB"],
                  "limit": {"expr": "width - 320"}},
         "encoding": {"x": {"value": 0}, "y": {"value": {"expr": "height"}}, "text": {"field": "Cmp Caption"}}},
        {"transform": [{"filter": "datum.mi==1 && datum.pi==1"},
                       {"calculate": "datum.isTemp ? 'Bars = difference from normal · orange warmer, blue cooler' : 'Bars = observed · " + T["NORMWORD"] + " mark = 1991–2020 normal'", "as": "leg"}],
         "mark": {"type": "text", "align": "right", "baseline": "bottom", "fontSize": 11, "color": T["SUB"]},
         "encoding": {"x": {"value": {"expr": "width"}}, "y": {"value": {"expr": "height"}}, "text": {"field": "leg"}}},
    ]

    return {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {"name": "dataset"},
        "width": "container", "height": "container", "padding": 0,
        "config": {"view": {"stroke": None}, "font": "Segoe UI", "background": None},
        "transform": tf,
        "layer": layer,
    }


if __name__ == "__main__":
    for th in ("dark", "light"):
        s = build(th)
        suffix = "" if th == "dark" else "_light"
        json.dump(s, open(f"cmp_chart{suffix}_v1.json", "w"), ensure_ascii=False, indent=1)
        json.dump(s, open(f"cmp_chart{suffix}_v1.min.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print("built")
