"""Atmos Unusual page — one Deneb (Vega-Lite) visual, pixel layout (scale:null), one row per scored day.
Fields: Date, Selected Location, Unu Label, Unu ZTmax, Unu ZTmin, Unu Rain, Unu P95, Unu Roll30 Dep, Unu Roll30 Pct,
Unu Card 1..4, Unu Caption.  Visual filter: Unu Scored is 1.
Left: ISOLATED EXTREMES (calendar of daily flags) over PERSISTENT DEPARTURE (30-day mean departure). Right: 4 cards.
"""
import json

THEMES = {
    "dark": dict(INK="#FFFFFF", SUB="#C9D3E0", PANEL="rgba(255,255,255,0.04)", PSTROKE=None,
                 CARD="#0B1426", CARDOP=0.25, CSTROKE=None, NONE="rgba(255,255,255,0.10)",
                 ZERO="rgba(255,255,255,0.35)", HOT="#FF6B4A", WARMN="#FF9F43", COOLD="#4FA3FF",
                 COOLN="#8FD0FF", WET="#2EC4B6", MULTI="#C792EA", LINE="#FF9F43", AREA="#FF9F43"),
    "light": dict(INK="#0B1426", SUB="#5B6B80", PANEL="rgba(255,255,255,0.35)", PSTROKE="#FFFFFF",
                  CARD="#FFFFFF", CARDOP=0.55, CSTROKE="#FFFFFF", NONE="rgba(11,20,38,0.08)",
                  ZERO="rgba(11,20,38,0.35)", HOT="#D2372C", WARMN="#F59A45", COOLD="#1F6FD1",
                  COOLN="#6FA8E6", WET="#1A9E92", MULTI="#8E5BC7", LINE="#F59A45", AREA="#F59A45"),
}

LEFT_W = "width - 392"   # left area width (cards column 368 + 24 gap)


