"""Atmos Planning page: five Deneb (Vega-Lite) visuals, pixel layout (scale:null).

pln_heat_map  Outdoor Score heatmap (Provisional). Fields: Date, BlockKey, BlockLabel, Pln Score, Pln Band, Pln Inputs,
              Pln S Rain/Heat/UV/Wind, Pln Feels Max, Pln Rain Chance, Pln UV, Pln Wind 10m, Pln Caution.
              Filter in spec: Pln In Plan = 1 (field added).  In-visual tooltip (input, value, sub-score, weight, points, caution).
pln_spray     Cowpea spray windows. Fields: Date, BlockKey, BlockLabel, Pln Spray, Pln Card Spray. Filter: Pln Spray Cell is 1.
pln_fw        Field-work days. Fields: Date, Pln FW OK, Pln Day Rain mm, Pln Card FW. Filter: Pln Day Cell is 1.
pln_heat      Heat stress. Fields: Date, HeatCategory, Pln Heat Hours, Pln Card Heat. Filter: Pln Heat Cell is 1.
pln_maize     Maize flowering heat. Fields: Date, Pln Maize Flag, Pln Day Tmax, Pln Card Maize. Filter: Pln Day Cell is 1.
Card marks keep the original rows (calculate only) so Deneb can hand them to the report-page tooltip.
"""
import json, os

THEMES = {
    "dark": dict(INK="#FFFFFF", SUB="#C9D3E0", PANEL="rgba(255,255,255,0.04)", PSTROKE="rgba(255,255,255,0)",
                 OFF="rgba(255,255,255,0.10)", BADGE="rgba(255,255,255,0.35)",
                 GOOD="#34C77B", FAIR="#F2C94C", POOR="#FF9F43", UNF="#FF6B4A", YES="#34C77B",
                 HBC="rgba(255,255,255,0.12)", HC="#F2C94C", HEC="#FF9F43", HD="#FF6B4A", HED="#C0392B",
                 CELLTXT="#0B1426"),
    "light": dict(INK="#0B1426", SUB="#5B6B80", PANEL="rgba(255,255,255,0.35)", PSTROKE="rgba(255,255,255,0.6)",
                  OFF="rgba(11,20,38,0.08)", BADGE="rgba(11,20,38,0.30)",
                  GOOD="#1E9E5A", FAIR="#D9A514", POOR="#E07B1F", UNF="#D2372C", YES="#1E9E5A",
                  HBC="rgba(11,20,38,0.08)", HC="#D9A514", HEC="#E07B1F", HD="#D2372C", HED="#8E1F17",
                  CELLTXT="#FFFFFF"),
}
FIRST = {"filter": "datum.__first == 1"}


def base(tf, layers):
    return {"$schema": "https://vega.github.io/schema/vega-lite/v5.json", "data": {"name": "dataset"},
            "width": "container", "height": "container", "padding": 0,
            "config": {"view": {"stroke": None}, "font": "Segoe UI", "background": None},
            "transform": tf, "layer": layers}


def txt(T, x, y, text, size=11, col="SUB", weight=None, align="left", base_="top", field=False, extra=None, ls=None):
    m = {"type": "text", "align": align, "baseline": base_, "fontSize": size, "color": T[col] if col in T else col}
    if weight: m["fontWeight"] = weight
    if ls: m["letterSpacing"] = ls
    if extra: m.update(extra)
    enc = {"x": x if isinstance(x, dict) else {"value": x}, "y": y if isinstance(y, dict) else {"value": y},
           "text": {"field": text} if field else {"value": text}}
    return {"transform": [FIRST], "mark": m, "encoding": enc}


def panel(T, r=12):
    return {"transform": [FIRST], "mark": {"type": "rect", "color": T["PANEL"], "cornerRadius": r,
                                           "stroke": T["PSTROKE"], "strokeWidth": 1},
            "encoding": {"x": {"value": 0}, "x2": {"value": {"expr": "width"}}, "y": {"value": 0},
                         "y2": {"value": {"expr": "height"}}}}


