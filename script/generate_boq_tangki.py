import sys
import os
import json
import joblib
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime

if len(sys.argv) < 4:
    print(json.dumps({
        "status": "error",
        "message": "Argumen tidak lengkap",
        "expected": "python generate_boq_tangki.py PROJECT_NAME JUMLAH_TANK KAPASITAS_TANK"
    }))
    sys.exit(1)

PROJECT_NAME = sys.argv[1]
JUMLAH_TANK = int(sys.argv[2])
KAPASITAS_TANK_KL = int(sys.argv[3])
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "model")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

KNOWLEDGE_PATH = os.path.join(MODEL_DIR, "boq_knowledge_base.pkl")

os.makedirs(OUTPUT_DIR, exist_ok=True)

try:
    knowledge = joblib.load(KNOWLEDGE_PATH)
except Exception as e:
    print(json.dumps({
        "status": "error",
        "message": "Gagal load knowledge base",
        "detail": str(e)
    }))
    sys.exit(1)

def estimate_volume(base_volume, mode):
    if mode == "GLOBAL":
        return base_volume
    elif mode == "GROUPED":
        return base_volume * JUMLAH_TANK
    else:
        return base_volume

rows = []

for uraian, k in knowledge.items():

    base_volume = k.get("volume_estimate", 0)
    harga_satuan = k.get("harga_satuan_estimate", 0)

    if base_volume <= 0 or harga_satuan <= 0:
        continue

    mode = k.get("application_mode", "PER_TANK")
    satuan = k.get("satuan_dominan", "-")

    if mode == "GLOBAL":
        volume = estimate_volume(base_volume, mode)
        rows.append({
            "Kategori Pekerjaan": k["kategori"],
            "Sub Kategori": k["sub_kategori"],
            "Uraian Pekerjaan": uraian.upper(),
            "Tank ID": "-",
            "Satuan": satuan,
            "Volume": round(volume, 2),
            "Harga Satuan (Rp)": round(harga_satuan, 0),
            "Jumlah Harga (Rp)": round(volume * harga_satuan, 0),
            "Sequence": k["sequence_order"]
        })

    elif mode == "GROUPED":
        volume = estimate_volume(base_volume, mode)
        rows.append({
            "Kategori Pekerjaan": k["kategori"],
            "Sub Kategori": k["sub_kategori"],
            "Uraian Pekerjaan": f"{uraian.upper()} (GROUP {JUMLAH_TANK} TANK)",
            "Tank ID": "ALL",
            "Satuan": satuan,
            "Volume": round(volume, 2),
            "Harga Satuan (Rp)": round(harga_satuan, 0),
            "Jumlah Harga (Rp)": round(volume * harga_satuan, 0),
            "Sequence": k["sequence_order"]
        })

    else:
        for i in range(1, JUMLAH_TANK + 1):
            volume = estimate_volume(base_volume, mode)
            rows.append({
                "Kategori Pekerjaan": k["kategori"],
                "Sub Kategori": k["sub_kategori"],
                "Uraian Pekerjaan": f"{uraian.upper()} T-{i}",
                "Tank ID": f"T-{i}",
                "Satuan": satuan,
                "Volume": round(volume, 2),
                "Harga Satuan (Rp)": round(harga_satuan, 0),
                "Jumlah Harga (Rp)": round(volume * harga_satuan, 0),
                "Sequence": k["sequence_order"]
            })


if not rows:
    print(json.dumps({
        "status": "error",
        "message": "BOQ kosong, tidak ada data yang bisa digenerate"
    }))
    sys.exit(1)


df = pd.DataFrame(rows).sort_values("Sequence")
df.drop(columns=["Sequence"], inplace=True)

total_biaya = df["Jumlah Harga (Rp)"].sum()

summary = pd.DataFrame([{
    "Kategori Pekerjaan": "TOTAL",
    "Sub Kategori": "",
    "Uraian Pekerjaan": "TOTAL BIAYA PROYEK",
    "Tank ID": "",
    "Satuan": "",
    "Volume": "",
    "Harga Satuan (Rp)": "",
    "Jumlah Harga (Rp)": round(total_biaya, 0)
}])

df_final = pd.concat([df, summary], ignore_index=True)

output_file = os.path.join(
    OUTPUT_DIR,
    f"BOQ_FINAL_{PROJECT_NAME}.xlsx"
)

df_final.to_excel(output_file, index=False, startrow=7)

wb = load_workbook(output_file)
ws = wb.active

color_primary = "4472C4"
color_header = "5B9BD5"
color_category = "D9E1F2"
color_total = "FFC000"
color_light_gray = "F2F2F2"