def build(theme):
    T = THEMES[theme]
    cat_color = (
        "datum.cat=='Hot day' ? '{HOT}' : datum.cat=='Warm night' ? '{WARMN}' : datum.cat=='Cool day' ? '{COOLD}' : "
        "datum.cat=='Cool night' ? '{COOLN}' : datum.cat=='Very wet day' ? '{WET}' : datum.cat=='More than one' ? '{MULTI}' : '{NONE}'"
    ).format(**T)
    tf = [
        {"calculate": "time(toDate(datum['Date']))", "as": "t"},
        {"calculate": "round(datum.t / 86400000)", "as": "dn"},
        {"calculate": "datum['Unu Label']", "as": "lab"},
        {"calculate": "!isValid(datum.lab) || datum.lab=='None' ? 'Not flagged' : (indexof(datum.lab, ',') >= 0 ? 'More than one' : datum.lab)", "as": "cat"},
        {"calculate": cat_color, "as": "col"},
        {"joinaggregate": [{"op": "min", "field": "dn", "as": "dnMin"}, {"op": "max", "field": "dn", "as": "dnMax"},
                           {"op": "max", "field": "Unu Roll30 Dep", "as": "rMax"}, {"op": "min", "field": "Unu Roll30 Dep", "as": "rMin"}]},
        {"calculate": "(datum.dnMin + 3) % 7", "as": "r0"},
        {"calculate": "(datum.dn + 3) % 7", "as": "row"},
        {"calculate": "floor((datum.dn - datum.dnMin + datum.r0) / 7)", "as": "wk"},
        {"calculate": "floor((datum.dnMax - datum.dnMin + datum.r0) / 7) + 1", "as": "nWk"},
        # geometry: left area
        {"calculate": LEFT_W, "as": "LW"},
        {"calculate": "16", "as": "pad"},
        {"calculate": "36", "as": "lblW"},
        {"calculate": "min(15, (datum.LW - 2*datum.pad - datum.lblW) / datum.nWk)", "as": "cw"},
        {"calculate": "datum.pad + datum.lblW + datum.wk * datum.cw", "as": "cx0"},
        {"calculate": "datum.cx0 + datum.cw - 2", "as": "cx1"},
        {"calculate": "76 + datum.row * datum.cw", "as": "cy0"},
        {"calculate": "datum.cy0 + datum.cw - 2", "as": "cy1"},
        # departure panel
        {"calculate": "76 + 7 * datum.cw + 64", "as": "pBtop"},
        {"calculate": "datum.pBtop + 70", "as": "dTop"},
        {"calculate": "height - 70", "as": "dBot"},
        {"calculate": "max(datum.rMax, 0) + 0.15 * max(max(datum.rMax, 0) - min(datum.rMin, 0), 0.5)", "as": "hi"},
        {"calculate": "min(datum.rMin, 0)", "as": "lo"},
        {"calculate": "datum.pad + datum.lblW + (datum.dn - datum.dnMin) / max(datum.dnMax - datum.dnMin, 1) * (datum.LW - 2*datum.pad - datum.lblW)", "as": "lx"},
        {"calculate": "datum.dBot - (datum['Unu Roll30 Dep'] - datum.lo) / (datum.hi - datum.lo) * (datum.dBot - datum.dTop)", "as": "ly"},
        {"calculate": "datum.dBot - (0 - datum.lo) / (datum.hi - datum.lo) * (datum.dBot - datum.dTop)", "as": "ly0"},
        # labels
        {"calculate": "['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][month(toDate(datum['Date']))]", "as": "mon"},
        {"calculate": "date(toDate(datum['Date']))", "as": "dom"},
        {"calculate": "datum.mon + (datum.mon=='Jan' || (datum.dom==1 && datum.dn - datum.dnMin < 31) || (datum.dn==datum.dnMin && datum.dom<=15) ? ' ' + year(toDate(datum['Date'])) : '')", "as": "monLab"},
        {"calculate": "timeFormat(toDate(datum['Date']), '%a %d %b %Y')", "as": "dTxt"},
        {"calculate": "isValid(datum['Unu ZTmax']) ? format(datum['Unu ZTmax'], '+.1f') + ' SD' : '–'", "as": "zxTxt"},
        {"calculate": "isValid(datum['Unu ZTmin']) ? format(datum['Unu ZTmin'], '+.1f') + ' SD' : '–'", "as": "znTxt"},
        {"calculate": "isValid(datum['Unu Rain']) ? format(datum['Unu Rain'], '.1f') + ' mm (P95 ' + format(datum['Unu P95'], '.1f') + ' mm)' : '–'", "as": "rTxt"},
        {"calculate": "isValid(datum['Unu Roll30 Dep']) ? format(datum['Unu Roll30 Dep'], '+.1f') + '°C' : '–'", "as": "depTxt"},
        {"calculate": "isValid(datum['Unu Roll30 Pct']) ? format(datum['Unu Roll30 Pct'], '.0%') : '–'", "as": "pctTxt"},
        # cards (right column)
        {"calculate": "width - 368", "as": "kx0"},
        {"calculate": "width", "as": "kx1"},
        {"calculate": "(height - 3*12) / 4", "as": "kh"},
        {"calculate": "isValid(datum['Unu Caption']) ? split(datum['Unu Caption'], '|') : ['','']", "as": "cap"},
    ]

    def px(f):
        return {"field": f, "type": "quantitative", "scale": None}

    rect_panel = {"type": "rect", "color": T["PANEL"], "cornerRadius": 12}
    if T["PSTROKE"]:
        rect_panel.update({"stroke": T["PSTROKE"], "strokeOpacity": 0.6, "strokeWidth": 1})
    rect_card = {"type": "rect", "color": T["CARD"], "opacity": T["CARDOP"], "cornerRadius": 12}
    if T["CSTROKE"]:
        rect_card.update({"stroke": T["CSTROKE"], "strokeWidth": 1, "strokeOpacity": 0.9})

    first = "datum.dn==datum.dnMin"
    txt = lambda size, color, **kw: dict({"type": "text", "align": "left", "baseline": "top", "fontSize": size, "color": color}, **kw)

    layer = [
        # panel backgrounds
        {"transform": [{"filter": first}], "mark": rect_panel,
         "encoding": {"x": {"value": 0}, "x2": {"value": {"expr": LEFT_W}}, "y": {"value": 0}, "y2": px("pBtop")}},
        {"transform": [{"filter": first}, {"calculate": "datum.pBtop + 12", "as": "b0"}, {"calculate": "height - 44", "as": "b1"}],
         "mark": rect_panel, "encoding": {"x": {"value": 0}, "x2": {"value": {"expr": LEFT_W}}, "y": px("b0"), "y2": px("b1")}},
        # titles
        {"transform": [{"filter": first}], "mark": txt(11, T["SUB"], fontWeight=600, letterSpacing=0.6),
         "encoding": {"x": {"value": 16}, "y": {"value": 14}, "text": {"value": "ISOLATED EXTREMES"}}},
        {"transform": [{"filter": first}], "mark": txt(15, T["INK"], fontWeight=600),
         "encoding": {"x": {"value": 16}, "y": {"value": 30}, "text": {"value": "Days flagged by the daily rule"}}},
        {"transform": [{"filter": first}, {"calculate": "datum.pBtop + 26", "as": "ty"}], "mark": txt(11, T["SUB"], fontWeight=600, letterSpacing=0.6),
         "encoding": {"x": {"value": 16}, "y": px("ty"), "text": {"value": "PERSISTENT DEPARTURE"}}},
        {"transform": [{"filter": first}, {"calculate": "datum.pBtop + 42", "as": "ty"}], "mark": txt(15, T["INK"], fontWeight=600),
         "encoding": {"x": {"value": 16}, "y": px("ty"), "text": {"value": "Last 30 days vs 1991–2020, daily mean temperature"}}},
        # weekday labels
        {"transform": [{"filter": first}, {"calculate": "[0,2,4,6]", "as": "rs"}, {"flatten": ["rs"]},
                       {"calculate": "76 + datum.rs * datum.cw + datum.cw/2 - 1", "as": "wy"},
                       {"calculate": "['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][datum.rs]", "as": "wl"}],
         "mark": {"type": "text", "align": "left", "baseline": "middle", "fontSize": 10, "color": T["SUB"]},
         "encoding": {"x": {"value": 16}, "y": px("wy"), "text": {"field": "wl"}}},
        # month labels (on the 1st, and the first day)
        {"transform": [{"filter": "datum.dom==1 || (" + first + " && datum.dom<=15)"}, {"calculate": "70", "as": "my"}],
         "mark": {"type": "text", "align": "left", "baseline": "bottom", "fontSize": 10, "color": T["SUB"]},
         "encoding": {"x": px("cx0"), "y": px("my"), "text": {"field": "monLab"}}},
        # calendar cells
        {"params": [{"name": "hov", "select": {"type": "point", "on": "mouseover", "clear": "mouseout", "fields": ["dn"]}}],
         "mark": {"type": "rect", "cornerRadius": 2},
         "encoding": {"x": px("cx0"), "x2": {"field": "cx1"}, "y": px("cy0"), "y2": {"field": "cy1"},
                      "color": {"field": "col", "type": "nominal", "scale": None},
                      "opacity": {"condition": {"param": "hov", "empty": True, "value": 1}, "value": 0.35},
                      "tooltip": [{"field": "dTxt", "title": "Date"}, {"field": "cat", "title": "Flag"},
                                  {"field": "zxTxt", "title": "Daytime high vs normal"},
                                  {"field": "znTxt", "title": "Night-time low vs normal"},
                                  {"field": "rTxt", "title": "Rain"}]}},
        # legend under calendar
        {"transform": [{"filter": first},
                       {"calculate": "[{n:'Hot day',c:'%s'},{n:'Warm night',c:'%s'},{n:'Cool day',c:'%s'},{n:'Cool night',c:'%s'},{n:'Very wet day',c:'%s'},{n:'More than one',c:'%s'},{n:'Not flagged',c:'%s'}]"
                                     % (T["HOT"], T["WARMN"], T["COOLD"], T["COOLN"], T["WET"], T["MULTI"], T["NONE"]), "as": "lg"},
                       {"flatten": ["lg"]}, {"window": [{"op": "row_number", "as": "li"}]},
                       {"calculate": "datum.pad + datum.lblW + (datum.li - 1) * 104", "as": "lx0"},
                       {"calculate": "datum.lx0 + 10", "as": "lx1"},
                       {"calculate": "76 + 7 * datum.cw + 16", "as": "ly0"},
                       {"calculate": "datum.ly0 + 10", "as": "ly1"},
                       {"calculate": "datum.lx0 + 15", "as": "ltx"},
                       {"calculate": "datum.ly0 + 5", "as": "lty"}],
         "layer": [
             {"mark": {"type": "rect", "cornerRadius": 2},
              "encoding": {"x": px("lx0"), "x2": {"field": "lx1"}, "y": px("ly0"), "y2": {"field": "ly1"},
                           "color": {"field": "lg.c", "type": "nominal", "scale": None}}},
             {"mark": {"type": "text", "align": "left", "baseline": "middle", "fontSize": 11, "color": T["SUB"]},
              "encoding": {"x": px("ltx"), "y": px("lty"), "text": {"field": "lg.n"}}}]},
        # departure: zero line
        {"transform": [{"filter": first}, {"calculate": "datum.pad + datum.lblW", "as": "zx0"}, {"calculate": "datum.LW - datum.pad", "as": "zx1"}],
         "mark": {"type": "rule", "color": T["ZERO"], "strokeWidth": 1},
         "encoding": {"x": px("zx0"), "x2": {"field": "zx1"}, "y": px("ly0")}},
        {"transform": [{"filter": first}, {"calculate": "datum.ly0", "as": "zy"}],
         "mark": {"type": "text", "align": "right", "baseline": "middle", "fontSize": 10, "color": T["SUB"]},
         "encoding": {"x": {"value": 46}, "y": px("zy"), "text": {"value": "normal"}}},
        # departure: area + line
        {"transform": [{"filter": "isValid(datum['Unu Roll30 Dep'])"},
                       {"calculate": "(datum.LW - 2*datum.pad - datum.lblW) / max(datum.dnMax - datum.dnMin, 1)", "as": "dw"},
                       {"calculate": "datum.lx - datum.dw/2", "as": "ax0"}, {"calculate": "datum.lx + datum.dw/2 + 0.6", "as": "ax1"}],
         "mark": {"type": "rect", "color": T["AREA"], "opacity": 0.18},
         "encoding": {"x": px("ax0"), "x2": {"field": "ax1"}, "y": px("ly"), "y2": {"field": "ly0"}}},
        {"transform": [{"filter": "isValid(datum['Unu Roll30 Dep'])"}],
         "mark": {"type": "line", "color": T["LINE"], "strokeWidth": 2, "interpolate": "monotone"},
         "encoding": {"x": px("lx"), "y": px("ly"), "order": {"field": "dn"}}},
        # departure: hover dots
        {"transform": [{"filter": "isValid(datum['Unu Roll30 Dep'])"}],
         "params": [{"name": "hl", "select": {"type": "point", "on": "mouseover", "nearest": True, "clear": "mouseout", "fields": ["dn"]}}],
         "mark": {"type": "point", "filled": True, "size": 40, "color": T["LINE"]},
         "encoding": {"x": px("lx"), "y": px("ly"),
                      "opacity": {"condition": {"param": "hl", "empty": False, "value": 1}, "value": 0},
                      "tooltip": [{"field": "dTxt", "title": "Date"}, {"field": "depTxt", "title": "30-day mean vs normal"},
                                  {"field": "pctTxt", "title": "Days above normal"}]}},
        # departure: value labels at max and last point
        {"transform": [{"filter": "isValid(datum['Unu Roll30 Dep'])"},
                       {"joinaggregate": [{"op": "max", "field": "dn", "as": "dl"}]}, {"filter": "datum.dn==datum.dl"},
                       {"calculate": "datum.ly - 14", "as": "vy"}],
         "mark": {"type": "text", "align": "right", "baseline": "bottom", "fontSize": 12, "fontWeight": 600, "color": T["INK"]},
         "encoding": {"x": px("lx"), "y": px("vy"), "text": {"field": "depTxt"}}},
        # departure month ticks
        {"transform": [{"filter": "datum.dom==1"}, {"calculate": "datum.dBot + 14", "as": "my"}],
         "mark": {"type": "text", "align": "center", "baseline": "top", "fontSize": 10, "color": T["SUB"]},
         "encoding": {"x": px("lx"), "y": px("my"), "text": {"field": "mon"}}},
        # caption, two lines
        {"transform": [{"filter": first}, {"calculate": "datum.cap[0]", "as": "c0"}, {"calculate": "height - 18", "as": "y0"}],
         "mark": {"type": "text", "align": "left", "baseline": "bottom", "fontSize": 11, "color": T["SUB"], "limit": {"expr": LEFT_W}},
         "encoding": {"x": {"value": 0}, "y": px("y0"), "text": {"field": "c0"}}},
        {"transform": [{"filter": first}, {"calculate": "datum.cap[1]", "as": "c1"}, {"calculate": "height", "as": "y1"}],
         "mark": {"type": "text", "align": "left", "baseline": "bottom", "fontSize": 11, "color": T["SUB"], "limit": {"expr": LEFT_W}},
         "encoding": {"x": {"value": 0}, "y": px("y1"), "text": {"field": "c1"}}},
    ]

    # cards
    for i in range(4):
        f = f"Unu Card {i+1}"
        base = [{"filter": first},
                {"calculate": f"isValid(datum['{f}']) ? split(datum['{f}'], '|') : ['','','']", "as": "p"},
                {"calculate": f"{i} * (datum.kh + 12)", "as": "ky0"},
                {"calculate": "datum.ky0 + datum.kh", "as": "ky1"}]
        layer += [
            {"transform": base, "mark": rect_card,
             "encoding": {"x": px("kx0"), "x2": {"field": "kx1"}, "y": px("ky0"), "y2": {"field": "ky1"}}},
            {"transform": base + [{"calculate": "datum.p[0]", "as": "s"}],
             "mark": txt(11, T["SUB"], fontWeight=600, letterSpacing=0.6),
             "encoding": {"x": px("kx0"), "xOffset": {"value": 20}, "y": px("ky0"), "yOffset": {"value": 18}, "text": {"field": "s"}}},
            {"transform": base + [{"calculate": "datum.p[1]", "as": "s"}],
             "mark": txt(28, T["INK"], font="Segoe UI Light", limit=328),
             "encoding": {"x": px("kx0"), "xOffset": {"value": 20}, "y": px("ky0"), "yOffset": {"value": 38}, "text": {"field": "s"}}},
            {"transform": base + [{"calculate": "datum.p[2]", "as": "s"}],
             "mark": {"type": "text", "align": "left", "baseline": "bottom", "fontSize": 12, "color": T["SUB"], "limit": 328},
             "encoding": {"x": px("kx0"), "xOffset": {"value": 20}, "y": px("ky1"), "yOffset": {"value": -16}, "text": {"field": "s"}}},
        ]

    return {"$schema": "https://vega.github.io/schema/vega-lite/v5.json", "data": {"name": "dataset"},
            "width": "container", "height": "container", "padding": 0,
            "config": {"view": {"stroke": None}, "font": "Segoe UI", "background": None},
            "transform": tf, "layer": layer}


if __name__ == "__main__":
    for th in ("dark", "light"):
        s = build(th)
        sfx = "" if th == "dark" else "_light"
        json.dump(s, open(f"unu_chart{sfx}_v1.json", "w"), ensure_ascii=False, indent=1)
        json.dump(s, open(f"unu_chart{sfx}_v1.min.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print("built")
