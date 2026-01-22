import pandas as pd
import json
import os
import re

def normalize(text):
    """Aggressive normalization: remove all whitespace and newlines."""
    if pd.isna(text):
        return ""
    return str(text).replace('\n', '').replace(' ', '').replace('\r', '').strip()

def verify_integration_v2(excel_path, json_path):
    print(f"Verifying {json_path} against {excel_path} (V2)...")
    
    with open(json_path, 'r', encoding='utf-8') as f:
        json_data = json.load(f)
        
    xl = pd.ExcelFile(excel_path)
    errors = []
    
    for sheet_obj in json_data:
        sheet_name = sheet_obj['sheet_name']
        print(f"  Checking sheet: {sheet_name}")
        
        try:
            df = pd.read_excel(excel_path, sheet_name=sheet_name, header=None)
        except ValueError:
            errors.append(f"Sheet '{sheet_name}' not found in Excel.")
            continue
            
        # Create a list of 'signatures' from Excel rows to match against
        # Signature: (Normalized Col 1 (Unit Name), Normalized Col 7 (Hours))
        # We also store the full row index to track what we matched
        
        excel_rows = []
        for idx, row in df.iterrows():
            # We assume Unit Name is in Col 1, Hours in Col 7 based on previous logic
            u_name = normalize(row[1])
            u_hours = normalize(row[7])
            excel_rows.append({
                "idx": idx,
                "name": u_name,
                "hours": u_hours,
                "full_row": normalize(row.astype(str).sum()) # Backup for weak matching
            })
            
        # Verify JSON Units
        for subject in sheet_obj['subjects']:
            for unit in subject['units']:
                if "교과목 단위 프로젝트" in unit['name']: 
                    continue # Skip placeholders
                
                target_name = normalize(unit['name'])
                target_hours = normalize(unit['hours'])
                
                # Try to find a match in Excel Rows
                match_found = False
                
                for ex_row in excel_rows:
                    # Strict match: Name AND Hours must match
                    if ex_row['name'] == target_name and ex_row['hours'] == target_hours:
                        match_found = True
                        break
                    
                    # Weak match: If Hours match and Name is very contained? 
                    # Or Name matches and Hours is missing in Excel (NaN)?
                    
                if not match_found:
                    # Check if at least Name exists (to distinguish "Wrong Hours" from "Missing Unit")
                    title_match = any(r['name'] == target_name for r in excel_rows)
                    if title_match:
                         # Find what the hours were for those title matches
                         found_hours = [r['hours'] for r in excel_rows if r['name'] == target_name]
                         errors.append(f"[{sheet_name}] Hour Mismatch for '{unit['name']}': JSON wants {target_hours}, Excel has {found_hours}")
                    else:
                         errors.append(f"[{sheet_name}] Unit Missing entirely: '{unit['name']}'")

    if not errors:
        print("✅ SUCCESS: All JSON units found in Excel with correct hours.")
    else:
        print("❌ INTEGRITY ISSUES FOUND:")
        for e in errors:
            print(f"  - {e}")

if __name__ == "__main__":
    verify_integration_v2("AI 캠퍼스 상세 커리큘럼(3차)_엔코아(취합).xlsx", "AI_Curriculum.json")
