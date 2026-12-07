#!/usr/bin/env python3
"""
Prison Statistics India (PSI) PDF Data Extraction Pipeline
=========================================================
Author: CSE Project Team - Justice Gap Analytics
Description:
    Parses NCRB Prison Statistics India (PSI) annual PDF reports to extract
    tabular statistical data (Jail Capacities, Inmate Occupancy, Undertrial Ratios,
    Detention Durations, and Staff Vacancies) into clean, standardized Pandas DataFrames
    and exports them to CSV / SQLite databases.

Requirements:
    pip install pdfplumber pandas pypdf
"""

import sys
import os
import re
import argparse
import pandas as pd
import pdfplumber
from pypdf import PdfReader


class PSIPDFParser:
    """
    Parser for NCRB Prison Statistics India (PSI) PDF reports.
    Provides table extraction via pdfplumber with fallback regex parsing via pypdf.
    """

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    @staticmethod
    def clean_numeric(val: str) -> str:
        """Strips commas, line breaks, and extra spaces from numeric text values."""
        if not val or pd.isna(val):
            return ""
        val_str = str(val).replace('\n', ' ').replace('\r', '').strip()
        # Remove Indian formatting commas (e.g., 1,23,456 -> 123456)
        cleaned = re.sub(r'[^\d.]', '', val_str)
        return cleaned if cleaned else val_str

    @staticmethod
    def normalize_state_name(state_name: str) -> str:
        """Standardizes Indian State and UT names for consistent joining across modules."""
        if not state_name:
            return ""
        name = state_name.strip().upper()
        # Entity mappings
        mappings = {
            'A & N ISLANDS': 'ANDAMAN & NICOBAR ISLANDS',
            'A&N ISLANDS': 'ANDAMAN & NICOBAR ISLANDS',
            'D & N HAVELI': 'DADRA & NAGAR HAVELI AND DAMAN & DIU',
            'DAMAN & DIU': 'DADRA & NAGAR HAVELI AND DAMAN & DIU',
            'D&N HAVELI AND DAMAN & DIU': 'DADRA & NAGAR HAVELI AND DAMAN & DIU',
            'JAMMU AND KASHMIR': 'JAMMU & KASHMIR',
            'ORISSA': 'ODISHA',
            'PUDUCHERRY': 'PUDUCHERRY',
            'TELANGANA': 'TELANGANA'
        }
        for k, v in mappings.items():
            if k in name:
                return v
        return name

    def extract_tables_pdfplumber(self, pages: list = None) -> list:
        """
        Extracts structured tables from specified pages using pdfplumber.
        
        Args:
            pages (list): 1-indexed list of page numbers to parse. If None, parses all pages.
            
        Returns:
            list of pd.DataFrame
        """
        extracted_dfs = []
        with pdfplumber.open(self.pdf_path) as pdf:
            target_pages = pages if pages else range(1, len(pdf.pages) + 1)
            for page_num in target_pages:
                if page_num < 1 or page_num > len(pdf.pages):
                    continue
                page = pdf.pages[page_num - 1]
                tables = page.extract_tables()
                
                for idx, table in enumerate(tables):
                    if not table or len(table) < 2:
                        continue
                    
                    # Convert to DataFrame
                    raw_df = pd.DataFrame(table)
                    
                    # Use first row as header if valid, otherwise create generic headers
                    header = [str(c).replace('\n', ' ').strip() if c else f"Col_{i}" 
                              for i, c in enumerate(raw_df.iloc[0])]
                    df = pd.DataFrame(raw_df.values[1:], columns=header)
                    
                    # Basic cleaning - support Pandas < 2.1 (applymap) and >= 2.1 / 2.2+ (map)
                    df = df.fillna('')
                    clean_fn = lambda x: str(x).replace('\n', ' ').strip()
                    if hasattr(df, 'map'):
                        df = df.map(clean_fn)
                    else:
                        df = df.applymap(clean_fn)
                    
                    # Add metadata tag
                    df.attrs['page_number'] = page_num
                    df.attrs['table_index'] = idx
                    extracted_dfs.append(df)
                    
        return extracted_dfs

    def extract_text_pypdf(self, page_num: int) -> str:
        """Extracts raw text from a single page using pypdf for regex processing."""
        reader = PdfReader(self.pdf_path)
        if 1 <= page_num <= len(reader.pages):
            return reader.pages[page_num - 1].extract_text()
        return ""

    def parse_state_occupancy_table(self, page_num: int) -> pd.DataFrame:
        """
        Parses state-wise inmate population and capacity tables (Table 2.1 / 2.2 format).
        Demonstrates regex fallback parsing when visual grid lines are missing.
        """
        text = self.extract_text_pypdf(page_num)
        lines = text.split('\n')
        
        records = []
        # Matching pattern: State Name followed by numeric columns (Capacity, Convicts, Undertrials, Total)
        pattern = re.compile(
            r'^\s*(\d+)?\s*([A-Za-z\s&.]+?)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)'
        )
        
        for line in lines:
            match = pattern.search(line)
            if match:
                s_no, state_raw, capacity, convicts, undertrials, detenues, total = match.groups()
                state_clean = self.normalize_state_name(state_raw)
                if state_clean and not state_clean.startswith("TOTAL"):
                    records.append({
                        'State_UT': state_clean,
                        'Sanctioned_Capacity': int(self.clean_numeric(capacity) or 0),
                        'Convicts': int(self.clean_numeric(convicts) or 0),
                        'Undertrials': int(self.clean_numeric(undertrials) or 0),
                        'Detenues': int(self.clean_numeric(detenues) or 0),
                        'Total_Inmates': int(self.clean_numeric(total) or 0)
                    })
                    
        df = pd.DataFrame(records)
        
        if not df.empty:
            # Derived metrics
            df['Occupancy_Rate_Percent'] = (df['Total_Inmates'] / df['Sanctioned_Capacity'] * 100).round(2)
            df['Undertrial_Share_Percent'] = (df['Undertrials'] / df['Total_Inmates'] * 100).round(2)
            
        return df

    @staticmethod
    def validate_inmate_checksum(df: pd.DataFrame) -> bool:
        """
        Validates that Total Inmates == Convicts + Undertrials + Detenues + Others.
        Logs any mismatched rows for data audit compliance.
        """
        required_cols = {'Convicts', 'Undertrials', 'Total_Inmates'}
        if not required_cols.issubset(df.columns):
            print("[Warning] Missing required columns for checksum validation.")
            return False
        
        detenues = df['Detenues'] if 'Detenues' in df.columns else 0
        computed_total = df['Convicts'] + df['Undertrials'] + detenues
        mismatches = df[df['Total_Inmates'] != computed_total]
        
        if not mismatches.empty:
            print(f"[Checksum Audit Alert] Found {len(mismatches)} rows with total inmate mismatches:")
            print(mismatches[['State_UT', 'Total_Inmates', 'Convicts', 'Undertrials']])
            return False
        else:
            print("[Checksum Audit Passed] All inmate totals match category sums perfectly.")
            return True


