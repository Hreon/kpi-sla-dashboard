"""Construye el workbook Excel del dashboard de KPIs/SLA a partir de
data/tickets.csv. Usa formulas de Excel (SUMIFS/COUNTIFS/AVERAGEIFS),
no valores precalculados en Python, para que el libro se recalcule si
cambian los datos crudos.
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.utils import get_column_letter

FONT_NAME = "Arial"
HEADER_FILL = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
HEADER_FONT = Font(name=FONT_NAME, bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(name=FONT_NAME, bold=True, size=16, color="1F4E78")
SUBTITLE_FONT = Font(name=FONT_NAME, italic=True, size=10, color="595959")
LABEL_FONT = Font(name=FONT_NAME, bold=True, size=11)
NORMAL_FONT = Font(name=FONT_NAME, size=10)
KPI_VALUE_FONT = Font(name=FONT_NAME, bold=True, size=20, color="1F4E78")
KPI_LABEL_FONT = Font(name=FONT_NAME, size=10, color="595959")
THIN_BORDER = Border(*(Side(style="thin", color="D9D9D9"),) * 4)

df = pd.read_csv("data/tickets.csv", parse_dates=["opened_at", "first_response_at", "resolved_at"])
N = len(df)
LAST_ROW = N + 1  # fila 1 = encabezado

wb = Workbook()

# ------------------------------------------------------------------
# Hoja "Datos"
# ------------------------------------------------------------------
ws_data = wb.active
ws_data.title = "Datos"

columns = [
    "ticket_id", "opened_at", "priority", "channel", "category", "agent",
    "sla_target_hours", "first_response_at", "resolved_at",
    "response_hours", "resolution_hours", "satisfaction_score", "sla_met",
]
for col_idx, col_name in enumerate(columns, start=1):
    cell = ws_data.cell(row=1, column=col_idx, value=col_name)
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL

for row_idx, row in enumerate(df.itertuples(index=False), start=2):
    ws_data.cell(row=row_idx, column=1, value=row.ticket_id)
    ws_data.cell(row=row_idx, column=2, value=row.opened_at.to_pydatetime()).number_format = "yyyy-mm-dd hh:mm"
    ws_data.cell(row=row_idx, column=3, value=row.priority)
    ws_data.cell(row=row_idx, column=4, value=row.channel)
    ws_data.cell(row=row_idx, column=5, value=row.category)
    ws_data.cell(row=row_idx, column=6, value=row.agent)
    ws_data.cell(row=row_idx, column=7, value=row.sla_target_hours)
    ws_data.cell(row=row_idx, column=8, value=row.first_response_at.to_pydatetime()).number_format = "yyyy-mm-dd hh:mm"
    ws_data.cell(row=row_idx, column=9, value=row.resolved_at.to_pydatetime()).number_format = "yyyy-mm-dd hh:mm"
    ws_data.cell(row=row_idx, column=10, value=row.response_hours)
    ws_data.cell(row=row_idx, column=11, value=row.resolution_hours)
    sat_val = None if pd.isna(row.satisfaction_score) else int(row.satisfaction_score)
    ws_data.cell(row=row_idx, column=12, value=sat_val)
    ws_data.cell(row=row_idx, column=13, value=1 if row.sla_met else 0)

for col_idx in range(1, len(columns) + 1):
    ws_data.column_dimensions[get_column_letter(col_idx)].width = 16
ws_data.freeze_panes = "A2"

print(f"Hoja Datos: {N} filas escritas (filas 2 a {LAST_ROW})")

# ------------------------------------------------------------------
# Hoja "Dashboard"
# ------------------------------------------------------------------
ws = wb.create_sheet("Dashboard")
ws.sheet_view.showGridLines = False

ws.merge_cells("A1:H1")
ws["A1"] = "Dashboard de KPIs y SLA — Atención al Cliente"
ws["A1"].font = TITLE_FONT

ws.merge_cells("A2:H2")
ws["A2"] = "Todas las celdas de esta hoja son fórmulas que leen directamente de la hoja 'Datos'. Actualiza los datos crudos y el dashboard se recalcula solo."
ws["A2"].font = SUBTITLE_FONT

# --- Tarjetas KPI (fila 4-6) ---
kpi_cards = [
    ("Total de tickets", f"=COUNTA(Datos!A2:A{LAST_ROW})", "#,##0"),
    ("% Cumplimiento SLA global", f"=AVERAGE(Datos!M2:M{LAST_ROW})", "0.0%"),
    ("Horas resp. promedio", f"=AVERAGE(Datos!J2:J{LAST_ROW})", "0.0"),
    ("Horas resolución promedio", f"=AVERAGE(Datos!K2:K{LAST_ROW})", "0.0"),
    ("Satisfacción promedio (1-5)", f"=AVERAGE(Datos!L2:L{LAST_ROW})", "0.00"),
]
start_col = 1
for i, (label, formula, numfmt) in enumerate(kpi_cards):
    col = start_col + i * 2
    letter = get_column_letter(col)
    ws.merge_cells(f"{letter}4:{get_column_letter(col+1)}4")
    ws.merge_cells(f"{letter}5:{get_column_letter(col+1)}6")
    ws[f"{letter}4"] = label
    ws[f"{letter}4"].font = KPI_LABEL_FONT
    ws[f"{letter}5"] = formula
    ws[f"{letter}5"].font = KPI_VALUE_FONT
    ws[f"{letter}5"].number_format = numfmt
    ws[f"{letter}5"].alignment = Alignment(horizontal="center", vertical="center")

row_cursor = 8

# --- Tabla: Cumplimiento SLA por prioridad ---
ws.cell(row=row_cursor, column=1, value="Cumplimiento de SLA por prioridad").font = LABEL_FONT
row_cursor += 1
headers = ["Prioridad", "Total tickets", "Dentro de SLA", "% Cumplimiento"]
for j, h in enumerate(headers):
    c = ws.cell(row=row_cursor, column=1 + j, value=h)
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
priority_table_header_row = row_cursor
row_cursor += 1
priorities = ["Alta", "Media", "Baja"]
priority_first_data_row = row_cursor
for p in priorities:
    ws.cell(row=row_cursor, column=1, value=p).font = NORMAL_FONT
    ws.cell(row=row_cursor, column=2, value=f'=COUNTIF(Datos!$C$2:$C${LAST_ROW},$A{row_cursor})')
    ws.cell(row=row_cursor, column=3, value=f'=COUNTIFS(Datos!$C$2:$C${LAST_ROW},$A{row_cursor},Datos!$M$2:$M${LAST_ROW},1)')
    pct_cell = ws.cell(row=row_cursor, column=4, value=f'=C{row_cursor}/B{row_cursor}')
    pct_cell.number_format = "0.0%"
    row_cursor += 1
priority_last_data_row = row_cursor - 1

# Formato condicional semaforo en la columna de % cumplimiento
sla_range = f"D{priority_first_data_row}:D{priority_last_data_row}"
ws.conditional_formatting.add(
    sla_range,
    CellIsRule(operator="lessThan", formula=["0.7"], fill=PatternFill(start_color="F8696B", end_color="F8696B", fill_type="solid")),
)
ws.conditional_formatting.add(
    sla_range,
    CellIsRule(operator="greaterThanOrEqual", formula=["0.85"], fill=PatternFill(start_color="63BE7B", end_color="63BE7B", fill_type="solid")),
)
ws.conditional_formatting.add(
    sla_range,
    CellIsRule(operator="between", formula=["0.7", "0.85"], fill=PatternFill(start_color="FFEB84", end_color="FFEB84", fill_type="solid")),
)

row_cursor += 2

# --- Tabla: tiempos promedio por canal ---
channels = sorted(df["channel"].unique().tolist())
ws.cell(row=row_cursor, column=1, value="Tiempos promedio por canal (horas)").font = LABEL_FONT
row_cursor += 1
headers = ["Canal", "Total tickets", "Hrs. respuesta prom.", "Hrs. resolución prom."]
for j, h in enumerate(headers):
    c = ws.cell(row=row_cursor, column=1 + j, value=h)
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
row_cursor += 1
for ch in channels:
    ws.cell(row=row_cursor, column=1, value=ch).font = NORMAL_FONT
    ws.cell(row=row_cursor, column=2, value=f'=COUNTIF(Datos!$D$2:$D${LAST_ROW},$A{row_cursor})')
    ws.cell(row=row_cursor, column=3, value=f'=AVERAGEIFS(Datos!$J$2:$J${LAST_ROW},Datos!$D$2:$D${LAST_ROW},$A{row_cursor})').number_format = "0.00"
    ws.cell(row=row_cursor, column=4, value=f'=AVERAGEIFS(Datos!$K$2:$K${LAST_ROW},Datos!$D$2:$D${LAST_ROW},$A{row_cursor})').number_format = "0.00"
    row_cursor += 1

row_cursor += 2

# --- Tabla: leaderboard de agentes (ordenado en Python por %SLA desc) ---
agent_order = (
    df[df["satisfaction_score"].notna()]
    .groupby("agent")["sla_met"].mean()
    .sort_values(ascending=False)
    .index.tolist()
)
ws.cell(row=row_cursor, column=1, value="Desempeño por agente (ordenado por % cumplimiento SLA)").font = LABEL_FONT
row_cursor += 1
headers = ["Agente", "Tickets atendidos", "% Cumplimiento SLA", "Satisfacción prom."]
for j, h in enumerate(headers):
    c = ws.cell(row=row_cursor, column=1 + j, value=h)
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
row_cursor += 1
agent_first_row = row_cursor
for ag in agent_order:
    ws.cell(row=row_cursor, column=1, value=ag).font = NORMAL_FONT
    ws.cell(row=row_cursor, column=2, value=f'=COUNTIF(Datos!$F$2:$F${LAST_ROW},$A{row_cursor})')
    ws.cell(row=row_cursor, column=3, value=f'=AVERAGEIFS(Datos!$M$2:$M${LAST_ROW},Datos!$F$2:$F${LAST_ROW},$A{row_cursor})').number_format = "0.0%"
    ws.cell(row=row_cursor, column=4, value=f'=AVERAGEIFS(Datos!$L$2:$L${LAST_ROW},Datos!$F$2:$F${LAST_ROW},$A{row_cursor})').number_format = "0.00"
    row_cursor += 1
agent_last_row = row_cursor - 1

row_cursor += 2

# --- Tabla: peor combinacion categoria x prioridad ---
worst_combo = (
    df.groupby(["category", "priority"]).agg(total=("ticket_id", "count"), pct=("sla_met", "mean"))
)
worst_combo = worst_combo[worst_combo["total"] >= 10].sort_values("pct").head(8).reset_index()
ws.cell(row=row_cursor, column=1,
        value="Combinaciones categoría × prioridad con peor cumplimiento (top 8, min. 10 tickets)").font = LABEL_FONT
row_cursor += 1
headers = ["Categoría", "Prioridad", "Total tickets", "% Cumplimiento SLA"]
for j, h in enumerate(headers):
    c = ws.cell(row=row_cursor, column=1 + j, value=h)
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
row_cursor += 1
combo_first_row = row_cursor
for _, r in worst_combo.iterrows():
    ws.cell(row=row_cursor, column=1, value=r["category"]).font = NORMAL_FONT
    ws.cell(row=row_cursor, column=2, value=r["priority"]).font = NORMAL_FONT
    ws.cell(row=row_cursor, column=3,
            value=f'=COUNTIFS(Datos!$E$2:$E${LAST_ROW},$A{row_cursor},Datos!$C$2:$C${LAST_ROW},$B{row_cursor})')
    ws.cell(row=row_cursor, column=4,
            value=f'=AVERAGEIFS(Datos!$M$2:$M${LAST_ROW},Datos!$E$2:$E${LAST_ROW},$A{row_cursor},Datos!$C$2:$C${LAST_ROW},$B{row_cursor})').number_format = "0.0%"
    row_cursor += 1
combo_last_row = row_cursor - 1

row_cursor += 2

# --- Tabla: tendencia semanal (prioridad Alta) ---
week_starts = pd.date_range(df["opened_at"].min().normalize(), df["opened_at"].max().normalize(), freq="7D")
ws.cell(row=row_cursor, column=1, value="Tendencia semanal — % cumplimiento SLA en tickets de prioridad Alta").font = LABEL_FONT
row_cursor += 1
headers = ["Semana (inicio)", "Tickets Alta", "% Cumplimiento SLA"]
for j, h in enumerate(headers):
    c = ws.cell(row=row_cursor, column=1 + j, value=h)
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
row_cursor += 1
week_first_row = row_cursor
for wk_start in week_starts:
    wk_end = wk_start + pd.Timedelta(days=7)
    ws.cell(row=row_cursor, column=1, value=wk_start.to_pydatetime()).number_format = "yyyy-mm-dd"
    ws.cell(row=row_cursor, column=2,
            value=(f'=COUNTIFS(Datos!$B$2:$B${LAST_ROW},">="&$A{row_cursor},'
                   f'Datos!$B$2:$B${LAST_ROW},"<"&($A{row_cursor}+7),Datos!$C$2:$C${LAST_ROW},"Alta")'))
    ws.cell(row=row_cursor, column=3,
            value=(f'=IFERROR(AVERAGEIFS(Datos!$M$2:$M${LAST_ROW},Datos!$B$2:$B${LAST_ROW},">="&$A{row_cursor},'
                   f'Datos!$B$2:$B${LAST_ROW},"<"&($A{row_cursor}+7),Datos!$C$2:$C${LAST_ROW},"Alta"),"")')).number_format = "0.0%"
    row_cursor += 1
week_last_row = row_cursor - 1

for col_idx in range(1, 9):
    ws.column_dimensions[get_column_letter(col_idx)].width = 20

# ------------------------------------------------------------------
# Graficos
# ------------------------------------------------------------------
chart1 = BarChart()
chart1.title = "% Cumplimiento SLA por prioridad"
chart1.y_axis.title = "% Cumplimiento"
data = Reference(ws, min_col=4, min_row=priority_table_header_row, max_row=priority_last_data_row)
cats = Reference(ws, min_col=1, min_row=priority_first_data_row, max_row=priority_last_data_row)
chart1.add_data(data, titles_from_data=True)
chart1.set_categories(cats)
chart1.y_axis.numFmt = "0%"
ws.add_chart(chart1, f"F{priority_table_header_row}")

chart2 = BarChart()
chart2.title = "% Cumplimiento SLA por agente"
data2 = Reference(ws, min_col=3, min_row=agent_first_row - 1, max_row=agent_last_row)
cats2 = Reference(ws, min_col=1, min_row=agent_first_row, max_row=agent_last_row)
chart2.add_data(data2, titles_from_data=True)
chart2.set_categories(cats2)
chart2.y_axis.numFmt = "0%"
ws.add_chart(chart2, f"F{agent_first_row}")

chart3 = LineChart()
chart3.title = "Tendencia semanal SLA — prioridad Alta"
data3 = Reference(ws, min_col=3, min_row=week_first_row - 1, max_row=week_last_row)
cats3 = Reference(ws, min_col=1, min_row=week_first_row, max_row=week_last_row)
chart3.add_data(data3, titles_from_data=True)
chart3.set_categories(cats3)
chart3.y_axis.numFmt = "0%"
ws.add_chart(chart3, f"F{week_first_row}")

wb.save("kpi_sla_dashboard.xlsx")
print("Workbook guardado: kpi_sla_dashboard.xlsx")