thin_border = Border(
    left=Side(style='thin', color='000000'),
    right=Side(style='thin', color='000000'),
    top=Side(style='thin', color='000000'),
    bottom=Side(style='thin', color='000000')
)

thick_border = Border(
    left=Side(style='medium', color='000000'),
    right=Side(style='medium', color='000000'),
    top=Side(style='medium', color='000000'),
    bottom=Side(style='medium', color='000000')
)

ws.merge_cells('A1:H1')
cell_title = ws['A1']
cell_title.value = "BILL OF QUANTITY (BOQ)"
cell_title.font = Font(name='Arial', size=18, bold=True, color="FFFFFF")
cell_title.fill = PatternFill(start_color=color_primary, end_color=color_primary, fill_type="solid")
cell_title.alignment = Alignment(horizontal='center', vertical='center')
ws.row_dimensions[1].height = 30

ws.merge_cells('A2:B2')
ws['A2'] = "Nama Proyek:"
ws['A2'].font = Font(name='Arial', size=10, bold=True)
ws['A2'].alignment = Alignment(horizontal='left', vertical='center')

ws.merge_cells('C2:H2')
ws['C2'] = PROJECT_NAME
ws['C2'].font = Font(name='Arial', size=10)
ws['C2'].alignment = Alignment(horizontal='left', vertical='center')

ws.merge_cells('A3:B3')
ws['A3'] = "Jumlah Tangki:"
ws['A3'].font = Font(name='Arial', size=10, bold=True)
ws['A3'].alignment = Alignment(horizontal='left', vertical='center')

ws.merge_cells('C3:H3')
ws['C3'] = f"{JUMLAH_TANK} Unit"
ws['C3'].font = Font(name='Arial', size=10)
ws['C3'].alignment = Alignment(horizontal='left', vertical='center')

ws.merge_cells('A4:B4')
ws['A4'] = "Kapasitas per Tangki:"
ws['A4'].font = Font(name='Arial', size=10, bold=True)
ws['A4'].alignment = Alignment(horizontal='left', vertical='center')

ws.merge_cells('C4:H4')
ws['C4'] = f"{KAPASITAS_TANK_KL} KL"
ws['C4'].font = Font(name='Arial', size=10)
ws['C4'].alignment = Alignment(horizontal='left', vertical='center')

ws.merge_cells('A5:B5')
ws['A5'] = "Tanggal Generate:"
ws['A5'].font = Font(name='Arial', size=10, bold=True)
ws['A5'].alignment = Alignment(horizontal='left', vertical='center')

ws.merge_cells('C5:H5')
ws['C5'] = datetime.now().strftime("%d %B %Y, %H:%M")
ws['C5'].font = Font(name='Arial', size=10)
ws['C5'].alignment = Alignment(horizontal='left', vertical='center')

ws.row_dimensions[6].height = 5

header_row = 8
for col_num in range(1, 9):
    cell = ws.cell(row=header_row, column=col_num)
    cell.font = Font(name='Arial', size=11, bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color=color_header, end_color=color_header, fill_type="solid")
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = thin_border

ws.row_dimensions[header_row].height = 35

data_start_row = 9
data_end_row = data_start_row + len(df_final) - 1

current_category = None
category_start_row = None
category_rows = []
category_totals = {}

for row_num in range(data_start_row, data_end_row + 1):
    kategori = ws.cell(row=row_num, column=1).value
    jumlah_harga = ws.cell(row=row_num, column=8).value

    is_total_row = (kategori == "TOTAL")

    if not is_total_row:
        if kategori != current_category:
            if current_category is not None and category_start_row is not None:
                if len(category_rows) > 1:
                    ws.merge_cells(f'A{category_start_row}:A{category_rows[-1]}')
                    ws.cell(row=category_start_row, column=1).alignment = Alignment(
                        horizontal='center',
                        vertical='center',
                        wrap_text=True
                    )

            current_category = kategori
            category_start_row = row_num
            category_rows = [row_num]

            if kategori not in category_totals:
                category_totals[kategori] = 0
        else:
            category_rows.append(row_num)

        if isinstance(jumlah_harga, (int, float)):
            category_totals[kategori] += jumlah_harga

    for col_num in range(1, 9):
        cell = ws.cell(row=row_num, column=col_num)

        if is_total_row:
            cell.font = Font(name='Arial', size=12, bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color=color_primary, end_color=color_primary, fill_type="solid")
            cell.alignment = Alignment(horizontal='center' if col_num <= 5 else 'right', vertical='center')
            cell.border = thick_border
        else:
            cell.font = Font(name='Arial', size=10)

            if col_num == 1:
                cell.font = Font(name='Arial', size=10, bold=True)
                cell.fill = PatternFill(start_color=color_category, end_color=color_category, fill_type="solid")
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            else:
                if row_num % 2 == 0:
                    cell.fill = PatternFill(start_color=color_light_gray, end_color=color_light_gray, fill_type="solid")

                if col_num in [2, 3, 4, 5]:
                    cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                else:
                    cell.alignment = Alignment(horizontal='right', vertical='center')

            cell.border = thin_border

        if col_num in [7, 8]:
            if cell.value and isinstance(cell.value, (int, float)):
                cell.number_format = '_("Rp"* #,##0_);_("Rp"* (#,##0);_("Rp"* "-"_);_(@_)'

