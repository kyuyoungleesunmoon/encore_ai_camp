import pandas as pd
import json
import os
import re

def parse_sheet(df, sheet_name):
    """
    Parses a single sheet DataFrame into a structured dictionary.
    """
    course_data = {
        "sheet_name": sheet_name,
        "metadata": {},
        "subjects": []
    }
    
    # 1. Extract Top-level Metadata (rough heuristic)
    # We look at the first 10 rows for specific keywords in Col 0
    for i in range(min(15, len(df))):
        key = str(df.iloc[i, 0]).strip()
        val = str(df.iloc[i, 2]).strip() # Usually value is in Col 2
        
        if "과정명" in key:
            course_data["metadata"]["title"] = val
        elif "직무" in key:
            course_data["metadata"]["job_desc"] = val
        elif "목표" in key and "교육과정" in key:
             course_data["metadata"]["goal"] = val
    
    # 2. Parse Subjects
    # Iterate through rows and maintain state
    current_subject = None
    in_unit_section = False
    
    # Columns mapping (based on visual inspection of standard layout)
    # 0: Index, 1: Label, 2: Content/Name, 3: Goal, 4: Content ...
    # We verify this mapping by checking the "단원명" header row
    
    # Finding the main table start
    # We assume standard structure.
    
    for i, row in df.iterrows():
        col0 = str(row[0]).strip()
        col1 = str(row[1]).strip()
        col2 = str(row[2]).strip()
        
        # Check for numeric index in Col 0 -> New Subject
        if col0.isdigit() and col0 != "0": # '1', '2', ...
            # Save previous subject if exists
            if current_subject:
                course_data["subjects"].append(current_subject)
            
            # Start new subject
            print(f"    Found Subject {col0}: {col2}")
            current_subject = {
                "id": col0,
                "name": col2,
                "goals": "",
                "contents": "",
                "units": []
            }
            in_unit_section = False
            continue
            
        if current_subject:
            # Parse Subject Metadata
            if "교과목 훈련 목표" in col1:
                current_subject["goals"] = col2
            elif "교과목 훈련 내용" in col1:
                current_subject["contents"] = col2
                
            # Detect Unit Section Header
            elif "단원명" in col1:
                in_unit_section = True
                continue # This is just a header row
                
            # Parse Units
            elif in_unit_section:
                # End condition for specific subject
                if "합계 시간" in col1:
                    in_unit_section = False
                    continue
                    
                # Valid Unit Row?
                # Col 0 is usually empty/NaN or float nan. Col 2 should have Unit Name.
                # Col 1 is usually empty for unit rows (since "단원명" was the header for Col 1? No, Col 1 header was '단원명')
                # Wait, looking at markdown:
                # | NaN | 단원명(Col1) | 학습목표(Col2) | ...
                # | NaN | Python(Col1 value?) | ...
                
                # Let's re-verify column index from markdown output in previous steps.
                # Markdown: | NaN | Python | ...
                # In the raw excel read with header=None:
                # Row 13: [NaN, "단원명", "학습목표", "학습내용", "활용 솔루션", "엔코아...", "활용 데이터", "학습시간"]
                # Row 14: [NaN, "Python", "목표...", "내용...", "Python", "X", "Data...", 56]
                
                # So Unit Name is actually Col 1.
                
                # Check if it has a valid Unit name (not nan, not empty)
                unit_name = str(row[1]).strip()
                if unit_name and unit_name.lower() != "nan":
                    # It's a unit!
                    unit = {
                        "name": unit_name,
                        "learning_goal": str(row[2]).strip().replace('nan', ''),
                        "learning_content": str(row[3]).strip().replace('nan', ''),
                        "solutions": str(row[4]).strip().replace('nan', ''),
                        "encoa_solution": str(row[5]).strip().replace('nan', ''),
                        "data": str(row[6]).strip().replace('nan', ''),
                        "hours": str(row[7]).strip().replace('nan', '')
                    }
                    current_subject["units"].append(unit)

    # Append the last subject
    if current_subject:
        course_data["subjects"].append(current_subject)
        
    return course_data

def convert_to_json(input_file, output_file):
    if not os.path.exists(input_file):
        print("Input file not found.")
        return

    print(f"Reading {input_file}...")
    xl = pd.ExcelFile(input_file)
    
    all_data = []
    
    for sheet in xl.sheet_names:
        print(f"  Processing sheet: {sheet}")
        df = pd.read_excel(input_file, sheet_name=sheet, header=None)
        
        # Pre-clean string NaNs for easier parsing
        df = df.astype(str).replace(r'nan', '', regex=True)
        # df.fillna("", inplace=True) # If not all str
        
        sheet_data = parse_sheet(df, sheet)
        all_data.append(sheet_data)
        
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False)
        
    print(f"Saved JSON to {output_file}")

if __name__ == "__main__":
    convert_to_json("AI 캠퍼스 상세 커리큘럼(3차)_엔코아(취합).xlsx", "AI_Curriculum.json")