def badge(T, label, bottom=False):
    w = 7 + len(label) * 5.6
    if bottom:
        return [
            {"transform": [FIRST], "mark": {"type": "rect", "cornerRadius": 9, "fill": None, "stroke": T["BADGE"], "strokeWidth": 1},
             "encoding": {"x": {"value": {"expr": f"width - 16 - {w:.0f}"}}, "x2": {"value": {"expr": "width - 16"}},
                          "y": {"value": {"expr": "height - 32"}}, "y2": {"value": {"expr": "height - 14"}}}},
            {"transform": [FIRST], "mark": {"type": "text", "align": "center", "baseline": "middle", "fontSize": 9,
                                            "fontWeight": 600, "letterSpacing": 0.4, "color": T["SUB"]},
             "encoding": {"x": {"value": {"expr": f"width - 16 - {w/2:.0f}"}}, "y": {"value": {"expr": "height - 22.5"}}, "text": {"value": label}}},
        ]
    return [
        {"transform": [FIRST], "mark": {"type": "rect", "cornerRadius": 9, "fill": None, "stroke": T["BADGE"], "strokeWidth": 1},
         "encoding": {"x": {"value": {"expr": f"width - 16 - {w:.0f}"}}, "x2": {"value": {"expr": "width - 16"}},
                      "y": {"value": 12}, "y2": {"value": 30}}},
        {"transform": [FIRST], "mark": {"type": "text", "align": "center", "baseline": "middle", "fontSize": 9,
                                        "fontWeight": 600, "letterSpacing": 0.4, "color": T["SUB"]},
         "encoding": {"x": {"value": {"expr": f"width - 16 - {w/2:.0f}"}}, "y": {"value": 21.5}, "text": {"value": label}}},
    ]


def card_head(T, measure, badge_label, c2size=11):
    tf = [{"calculate": f"isValid(datum['{measure}']) ? split(datum['{measure}'], '|') : ['','','']", "as": "p"},
          {"calculate": "datum.p[0]", "as": "c0"}, {"calculate": "datum.p[1]", "as": "c1"}, {"calculate": "datum.p[2]", "as": "c2"}]
    layers = [panel(T)] + badge(T, badge_label, bottom=True) + [
        txt(T, 16, 16, "c0", 11, "SUB", 600, field=True, ls=0.6, extra={"limit": {"expr": "width - 32"}}),
        txt(T, 16, 36, "c1", 26, "INK", field=True, extra={"font": "Segoe UI Light"}),
        txt(T, 16, 72, "c2", c2size, "SUB", field=True, extra={"limit": {"expr": "width - 32"}}),
    ]
    return tf, layers


def first_flag(sort_fields):
    return [{"window": [{"op": "row_number", "as": "__rn"}], "sort": [{"field": f} for f in sort_fields]},
            {"calculate": "datum.__rn == 1 ? 1 : 0", "as": "__first"}]


DAYS = ("['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][day(toDate(datum['Date']))] + ' ' + "
        "date(toDate(datum['Date']))")


