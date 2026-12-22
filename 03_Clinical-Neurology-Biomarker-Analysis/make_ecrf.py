from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
import datetime

F = "Arial"
bold = Font(name=F, bold=True, size=10); norm = Font(name=F, size=10); blue = Font(name=F, size=10, color="0000FF")
head_fill = PatternFill("solid", fgColor="D9E1F2"); yellow = PatternFill("solid", fgColor="FFFF00")
grey = PatternFill("solid", fgColor="EDEDED"); thin = Side(style="thin", color="999999")
box = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical="top")

wb = Workbook()

# ---------------------------------------------------------------- Legend
ws = wb.active; ws.title = "Legend"
lines = [
 ("Stroke follow-up registry: eCRF template (teaching/portfolio example)", bold),
 ("", norm),
 ("What this is: a blank template for recording stroke patients' baseline and 90-day follow-up data, with a data dictionary and visit schedule.", norm),
 ("It contains NO patient data. Row 3 of 'eCRF_Entry' is an invented EXAMPLE row; delete it before real use.", norm),
 ("", norm),
 ("Which cells to edit: the YELLOW cells in 'eCRF_Entry' (rows 3-102). Grey cells are formulas; do not type in them.", norm),
 ("Drop-down lists and range checks are built into the yellow cells. Dates must be entered as real dates (dd/mm/yyyy).", norm),
 ("Use a coded Subject_ID only. Never enter names, phone numbers or addresses in this file.", norm),
 ("", norm),
 ("Scales used: NIHSS (0-42, higher = more severe), modified Rankin Scale mRS (0-6; 0-2 is commonly called a favourable outcome), Barthel Index (0-100).", norm),
 ("Variable choices follow common stroke-registry practice and are a student's draft; a real study needs ethics approval, a protocol and clinician review.", norm),
 ("Checks in formula columns: Days_Onset_to_Admission = admission date minus onset date; Age_Flag marks ages outside 18-110; mRS_Favourable_90d = Yes if mRS at 90 days <= 2.", norm),
]
for i, (t, f) in enumerate(lines, 1):
    c = ws.cell(row=i, column=1, value=t); c.font = f; c.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 120

# ---------------------------------------------------------------- Data dictionary
dd = wb.create_sheet("Data_Dictionary")
cols = ["Variable", "Label", "Type", "Allowed values / range", "Required", "Notes"]
dict_rows = [
 ("Subject_ID", "Coded subject identifier", "Text", "e.g. STK-001", "Yes", "Unique; no names"),
 ("Consent_Date", "Date informed consent signed", "Date", "dd/mm/yyyy", "Yes", "Enrol only after consent"),
 ("Age_years", "Age at admission", "Integer", "18-110", "Yes", "Age_Flag checks range"),
 ("Sex", "Sex", "List", "Male; Female", "Yes", ""),
 ("Stroke_Type", "Type of stroke", "List", "Ischaemic; Haemorrhagic; Unknown", "Yes", "Confirmed by imaging"),
 ("Onset_Date", "Date of stroke onset", "Date", "dd/mm/yyyy", "Yes", "Last known well if unwitnessed"),
 ("Admission_Date", "Date of hospital admission", "Date", "dd/mm/yyyy", "Yes", "Must be on/after onset"),
 ("Days_Onset_to_Admission", "Days from onset to admission", "Formula", "Admission - Onset", "Auto", "Do not type"),
 ("Admission_NIHSS", "NIHSS score at admission", "Integer", "0-42", "Yes", "Stroke severity"),
 ("Hypertension", "History of hypertension", "List", "Yes; No; Unknown", "Yes", ""),
 ("Diabetes", "History of diabetes", "List", "Yes; No; Unknown", "Yes", ""),
 ("Smoker", "Smoking status", "List", "Never; Former; Current; Unknown", "Yes", ""),
 ("Atrial_Fibrillation", "Atrial fibrillation", "List", "Yes; No; Unknown", "Yes", ""),
 ("Thrombolysis", "Received thrombolysis", "List", "Yes; No; Not applicable", "Yes", ""),
 ("Discharge_Date", "Date of discharge", "Date", "dd/mm/yyyy", "Yes", ""),
 ("mRS_Discharge", "Modified Rankin Scale at discharge", "Integer", "0-6", "Yes", "6 = dead"),
 ("mRS_90d", "Modified Rankin Scale at 90 days", "Integer", "0-6", "Yes at day 90", "6 = dead"),
 ("mRS_Favourable_90d", "Favourable outcome (mRS 0-2)", "Formula", "Yes/No", "Auto", "Do not type"),
 ("Barthel_90d", "Barthel Index at 90 days", "Integer", "0-100", "Yes at day 90", "Activities of daily living"),
 ("Recurrent_Stroke_90d", "Recurrent stroke by 90 days", "List", "Yes; No; Unknown", "Yes at day 90", ""),
 ("Died_90d", "Died by 90 days", "List", "Yes; No; Unknown", "Yes at day 90", ""),
 ("Followup_Method", "How day-90 data were collected", "List", "Clinic visit; Telephone; Record review", "Yes at day 90", ""),
 ("Entered_By", "Initials of data entry person", "Text", "2-3 letters", "Yes", ""),
 ("Age_Flag", "Age range check", "Formula", "OK / CHECK", "Auto", "Do not type"),
]
for j, h in enumerate(cols, 1):
    c = dd.cell(row=1, column=j, value=h); c.font = bold; c.fill = head_fill; c.border = box
