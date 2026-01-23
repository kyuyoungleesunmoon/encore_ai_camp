import openpyxl
import os
import sys

def inspect_excel(input_file, output_file):
    print(f"Loading: {input_file}")
    try:
        wb = openpyxl.load_workbook(input_file, data_only=True)
    except Exception as e:
        print(f"Error: {e}")
        return

    with open(output_file, 'w', encoding='utf-8') as f:
        for sheet_name in wb.sheetnames:
            f.write(f"\n--- Sheet: {sheet_name} ---\n")
            ws = wb[sheet_name]
            
            # Scan first 50 rows to find landmarks
            rows = list(ws.iter_rows(max_row=50, values_only=True))
            
            for i, row in enumerate(rows):
                # Replace None with empty string and clean whitespace
                cleaned_row = [str(x).strip() if x is not None else "" for x in row]
                # Join with a delimiter
                row_str = " | ".join(cleaned_row)
                
                # Write to file
                f.write(f"Row {i+1}: {row_str}\n")

    print(f"Inspection complete. Results saved to {output_file}")

if __name__ == "__main__":
    base_dir = r"C:\5.encore_ai_camp"
    input_path = os.path.join(base_dir, "merged", "AI 캠퍼스 상세 커리큘럼_260122(수정).xlsx")
    output_path = os.path.join(base_dir, "inspection_result.txt")
    inspect_excel(input_path, output_path)