def heatmap(T):
    band = ("datum['Pln Band']=='Good' ? '{GOOD}' : datum['Pln Band']=='Fair' ? '{FAIR}' : "
            "datum['Pln Band']=='Poor' ? '{POOR}' : datum['Pln Band']=='Unfavourable' ? '{UNF}' : '{OFF}'").format(**T)
    w = {"Rain": 0.35, "Heat": 0.30, "UV": 0.20, "Wind": 0.15}
    tf = [
        {"filter": "datum['Pln In Plan'] == 1"},
        {"calculate": "round(time(toDate(datum['Date'])) / 86400000)", "as": "dn"},
        {"joinaggregate": [{"op": "min", "field": "dn", "as": "dn0"}, {"op": "max", "field": "dn", "as": "dn1"}]},
        {"calculate": "datum.dn - datum.dn0", "as": "col"},
        {"calculate": "datum.dn1 - datum.dn0 + 1", "as": "nCol"},
        {"calculate": "datum['BlockKey']", "as": "row"},
        {"calculate": "datum.col == 0 && datum.row == 0 ? 1 : 0", "as": "__first"},
        {"calculate": "72", "as": "gx"}, {"calculate": "70", "as": "gy"},
        {"calculate": "(width - datum.gx - 16) / datum.nCol", "as": "cw"},
        {"calculate": "(height - datum.gy - 34) / 8", "as": "ch"},
        {"calculate": "datum.gx + datum.col * datum.cw + 1.5", "as": "x0"},
        {"calculate": "datum.x0 + datum.cw - 3", "as": "x1"},
        {"calculate": "datum.gy + datum.row * datum.ch + 1.5", "as": "y0"},
        {"calculate": "datum.y0 + datum.ch - 3", "as": "y1"},
        {"calculate": "(datum.x0 + datum.x1) / 2", "as": "xc"},
        {"calculate": "(datum.y0 + datum.y1) / 2", "as": "yc"},
        {"calculate": band, "as": "fill"},
        {"calculate": DAYS + " + ' ' + ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][month(toDate(datum['Date']))]", "as": "dayLab"},
        # weights rescaled over the inputs present (Methods s.1)
        {"calculate": " + ".join(f"(isValid(datum['Pln S {k}']) ? {v} : 0)" for k, v in w.items()), "as": "wSum"},
    ]
    for k, v in w.items():
        tf.append({"calculate": f"isValid(datum['Pln S {k}']) ? {v} / datum.wSum : null", "as": f"w{k}"})
        tf.append({"calculate": f"isValid(datum['Pln S {k}']) ? format(datum['Pln S {k}'], '.0f') + ' × ' + format(datum.w{k}, '.2f') + ' = ' + format(datum['Pln S {k}'] * datum.w{k}, '.1f') + ' pts' : 'missing'", "as": f"t{k}"})
    tf += [
        {"calculate": "isValid(datum['Pln Feels Max']) ? format(datum['Pln Feels Max'], '.1f') + ' °C feels-like max' : 'missing'", "as": "vHeat"},
        {"calculate": "isValid(datum['Pln Rain Chance']) ? datum['Pln Rain Chance'] + '% max rain chance' : 'missing'", "as": "vRain"},
        {"calculate": "isValid(datum['Pln UV']) ? 'UV ' + datum['Pln UV'] : 'missing'", "as": "vUV"},
        {"calculate": "isValid(datum['Pln Wind 10m']) ? format(datum['Pln Wind 10m'], '.0f') + ' km/h max wind' : 'missing'", "as": "vWind"},
        {"calculate": "isValid(datum['Pln Score']) ? datum['Pln Score'] + ' · ' + datum['Pln Band'] : 'Insufficient data'", "as": "vScore"},
        {"calculate": "datum['Pln Inputs'] + ' of 4 inputs'", "as": "vInputs"},
        {"calculate": "isValid(datum['Pln Caution']) && datum['Pln Caution'] != '' ? datum['Pln Caution'] : 'None'", "as": "vCaution"},
        {"calculate": "'Atmos heuristic. Not an official safety rating.'", "as": "vNote"},
    ]
    legend = [("Good 80–100", "GOOD"), ("Fair 60–79", "FAIR"), ("Poor 40–59", "POOR"), ("Unfavourable 0–39", "UNF")]
    layers = [panel(T)] + badge(T, "PROVISIONAL") + [
        txt(T, 16, 14, "OUTDOOR SCORE", 11, "SUB", 600, ls=0.6),
        txt(T, 16, 30, "General outdoor conditions by 3-hour block, next 10 days (0–100, higher is better)", 15, "INK", 600),
        # column headers
        {"transform": [{"filter": "datum.row == 0"}],
         "mark": {"type": "text", "align": "center", "baseline": "bottom", "fontSize": 11, "color": T["SUB"]},
         "encoding": {"x": {"field": "xc", "type": "quantitative", "scale": None},
                      "y": {"value": 66}, "text": {"field": "dayLab"}}},
        # row labels
        {"transform": [{"filter": "datum.col == 0"}],
         "mark": {"type": "text", "align": "left", "baseline": "middle", "fontSize": 11, "color": T["SUB"]},
         "encoding": {"x": {"value": 16}, "y": {"field": "yc", "type": "quantitative", "scale": None},
                      "text": {"field": "BlockLabel"}}},
        # cells
        {"params": [{"name": "hov", "select": {"type": "point", "on": "mouseover", "clear": "mouseout", "fields": ["dn", "row"]}}],
         "mark": {"type": "rect", "cornerRadius": 4},
         "encoding": {"x": {"field": "x0", "type": "quantitative", "scale": None}, "x2": {"field": "x1"},
                      "y": {"field": "y0", "type": "quantitative", "scale": None}, "y2": {"field": "y1"},
                      "color": {"field": "fill", "type": "nominal", "scale": None},
                      "opacity": {"condition": {"param": "hov", "empty": True, "value": 0.92}, "value": 0.45},
                      "tooltip": [{"field": "dayLab", "title": "Day"}, {"field": "BlockLabel", "title": "Block (WAT)"},
                                  {"field": "vScore", "title": "Outdoor Score"}, {"field": "vInputs", "title": "Inputs"},
                                  {"field": "vRain", "title": "Rain"}, {"field": "tRain", "title": "Rain points"},
                                  {"field": "vHeat", "title": "Heat"}, {"field": "tHeat", "title": "Heat points"},
                                  {"field": "vUV", "title": "UV"}, {"field": "tUV", "title": "UV points"},
                                  {"field": "vWind", "title": "Wind"}, {"field": "tWind", "title": "Wind points"},
                                  {"field": "vCaution", "title": "Cap / caution"}, {"field": "vNote", "title": "Note"}]}},
        {"mark": {"type": "text", "align": "center", "baseline": "middle", "fontSize": 11, "fontWeight": 600, "color": T["CELLTXT"]},
         "encoding": {"x": {"field": "xc", "type": "quantitative", "scale": None},
                      "y": {"field": "yc", "type": "quantitative", "scale": None}, "text": {"field": "Pln Score"}}},
        # caution marker (cap or heat caution) in the cell corner
        {"transform": [{"filter": "isValid(datum['Pln Caution']) && datum['Pln Caution'] != ''"}, {"calculate": "datum.x1 - 6", "as": "mx"}, {"calculate": "datum.y0 + 6", "as": "my"}],
         "mark": {"type": "point", "shape": "triangle-up", "filled": True, "size": 26, "color": T["CELLTXT"], "opacity": 0.8},
         "encoding": {"x": {"field": "mx", "type": "quantitative", "scale": None}, "y": {"field": "my", "type": "quantitative", "scale": None}}},
    ]
    # legend bottom-left
    x = 72
    for lab, key in legend:
        layers.append({"transform": [FIRST], "mark": {"type": "rect", "cornerRadius": 2, "color": T[key]},
                       "encoding": {"x": {"value": x}, "x2": {"value": x + 10}, "y": {"value": {"expr": "height - 22"}},
                                    "y2": {"value": {"expr": "height - 12"}}}})
        layers.append(txt(T, x + 15, {"value": {"expr": "height - 17"}}, lab, 11, "SUB", base_="middle"))
        x += 30 + len(lab) * 6
    layers.append({"transform": [FIRST], "mark": {"type": "point", "shape": "triangle-up", "filled": True, "size": 26, "color": T["SUB"]},
                   "encoding": {"x": {"value": x + 4}, "y": {"value": {"expr": "height - 17"}}}})
    layers.append(txt(T, x + 13, {"value": {"expr": "height - 17"}}, "Cap or heat caution in that block", 11, "SUB", base_="middle"))
    layers.append(txt(T, {"value": {"expr": "width - 16"}}, {"value": {"expr": "height - 17"}},
                      "General comfort, not crop advice. Hover a block for how its score was built.", 11, "SUB", align="right", base_="middle"))
    return base(tf, layers)