for i, r in enumerate(dict_rows, 2):
    for j, v in enumerate(r, 1):
        c = dd.cell(row=i, column=j, value=v); c.font = norm; c.alignment = wrap; c.border = box
for j, w in enumerate([24, 36, 10, 36, 14, 34], 1): dd.column_dimensions[get_column_letter(j)].width = w
dd.freeze_panes = "A2"

# ---------------------------------------------------------------- Visit schedule
vs = wb.create_sheet("Visit_Schedule")
vcols = ["Visit", "Timing", "Data collected", "Who / how"]
visits = [
 ("1 Screening and consent", "At admission", "Informed consent, Age, Sex, Consent_Date", "Study coordinator; written consent"),
 ("2 Baseline", "Within 24 h of admission", "Stroke_Type, Onset/Admission dates, Admission_NIHSS, risk factors, Thrombolysis", "Clinician and coordinator; medical record"),
 ("3 Discharge", "At discharge", "Discharge_Date, mRS_Discharge", "Clinician"),
 ("4 Follow-up", "Day 90 (+/- 14 days)", "mRS_90d, Barthel_90d, Recurrent_Stroke_90d, Died_90d, Followup_Method", "Coordinator; clinic, telephone or record review"),
]
for j, h in enumerate(vcols, 1):
    c = vs.cell(row=1, column=j, value=h); c.font = bold; c.fill = head_fill; c.border = box
for i, r in enumerate(visits, 2):
    for j, v in enumerate(r, 1):
        c = vs.cell(row=i, column=j, value=v); c.font = norm; c.alignment = wrap; c.border = box
for j, w in enumerate([26, 26, 70, 44], 1): vs.column_dimensions[get_column_letter(j)].width = w

# ---------------------------------------------------------------- Entry sheet
en = wb.create_sheet("eCRF_Entry")
heads = [r[0] for r in dict_rows]
for j, h in enumerate(heads, 1):
    c = en.cell(row=1, column=j, value=h); c.font = bold; c.fill = head_fill; c.border = box; c.alignment = Alignment(wrap_text=True)
    en.column_dimensions[get_column_letter(j)].width = 16
