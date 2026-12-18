import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
import pandas as pd
import requests

CABI_XML_URL = "https://capitalbikeshare-data.s3.amazonaws.com/"
RAW_CABI_DATA = Path("cabi_data")  # downloaded zip files are kept here
YEARS = range(2015, 2024)  # 2015 through 2023

# Older and newer files use different column names
RENAME = {
    "Start station": "start_station_name",
    "End station": "end_station_name",
    "Start station number": "start_station_id",
    "End station number": "end_station_id",
}

# The only columns the other scripts use (older files have no coordinates)
COLUMNS = [
    "start_station_id", "start_station_name", "start_lat", "start_lng",
    "end_station_id", "end_station_name", "end_lat", "end_lng",
]

# Need to read as strings for matching them to other stations.
ID_COLUMNS = ["Start station number", "End station number",
              "start_station_id", "end_station_id"]



def list_bucket():
    names = []
    marker = ""

    while True:
        response = requests.get(CABI_XML_URL, params={"marker": marker})
        response.raise_for_status()

        page = []
        for element in ET.fromstring(response.content).iter():
            if element.tag.endswith("Key"):
                page.append(element.text)

        names.extend(page)

        if len(page) < 1000:  # the bucket returns at most 1000 names per request
            return names

        marker = page[-1]


def find_zip_files():
    files = {}

    for name in list_bucket():
        if not name.endswith(".zip") or "tripdata" not in name:
            continue

        match = re.match(r"(\d{4})", name)  # file names start with the year
        if match is None:
            continue

        year = int(match[1])
        if year in YEARS:
            files[name] = year

    return files


def download(name):
    RAW_CABI_DATA.mkdir(exist_ok=True)
    path = RAW_CABI_DATA / name

    if not path.exists():
        response = requests.get(CABI_XML_URL + name)
        response.raise_for_status()  # don't save an error page as a zip file
        path.write_bytes(response.content)

    return path


def is_wanted_column(column):
    return RENAME.get(column, column) in COLUMNS


def read_zip(path):
    tables = []

    with zipfile.ZipFile(path) as archive:
        for csv_name in archive.namelist():
            if not csv_name.endswith(".csv") or csv_name.startswith("__MACOSX"): # dealing with macos junk
                continue

            id_types = {}
            for column in ID_COLUMNS:
                id_types[column] = str

            with archive.open(csv_name) as csv_file:
                table = pd.read_csv(csv_file, usecols=is_wanted_column, dtype=id_types)

            table = table.rename(columns=RENAME)
            tables.append(table.reindex(columns=COLUMNS)) # make missing files blank

    return pd.concat(tables, ignore_index=True)


def load_year(year, zip_files=None):
    if zip_files is None:
        zip_files = find_zip_files()

    tables = []

    for name in sorted(zip_files):
        if zip_files[name] == year:
            print(f"  reading {name}")
            tables.append(read_zip(download(name)))

    if not tables:
        raise ValueError(f"No trip files found for {year}")

    df = pd.concat(tables, ignore_index=True)

    for column in ["start_station_id", "end_station_id"]:
        df[column] = df[column].astype("string").str.replace(r"\.0$", "", regex=True) # Getting rid of decimal places

    return df

