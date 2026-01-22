import pandas as pd

def debug_meta_sheet():
    file_path = "AI 캠퍼스 상세 커리큘럼(3차)_엔코아(취합).xlsx"
    df = pd.read_excel(file_path, sheet_name="META#", header=None)
    
    # Locate the row for "AI Ready Data 구축 실습"
    print("Searching for 'AI Ready Data 구축 실습' in META# ...")
    
    for idx, row in df.iterrows():
        # Check Col 1 or 2
        col1 = str(row[1])
        if "AI Ready Data 구축 실습" in col1:
            print(f"Found at Row {idx}:")
            print(row.values)
            print(f"  - Col 7 (Hours): '{row[7]}'")

if __name__ == "__main__":
    debug_meta_sheet()