def spray(T):
    tf_h, head = card_head(T, "Pln Card Spray", "PUBLISHED, ADAPTED")
    tf = [{"filter": "datum['Pln Spray Cell'] == 1"},
          {"calculate": "round(time(toDate(datum['Date'])) / 86400000)", "as": "dn"},
          {"joinaggregate": [{"op": "min", "field": "dn", "as": "dn0"}, {"op": "min", "field": "BlockKey", "as": "k0"}]},
          {"calculate": "datum.dn - datum.dn0", "as": "r"},
          {"calculate": "datum['BlockKey'] == 2 ? 0 : datum['BlockKey'] == 3 ? 1 : 2", "as": "c"},
          {"calculate": "datum.r == 0 && datum.c == 0 ? 1 : 0", "as": "__first"},
          {"calculate": "64", "as": "gx"}, {"calculate": "116", "as": "gy"},
          {"calculate": "(width - datum.gx - 16) / 3", "as": "cw"},
          {"calculate": "min(30, (height - datum.gy - 30) / 3)", "as": "ch"},
          {"calculate": "datum.gx + datum.c * datum.cw + 2", "as": "x0"}, {"calculate": "datum.x0 + datum.cw - 4", "as": "x1"},
          {"calculate": "datum.gy + datum.r * datum.ch + 2", "as": "y0"}, {"calculate": "datum.y0 + datum.ch - 4", "as": "y1"},
          {"calculate": "(datum.x0 + datum.x1) / 2", "as": "xc"}, {"calculate": "(datum.y0 + datum.y1) / 2", "as": "yc"},
          {"calculate": DAYS, "as": "dayLab"},
          {"calculate": f"datum['Pln Spray'] == 1 ? '{T['YES']}' : '{T['OFF']}'", "as": "fill"},
          {"calculate": "datum['Pln Spray'] == 1 ? 'Window' : '–'", "as": "lab"}] + tf_h
    layers = head + [
        {"transform": [{"filter": "datum.r == 0"}], "mark": {"type": "text", "align": "center", "baseline": "bottom", "fontSize": 11, "color": T["SUB"]},
         "encoding": {"x": {"field": "xc", "type": "quantitative", "scale": None}, "y": {"value": 110}, "text": {"field": "BlockLabel"}}},
        {"transform": [{"filter": "datum.c == 0"}], "mark": {"type": "text", "align": "left", "baseline": "middle", "fontSize": 11, "color": T["SUB"]},
         "encoding": {"x": {"value": 16}, "y": {"field": "yc", "type": "quantitative", "scale": None}, "text": {"field": "dayLab"}}},
        {"mark": {"type": "rect", "cornerRadius": 6},
         "encoding": {"x": {"field": "x0", "type": "quantitative", "scale": None}, "x2": {"field": "x1"},
                      "y": {"field": "y0", "type": "quantitative", "scale": None}, "y2": {"field": "y1"},
                      "color": {"field": "fill", "type": "nominal", "scale": None},
                      "tooltip": [{"field": "BlockLabel"}]}},
        {"mark": {"type": "text", "align": "center", "baseline": "middle", "fontSize": 11, "fontWeight": 600},
         "encoding": {"x": {"field": "xc", "type": "quantitative", "scale": None}, "y": {"field": "yc", "type": "quantitative", "scale": None},
                      "text": {"field": "lab"}, "tooltip": [{"field": "BlockLabel"}],
                      "color": {"condition": {"test": "datum['Pln Spray'] == 1", "value": T["CELLTXT"]}, "value": T["SUB"]}}},
        txt(T, 16, {"value": {"expr": "height - 14"}}, "Hover a cell: why?", 10, "SUB", base_="bottom"),
    ]
    return base(tf, layers)