if current_category is not None and category_start_row is not None:
    if len(category_rows) > 1:
        ws.merge_cells(f'A{category_start_row}:A{category_rows[-1]}')
        ws.cell(row=category_start_row, column=1).alignment = Alignment(
            horizontal='center',
            vertical='center',
            wrap_text=True
        )
rows_with_subtotals = []
current_cat = None
cat_items = []

for idx, row in df_final.iterrows():
    if row['Kategori Pekerjaan'] == 'TOTAL':
        if cat_items:
            rows_with_subtotals.extend(cat_items)
            subtotal = sum(item['Jumlah Harga (Rp)'] for item in cat_items if isinstance(item['Jumlah Harga (Rp)'], (int, float)))
            rows_with_subtotals.append({
                'Kategori Pekerjaan': '',
                'Sub Kategori': '',
                'Uraian Pekerjaan': f'SUBTOTAL {current_cat}',
                'Tank ID': '',
                'Satuan': '',
                'Volume': '',
                'Harga Satuan (Rp)': '',
                'Jumlah Harga (Rp)': subtotal,
                '_is_subtotal': True
            })
        rows_with_subtotals.append(row.to_dict())
        rows_with_subtotals[-1]['_is_subtotal'] = False
        rows_with_subtotals[-1]['_is_total'] = True
    else:
        if row['Kategori Pekerjaan'] != current_cat:
            if cat_items:
                rows_with_subtotals.extend(cat_items)
                subtotal = sum(item['Jumlah Harga (Rp)'] for item in cat_items if isinstance(item['Jumlah Harga (Rp)'], (int, float)))
                rows_with_subtotals.append({
                    'Kategori Pekerjaan': '',
                    'Sub Kategori': '',
                    'Uraian Pekerjaan': f'SUBTOTAL {current_cat}',
                    'Tank ID': '',
                    'Satuan': '',
                    'Volume': '',
                    'Harga Satuan (Rp)': '',
                    'Jumlah Harga (Rp)': subtotal,
                    '_is_subtotal': True
                })
            current_cat = row['Kategori Pekerjaan']
            cat_items = [row.to_dict()]
            cat_items[-1]['_is_subtotal'] = False
        else:
            cat_items.append(row.to_dict())
            cat_items[-1]['_is_subtotal'] = False

df_with_subtotals = pd.DataFrame(rows_with_subtotals)

temp_cols = [col for col in df_with_subtotals.columns if col.startswith('_')]
df_display = df_with_subtotals.drop(columns=temp_cols, errors='ignore')

output_file_temp = output_file.replace('.xlsx', '_temp.xlsx')
df_display.to_excel(output_file_temp, index=False, startrow=7)

wb = load_workbook(output_file_temp)
ws = wb.active

ws.merge_cells('A1:H1')
cell_title = ws['A1']
cell_title.value = "BILL OF QUANTITY (BOQ)"
cell_title.font = Font(name='Arial', size=18, bold=True, color="FFFFFF")
cell_title.fill = PatternFill(start_color=color_primary, end_color=color_primary, fill_type="solid")
cell_title.alignment = Alignment(horizontal='center', vertical='center')
ws.row_dimensions[1].height = 30

ws.merge_cells('A2:B2')
ws['A2'] = "Nama Proyek:"
ws['A2'].font = Font(name='Arial', size=10, bold=True)
ws['A2'].alignment = Alignment(horizontal='left', vertical='center')
ws.merge_cells('C2:H2')
ws['C2'] = PROJECT_NAME
ws['C2'].font = Font(name='Arial', size=10)
ws['C2'].alignment = Alignment(horizontal='left', vertical='center')

ws.merge_cells('A3:B3')
ws['A3'] = "Jumlah Tangki:"
ws['A3'].font = Font(name='Arial', size=10, bold=True)
ws['A3'].alignment = Alignment(horizontal='left', vertical='center')
ws.merge_cells('C3:H3')
ws['C3'] = f"{JUMLAH_TANK} Unit"
ws['C3'].font = Font(name='Arial', size=10)
ws['C3'].alignment = Alignment(horizontal='left', vertical='center')

