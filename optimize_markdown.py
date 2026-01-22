import pandas as pd
import os

def df_to_markdown_manual(df):
    """
    Manually convert a DataFrame to a Markdown table string.
    """
    # Convert all to string
    df = df.astype(str)
    
    # Calculate column widths for pretty printing (optional, but nice)
    # For AI readability, alignment doesn't strictly matter, but it helps humans debug.
    # We will just do a simple join for robustness.
    
    rows = []
    
    # We are not using headers from the DF, treating everything as data rows
    # because we read with header=None.
    
    for index, row in df.iterrows():
        # Replace newlines in cells to prevent breaking the table
        clean_row = [val.replace('\n', '<br>').replace('|', '\|') for val in row]
        row_str = "| " + " | ".join(clean_row) + " |"
        rows.append(row_str)
        
    return "\n".join(rows)

def clean_excel_to_md(input_file, output_file):
    if not os.path.exists(input_file):
        print(f"Error: File not found - {input_file}")
        return

    print(f"Processing '{input_file}'...")
    
    try:
        xl = pd.ExcelFile(input_file)
        sheet_names = xl.sheet_names
        
        markdown_output = []
        
        for sheet in sheet_names:
            print(f"  - Reading sheet: {sheet}")
            markdown_output.append(f"# {sheet}\n")
            
            # Read the sheet
            df = pd.read_excel(input_file, sheet_name=sheet, header=None)
            
            # 1. Clean NaN values
            df = df.fillna("")
            
            # 2. Clean "Unnamed: ..." patterns
            df = df.astype(str)
            df = df.replace(r'^Unnamed:.*$', '', regex=True)
            df = df.replace(r'nan', '', regex=True)

            # 3. Basic Forward Fill for first column only (often index/category)
            # Only if it looks like there are gaps in the first column that should be filled
            # But be careful not to fill across different sections.
            # Let's skip ffill for now to be safe, or just do it on specific known columns if identified.
            # "Neo" sheet structure: Col 0 is Index. Col 1 is "Subject". 
            # If Col 0 is empty but Col 1 has value, it might belong to previous index.
            # Let's rely on empty strings being cleaner than "NaN".

            # 4. Remove columns that are completely empty
            # df.replace("", float("NaN"), inplace=True)
            # df.dropna(how='all', axis=1, inplace=True)
            # df.fillna("", inplace=True)

            # 5. Convert to Markdown Table (Manual)
            md_table = df_to_markdown_manual(df)
            
            markdown_output.append(md_table)
            markdown_output.append("\n\n")

        # Final Write
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("\n".join(markdown_output))
        
        print(f"Success! Optimized Markdown saved to '{output_file}'")
        
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    target_file = "AI 캠퍼스 상세 커리큘럼(3차)_엔코아(취합).xlsx"
    output_md = "AI_Curriculum_Clean.md"
    clean_excel_to_md(target_file, output_md)