def strip10(T, measure_card, badge_label, ok_field, ok_is_good, cell_text, foot):
    tf_h, head = card_head(T, measure_card, badge_label, 10 if measure_card == "Pln Card FW" else 11)
    good = T["YES"] if ok_is_good else T["UNF"]
    tf = [{"filter": "datum['Pln Day Cell'] == 1"}, {"calculate": "round(time(toDate(datum['Date'])) / 86400000)", "as": "dn"},
          {"joinaggregate": [{"op": "min", "field": "dn", "as": "dn0"}]},
          {"calculate": "datum.dn - datum.dn0", "as": "i"},
          {"calculate": "datum.i == 0 ? 1 : 0", "as": "__first"},
          {"calculate": "floor(datum.i / 5)", "as": "r"}, {"calculate": "datum.i % 5", "as": "c"},
          {"calculate": "16", "as": "gx"}, {"calculate": "104", "as": "gy"},
          {"calculate": "(width - 32) / 5", "as": "cw"}, {"calculate": "min(52, (height - datum.gy - 30) / 2)", "as": "ch"},
          {"calculate": "datum.gx + datum.c * datum.cw + 2", "as": "x0"}, {"calculate": "datum.x0 + datum.cw - 4", "as": "x1"},
          {"calculate": "datum.gy + datum.r * datum.ch + 2", "as": "y0"}, {"calculate": "datum.y0 + datum.ch - 4", "as": "y1"},
          {"calculate": "(datum.x0 + datum.x1) / 2", "as": "xc"},
          {"calculate": DAYS, "as": "dayLab"},
          {"calculate": f"datum['{ok_field}'] == 1 ? '{good}' : '{T['OFF']}'", "as": "fill"},
          {"calculate": cell_text, "as": "val"}] + tf_h
    layers = head + [
        {"mark": {"type": "rect", "cornerRadius": 6},
         "encoding": {"x": {"field": "x0", "type": "quantitative", "scale": None}, "x2": {"field": "x1"},
                      "y": {"field": "y0", "type": "quantitative", "scale": None}, "y2": {"field": "y1"},
                      "color": {"field": "fill", "type": "nominal", "scale": None},
                      "tooltip": [{"field": "dayLab"}]}},
        {"transform": [{"calculate": "datum.y0 + 8", "as": "ty"}],
         "mark": {"type": "text", "align": "center", "baseline": "top", "fontSize": 10},
         "encoding": {"x": {"field": "xc", "type": "quantitative", "scale": None}, "y": {"field": "ty", "type": "quantitative", "scale": None},
                      "text": {"field": "dayLab"}, "tooltip": [{"field": "dayLab"}],
                      "color": {"condition": {"test": f"datum['{ok_field}'] == 1", "value": T["CELLTXT"]}, "value": T["SUB"]}}},
        {"transform": [{"calculate": "datum.y1 - 8", "as": "ty"}],
         "mark": {"type": "text", "align": "center", "baseline": "bottom", "fontSize": 11, "fontWeight": 600},
         "encoding": {"x": {"field": "xc", "type": "quantitative", "scale": None}, "y": {"field": "ty", "type": "quantitative", "scale": None},
                      "text": {"field": "val"}, "tooltip": [{"field": "dayLab"}],
                      "color": {"condition": {"test": f"datum['{ok_field}'] == 1", "value": T["CELLTXT"]}, "value": T["INK"]}}},
        txt(T, 16, {"value": {"expr": "height - 14"}}, foot, 10, "SUB", base_="bottom"),
    ]
    return base(tf, layers)