en.cell(row=2, column=1, value="Row 3 is an invented EXAMPLE: delete it before real use").font = Font(name=F, size=8, italic=True)
col = {h: get_column_letter(i + 1) for i, h in enumerate(heads)}
FIRST, LAST = 3, 102
formula_cols = {"Days_Onset_to_Admission", "mRS_Favourable_90d", "Age_Flag"}
for r in range(FIRST, LAST + 1):
    for h in heads:
        c = en[f"{col[h]}{r}"]; c.font = norm; c.border = box
        if h in formula_cols: c.fill = grey
        else: c.fill = yellow
    en[f"{col['Days_Onset_to_Admission']}{r}"] = f'=IF(AND(ISNUMBER({col["Onset_Date"]}{r}),ISNUMBER({col["Admission_Date"]}{r})),{col["Admission_Date"]}{r}-{col["Onset_Date"]}{r},"")'
    en[f"{col['mRS_Favourable_90d']}{r}"] = f'=IF({col["mRS_90d"]}{r}="","",IF({col["mRS_90d"]}{r}<=2,"Yes","No"))'
    en[f"{col['Age_Flag']}{r}"] = f'=IF({col["Age_years"]}{r}="","",IF(OR({col["Age_years"]}{r}<18,{col["Age_years"]}{r}>110),"CHECK","OK"))'
    en[f"{col['Days_Onset_to_Admission']}{r}"].number_format = "0"
    for h in ("Consent_Date", "Onset_Date", "Admission_Date", "Discharge_Date"):
        en[f"{col[h]}{r}"].number_format = "dd/mm/yyyy"
# invented example row (row 3)
ex = {"Subject_ID": "STK-EXAMPLE", "Consent_Date": datetime.date(2026, 1, 12), "Age_years": 62, "Sex": "Male",
      "Stroke_Type": "Ischaemic", "Onset_Date": datetime.date(2026, 1, 11), "Admission_Date": datetime.date(2026, 1, 12),
      "Admission_NIHSS": 9, "Hypertension": "Yes", "Diabetes": "No", "Smoker": "Former", "Atrial_Fibrillation": "No",
      "Thrombolysis": "No", "Discharge_Date": datetime.date(2026, 1, 20), "mRS_Discharge": 3, "mRS_90d": 2,
      "Barthel_90d": 85, "Recurrent_Stroke_90d": "No", "Died_90d": "No", "Followup_Method": "Telephone", "Entered_By": "AB"}
for h, v in ex.items():
    c = en[f"{col[h]}{FIRST}"]; c.value = v; c.font = blue
# validation
def add_list(h, options):
    dv = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True, showErrorMessage=True)
    dv.error = f"Choose one of: {', '.join(options)}"; en.add_data_validation(dv); dv.add(f"{col[h]}{FIRST}:{col[h]}{LAST}")
def add_whole(h, lo, hi):
    dv = DataValidation(type="whole", operator="between", formula1=str(lo), formula2=str(hi), allow_blank=True, showErrorMessage=True)
    dv.error = f"Enter a whole number from {lo} to {hi}"; en.add_data_validation(dv); dv.add(f"{col[h]}{FIRST}:{col[h]}{LAST}")
def add_date(h):
    dv = DataValidation(type="date", operator="greaterThan", formula1="36526", allow_blank=True, showErrorMessage=True)
    dv.error = "Enter a valid date (dd/mm/yyyy)"; en.add_data_validation(dv); dv.add(f"{col[h]}{FIRST}:{col[h]}{LAST}")
add_list("Sex", ["Male", "Female"]); add_list("Stroke_Type", ["Ischaemic", "Haemorrhagic", "Unknown"])
for h in ("Hypertension", "Diabetes", "Atrial_Fibrillation", "Recurrent_Stroke_90d", "Died_90d"): add_list(h, ["Yes", "No", "Unknown"])
add_list("Smoker", ["Never", "Former", "Current", "Unknown"]); add_list("Thrombolysis", ["Yes", "No", "Not applicable"])
add_list("Followup_Method", ["Clinic visit", "Telephone", "Record review"])
add_whole("Age_years", 18, 110); add_whole("Admission_NIHSS", 0, 42); add_whole("mRS_Discharge", 0, 6)
add_whole("mRS_90d", 0, 6); add_whole("Barthel_90d", 0, 100)
for h in ("Consent_Date", "Onset_Date", "Admission_Date", "Discharge_Date"): add_date(h)
en.freeze_panes = "B2"; en.row_dimensions[1].height = 30
wb.move_sheet("eCRF_Entry", offset=-2)       # order: Legend, eCRF_Entry, Data_Dictionary, Visit_Schedule
wb.save("Stroke_Followup_eCRF_Template.xlsx")
print("saved")
