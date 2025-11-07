import os
import gspread
import pandas as pd
from oauth2client.service_account import ServiceAccountCredentials
import streamlit as st

def get_gspread_client():
    sa_path = st.secrets.get("google_service_account", None)
    if not sa_path:
        raise RuntimeError("Google service account JSON path not found in st.secrets.")
    scope = ['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
    creds = ServiceAccountCredentials.from_json_keyfile_name(sa_path, scope)
    client = gspread.authorize(creds)
    return client

def read_sheet(sheet_id, sheet_name="transactions"):
    client = get_gspread_client()
    sheet = client.open_by_key(sheet_id).worksheet(sheet_name)
    data = sheet.get_all_records()
    return pd.DataFrame(data)

def write_rows(sheet_id, df, sheet_name="transactions", clear_first=False):
    client = get_gspread_client()
    sh = client.open_by_key(sheet_id)
    try:
        worksheet = sh.worksheet(sheet_name)
    except gspread.exceptions.WorksheetNotFound:
        worksheet = sh.add_worksheet(title=sheet_name, rows=1000, cols=20)
    if clear_first:
        worksheet.clear()
    header = df.columns.tolist()
    worksheet.update([header] + df.fillna('').values.tolist())
    return True

def append_row(sheet_id, row_values, sheet_name="transactions"):
    client = get_gspread_client()
    sh = client.open_by_key(sheet_id)
    try:
        worksheet = sh.worksheet(sheet_name)
    except gspread.exceptions.WorksheetNotFound:
        worksheet = sh.add_worksheet(title=sheet_name, rows=1000, cols=20)
    worksheet.append_row(row_values)
    return True