def heat(T):
    tf_h, head = card_head(T, "Pln Card Heat", "PUBLISHED, ADAPTED")
    cats = [("Below caution", "HBC"), ("Caution", "HC"), ("Extreme caution", "HEC"), ("Danger", "HD"), ("Extreme danger", "HED")]
    order = "datum['HeatCategory']=='Below caution' ? 0 : datum['HeatCategory']=='Caution' ? 1 : datum['HeatCategory']=='Extreme caution' ? 2 : datum['HeatCategory']=='Danger' ? 3 : 4"
    col = " : ".join(f"datum['HeatCategory']=='{n}' ? '{T[k]}'" for n, k in cats) + f" : '{T['OFF']}'"
    tf = [{"filter": "datum['Pln Heat Cell'] == 1"},
          {"calculate": "round(time(toDate(datum['Date'])) / 86400000)", "as": "dn"},
          {"joinaggregate": [{"op": "min", "field": "dn", "as": "dn0"}]},
          {"calculate": "datum.dn - datum.dn0", "as": "r"},
          {"calculate": order, "as": "k"},
          {"window": [{"op": "sum", "field": "Pln Heat Hours", "as": "cum"}], "groupby": ["r"], "sort": [{"field": "k"}],
           "frame": [None, 0]},
          {"calculate": "datum.cum - datum['Pln Heat Hours']", "as": "cum0"},
          {"joinaggregate": [{"op": "min", "field": "k", "as": "kmin"}], "groupby": ["r"]},
          {"calculate": "datum.r == 0 && datum.k == datum.kmin ? 1 : 0", "as": "__first"},
          {"calculate": "64", "as": "gx"}, {"calculate": "96", "as": "gy"},
          {"calculate": "(width - datum.gx - 16) / 24", "as": "hw"},
          {"calculate": "min(22, (height - datum.gy - 74) / 3)", "as": "ch"},
          {"calculate": "datum.gx + datum.cum0 * datum.hw", "as": "x0"}, {"calculate": "datum.gx + datum.cum * datum.hw - 1", "as": "x1"},
          {"calculate": "datum.gy + datum.r * (datum.ch + 6)", "as": "y0"}, {"calculate": "datum.y0 + datum.ch", "as": "y1"},
          {"calculate": "(datum.y0 + datum.y1) / 2", "as": "yc"},
          {"calculate": DAYS, "as": "dayLab"},
          {"calculate": col, "as": "fill"},
          {"calculate": "datum['Pln Heat Hours'] >= 2 ? datum['Pln Heat Hours'] + '' : ''", "as": "hl"},
          {"calculate": "(datum.x0 + datum.x1) / 2", "as": "xc"}] + tf_h
    layers = head + [
        {"transform": [{"filter": "datum.k == datum.kmin"}], "mark": {"type": "text", "align": "left", "baseline": "middle", "fontSize": 11, "color": T["SUB"]},
         "encoding": {"x": {"value": 16}, "y": {"field": "yc", "type": "quantitative", "scale": None}, "text": {"field": "dayLab"}}},
        {"mark": {"type": "rect", "cornerRadius": 3},
         "encoding": {"x": {"field": "x0", "type": "quantitative", "scale": None}, "x2": {"field": "x1"},
                      "y": {"field": "y0", "type": "quantitative", "scale": None}, "y2": {"field": "y1"},
                      "color": {"field": "fill", "type": "nominal", "scale": None},
                      "tooltip": [{"field": "HeatCategory"}]}},
        {"mark": {"type": "text", "align": "center", "baseline": "middle", "fontSize": 10, "fontWeight": 600},
         "encoding": {"x": {"field": "xc", "type": "quantitative", "scale": None}, "y": {"field": "yc", "type": "quantitative", "scale": None},
                      "text": {"field": "hl"}, "tooltip": [{"field": "HeatCategory"}],
                      "color": {"condition": {"test": "datum.k == 0", "value": T["SUB"]}, "value": T["CELLTXT"]}}},
    ]
    # legend (two rows) and footer
    x, y = 16, "height - 44"
    for i, (n, k) in enumerate(cats[:4]):
        lx = 16 + (i % 2) * 130
        ly = f"height - {52 - (i // 2) * 15}"
        layers.append({"transform": [FIRST], "mark": {"type": "rect", "cornerRadius": 2, "color": T[k]},
                       "encoding": {"x": {"value": lx}, "x2": {"value": lx + 9}, "y": {"value": {"expr": f"{ly} - 4.5"}},
                                    "y2": {"value": {"expr": f"{ly} + 4.5"}}}})
        layers.append(txt(T, lx + 14, {"value": {"expr": ly}}, n, 10, "SUB", base_="middle"))
    layers.append(txt(T, 16, {"value": {"expr": "height - 14"}}, "Hours per day. Hover: why?", 10, "SUB", base_="bottom"))
    return base(tf, layers)