def main():
    parser = argparse.ArgumentParser(description="Parse NCRB Prison Statistics India (PSI) PDF Reports")
    parser.add_argument("--pdf", type=str, required=True, help="Path to input PSI PDF file")
    parser.add_argument("--pages", type=int, nargs="+", help="Page numbers to extract tables from (e.g. --pages 25 26 27)")
    parser.add_argument("--output", type=str, default="psi_extracted_data.csv", help="Output CSV path")
    
    args = parser.parse_args()
    
    print(f"=== Starting PSI PDF Extraction: {args.pdf} ===")
    psi_parser = PSIPDFParser(args.pdf)
    
    # Extract via pdfplumber
    dfs = psi_parser.extract_tables_pdfplumber(pages=args.pages)
    print(f"Extracted {len(dfs)} raw tables from specified pages.")
    
    if dfs:
        # Save first extracted table as sample CSV output
        sample_df = dfs[0]
        sample_df.to_csv(args.output, index=False)
        print(f"Successfully exported extracted table to '{args.output}'.")
    else:
        print("No tables found via auto-detection. Attempting fallback regex parsing...")
        if args.pages:
            fallback_df = psi_parser.parse_state_occupancy_table(args.pages[0])
            if not fallback_df.empty:
                psi_parser.validate_inmate_checksum(fallback_df)
                fallback_df.to_csv(args.output, index=False)
                print(f"Successfully exported regex-parsed table to '{args.output}'.")


if __name__ == "__main__":
    main()