ws.merge_cells('A4:B4')
ws['A4'] = "Kapasitas per Tangki:"
ws['A4'].font = Font(name='Arial', size=10, bold=True)
ws['A4'].alignment = Alignment(horizontal='left', vertical='center')
ws.merge_cells('C4:H4')
ws['C4'] = f"{KAPASITAS_TANK_KL} KL"
ws['C4'].font = Font(name='Arial', size=10)
ws['C4'].alignment = Alignment(horizontal='left', vertical='center')

ws.merge_cells('A5:B5')
ws['A5'] = "Tanggal Generate:"
ws['A5'].font = Font(name='Arial', size=10, bold=True)
ws['A5'].alignment = Alignment(horizontal='left', vertical='center')
ws.merge_cells('C5:H5')
ws['C5'] = datetime.now().strftime("%d %B %Y, %H:%M")
ws['C5'].font = Font(name='Arial', size=10)
ws['C5'].alignment = Alignment(horizontal='left', vertical='center')

ws.row_dimensions[6].height = 5

header_row = 8
for col_num in range(1, 9):
    cell = ws.cell(row=header_row, column=col_num)
    cell.font = Font(name='Arial', size=11, bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color=color_header, end_color=color_header, fill_type="solid")
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = thin_border
ws.row_dimensions[header_row].height = 35

data_start_row = 9
current_category = None
category_start_row = None
category_rows = []

for idx, row_data in enumerate(rows_with_subtotals):
    row_num = data_start_row + idx
    kategori = row_data.get('Kategori Pekerjaan', '')
    is_subtotal = row_data.get('_is_subtotal', False)
    is_total = row_data.get('_is_total', False)

    if kategori and kategori != 'TOTAL' and not is_subtotal:
        if kategori != current_category:
            if current_category is not None and category_start_row is not None and len(category_rows) > 1:
                ws.merge_cells(f'A{category_start_row}:A{category_rows[-1]}')
                ws.cell(row=category_start_row, column=1).alignment = Alignment(
                    horizontal='center', vertical='center', wrap_text=True
                )
            current_category = kategori
            category_start_row = row_num
            category_rows = [row_num]
        else:
            category_rows.append(row_num)

    for col_num in range(1, 9):
        cell = ws.cell(row=row_num, column=col_num)

        if is_total:
            cell.font = Font(name='Arial', size=12, bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color=color_primary, end_color=color_primary, fill_type="solid")
            cell.alignment = Alignment(horizontal='center' if col_num <= 5 else 'right', vertical='center')
            cell.border = thick_border
        elif is_subtotal:
            cell.font = Font(name='Arial', size=10, bold=True)
            cell.fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
            cell.alignment = Alignment(horizontal='center' if col_num <= 5 else 'right', vertical='center')
            cell.border = thin_border
        else:
            cell.font = Font(name='Arial', size=10)

            if col_num == 1:
                cell.font = Font(name='Arial', size=10, bold=True)
                cell.fill = PatternFill(start_color=color_category, end_color=color_category, fill_type="solid")
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            else:
                if row_num % 2 == 0:
                    cell.fill = PatternFill(start_color=color_light_gray, end_color=color_light_gray, fill_type="solid")

                if col_num in [2, 3, 4, 5]:
                    cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                else:
                    cell.alignment = Alignment(horizontal='right', vertical='center')

            cell.border = thin_border

        if col_num in [7, 8]:
            if cell.value and isinstance(cell.value, (int, float)):
                cell.number_format = '_("Rp"* #,##0_);_("Rp"* (#,##0);_("Rp"* "-"_);_(@_)'

if current_category is not None and category_start_row is not None and len(category_rows) > 1:
    ws.merge_cells(f'A{category_start_row}:A{category_rows[-1]}')
    ws.cell(row=category_start_row, column=1).alignment = Alignment(
        horizontal='center', vertical='center', wrap_text=True
    )

column_widths = {
    'A': 20,
    'B': 18,
    'C': 45,
    'D': 10,
    'E': 12,
    'F': 12,
    'G': 18,
    'H': 20
}

for col_letter, width in column_widths.items():
    ws.column_dimensions[col_letter].width = width

ws.freeze_panes = 'A9'

wb.save(output_file)

if os.path.exists(output_file_temp):
    os.remove(output_file_temp)

print(json.dumps({
    "status": "success",
    "project": PROJECT_NAME,
    "jumlah_tank": JUMLAH_TANK,
    "kapasitas_tank": KAPASITAS_TANK_KL,
    "total_biaya": round(total_biaya, 0),
    "file": output_file
}))