def footer(T):
    tf = [{"window": [{"op": "row_number", "as": "__rn"}]}, {"calculate": "datum.__rn == 1 ? 1 : 0", "as": "__first"}]
    layers = [txt(T, 0, {"value": {"expr": "height / 2"}}, "Pln Caption", 11, "SUB", base_="middle", field=True,
                  extra={"limit": {"expr": "width"}})]
    return base(tf, layers)


def maize_off(T):
    tf = [{"window": [{"op": "row_number", "as": "__rn"}]}, {"calculate": "datum.__rn == 1 ? 1 : 0", "as": "__first"}]
    layers = [panel(T)] + badge(T, "PUBLISHED, ADAPTED", bottom=True) + [
        txt(T, 16, 16, "MAIZE FLOWERING HEAT", 11, "SUB", 600, ls=0.6),
        txt(T, 16, 36, "Off", 26, "INK", extra={"font": "Segoe UI Light"}),
        txt(T, 16, 72, "Atmos does not know crop stage.", 11, "SUB"),
        txt(T, 16, 90, "Switch on only if your maize is flowering.", 11, "SUB"),
    ]
    return base(tf, layers)


SPECS = {
    "pln_heatmap": heatmap,
    "pln_spray": spray,
    "pln_fw": lambda T: strip10(T, "Pln Card FW", "PROVISIONAL", "Pln FW OK", True,
                                "isValid(datum['Pln Day Rain mm']) ? format(datum['Pln Day Rain mm'], '.1f') + ' mm' : '–'",
                                "Rain that day. Hover: why?"),
    "pln_heat": heat,
    "pln_maize": lambda T: strip10(T, "Pln Card Maize", "PUBLISHED, ADAPTED", "Pln Maize Flag", False,
                                   "isValid(datum['Pln Day Tmax']) ? format(datum['Pln Day Tmax'], '.1f') + '°' : '–'",
                                   "Daytime high. Hover: why?"),
    "pln_maize_off": maize_off,
    "pln_footer": footer,
}

if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    for theme in THEMES:
        for name, fn in SPECS.items():
            spec = fn(THEMES[theme])
            sfx = "" if theme == "dark" else "_light"
            with open(os.path.join(out, f"{name}{sfx}.json"), "w") as f:
                json.dump(spec, f, indent=1, ensure_ascii=False)
            with open(os.path.join(out, f"{name}{sfx}.min.json"), "w") as f:
                json.dump(spec, f, separators=(",", ":"), ensure_ascii=False)
    print("ok")
