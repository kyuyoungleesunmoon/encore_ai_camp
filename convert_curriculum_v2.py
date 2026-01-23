import openpyxl
import os
import re

def clean_str(val):
    if val is None:
        return ""
    return str(val).strip()

def unmerge_and_fill(ws):
    """
    Unmerges all merged cells in the worksheet and fills the unmerged range
    with the value from the top-left cell.
    """
    # Copy range list because unmerging modifies the list
    merged_ranges = list(ws.merged_cells.ranges)
    
    for merged_range in merged_ranges:
        min_col, min_row, max_col, max_row = merged_range.min_col, merged_range.min_row, merged_range.max_col, merged_range.max_row
        
        # Get top-left value
        top_left_cell = ws.cell(row=min_row, column=min_col)
        value = top_left_cell.value
        
        # Unmerge
        ws.unmerge_cells(start_row=min_row, start_column=min_col, end_row=max_row, end_column=max_col)
        
        # Fill cells
        for row in range(min_row, max_row + 1):
            for col in range(min_col, max_col + 1):
                ws.cell(row=row, column=col).value = value

def convert_excel_to_structured_md(input_file, output_dir):
    print(f"Loading: {input_file}")
    try:
        wb = openpyxl.load_workbook(input_file, data_only=True)
    except Exception as e:
        print(f"Error loading file: {e}")
        return

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # ... (imports and unmerge_and_fill remain same)

    for sheet_name in wb.sheetnames:
        print(f"Processing sheet: {sheet_name}")
        ws = wb[sheet_name]
        
        # 1. Unmerge and Fill
        unmerge_and_fill(ws)
        
        rows = list(ws.iter_rows(values_only=True))
        
        # 2. Identify Section Landmarks
        idx_compare = -1
        idx_overview = -1
        idx_details = -1
        
        for i, row in enumerate(rows):
            row_str = " ".join([clean_str(x) for x in row])
            if "비교 항목" in row_str and idx_compare == -1:
                idx_compare = i
            if "1. 과정 개요" in row_str and idx_overview == -1:
                idx_overview = i
            if "2. 상세내용" in row_str and idx_details == -1:
                idx_details = i
        
        print(f"Landmarks: Compare={idx_compare}, Overview={idx_overview}, Details={idx_details}")
        
        md_lines = []
        md_lines.append(f"# {sheet_name}")
        md_lines.append("")
        
        # 3. Parse '비교 항목' (Compare Section)
        if idx_compare != -1:
            end_idx = idx_overview if idx_overview != -1 else idx_details
            if end_idx == -1: end_idx = len(rows)
            
            md_lines.append("## 비교 항목")
            md_lines.append("")
            
            # Find header row in this section
            header_row = rows[idx_compare] # Assuming the row with "비교 항목" is the header
            headers = [clean_str(x) for x in header_row]
            
            col_item, col_old, col_new, col_reason = 1, 2, 3, 4 # Default fallback
            
            # Process rows
            for i in range(idx_compare + 1, end_idx):
                row = rows[i]
                if not any(row): continue
                
                # Check if we have valid indices
                if len(row) <= 4: continue

                item = clean_str(row[1]) 
                old_val = clean_str(row[2])
                new_val = clean_str(row[3])
                reason = clean_str(row[4])
                
                if "비교 항목" in item: continue # Skip repeated header if any
                if not item: continue
                
                md_lines.append(f"### {item}")
                if old_val: md_lines.append(f"- 기존 커리큘럼 : {old_val}")
                if new_val: md_lines.append(f"- 변경 커리큘럼 : {new_val}")
                if reason: md_lines.append(f"- 변경이유 : {reason}")
                md_lines.append("")

        # 4. Parse '1. 과정 개요' (Overview Section)
        if idx_overview != -1:
            end_idx = idx_details if idx_details != -1 else len(rows)
            
            md_lines.append("## 1. 과정 개요")
            md_lines.append("")
            
            for i in range(idx_overview + 1, end_idx):
                row = rows[i]
                key = clean_str(row[0])
                if not key: continue
                if "1. 과정 개요" in key: continue
                
                # Finding the value: 
                # Strategy: Look for the first non-empty cell that is NOT the key itself.
                # Since unmerge might fill Col 1 with Key, we should skip identical values at the start.
                val = ""
                # Typically Value is in Col 2 (Index 2) or Col 1 if not merged. 
                # Let's inspect Col 2 first as it's the likely data column.
                if len(row) > 2 and clean_str(row[2]):
                    val = clean_str(row[2])
                elif len(row) > 1 and clean_str(row[1]) and clean_str(row[1]) != key:
                    val = clean_str(row[1])
                
                if key and val:
                    md_lines.append(f"- {key} : {val}")

            md_lines.append("")

        # 5. Parse '2. 상세내용' (Details Section)
        if idx_details != -1:
            md_lines.append("## 2. 상세내용")
            md_lines.append("")
            
            current_module_name = ""
            table_header_map = {} 
            
            for i in range(idx_details + 1, len(rows)):
                row = rows[i]
                if len(row) < 2: continue
                
                col0 = clean_str(row[0])
                col1 = clean_str(row[1])
                
                # Check for new module based on change in Col 0 or detecting number
                # But since Col 0 is filled down, every row has the number.
                # So we detect valid "교과목 명" row.
                
                if col1 == "교과목 명":
                     # New Module Start
                     val = ""
                     # Value often in Col 2
                     if len(row) > 2: val = clean_str(row[2])
                     current_module_name = val
                     # Try to get module number from Col 0
                     mod_num = col0 if col0 else "?"
                     md_lines.append(f"### [{mod_num}] {current_module_name}")
                
                elif col1 in ["교과목 훈련 목표", "교과목 훈련 내용"]:
                     val = ""
                     if len(row) > 2: val = clean_str(row[2])
                     md_lines.append(f"- {col1} : {val}")
                
                elif col1 == "단원명":
                    # Table Header
                    md_lines.append("")
                    md_lines.append("#### 세부 커리큘럼")
                    table_header_map = {}
                    for c_idx, cell in enumerate(row):
                        c_val = clean_str(cell)
                        if c_val:
                            table_header_map[c_idx] = c_val
                
                elif col1 and col1 not in ["합계 시간", "단원명", "교과목 명", "교과목 훈련 목표", "교과목 훈련 내용"]:
                    # Content Row
                    # Must be inside a table (after "단원명" seen)
                    
                    unit_name = col1
                    md_lines.append(f"**{unit_name}**")
                    
                    seen_entries = set() # For deduplication within this row
                    
                    for c_idx, cell in enumerate(row):
                        if c_idx <= 1: continue # Skip unit name
                        
                        header_name = table_header_map.get(c_idx, "")
                        val = clean_str(cell)
                        
                        target_headers = ["학습목표", "학습내용", "활용 솔루션", "리소스", "활용 데이터"]
                        
                        if header_name in target_headers and val:
                            entry = (header_name, val)
                            if entry not in seen_entries:
                                md_lines.append(f"- {header_name} : {val}")
                                seen_entries.add(entry)
                    
                    md_lines.append("")

                    
        # Save File
        safe_name = re.sub(r'[\\/*?:"<>|]', "", sheet_name)
        output_file = os.path.join(output_dir, f"{safe_name}.md")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("\n".join(md_lines))
        print(f"Generated: {output_file}")


if __name__ == "__main__":
    base_dir = r"C:\5.encore_ai_camp"
    input_path = os.path.join(base_dir, "merged", "AI 캠퍼스 상세 커리큘럼_260122(수정).xlsx")
    output_dir = os.path.join(base_dir, "merged")
    
    convert_excel_to_structured_md(input_path, output_dir)
