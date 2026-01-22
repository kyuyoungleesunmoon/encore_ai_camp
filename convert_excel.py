import os
from markitdown import MarkItDown

def convert_excel_to_md(input_file, output_file):
    if not os.path.exists(input_file):
        print(f"Error: File not found - {input_file}")
        return

    print(f"Converting '{input_file}' to Markdown...")
    
    try:
        md = MarkItDown()
        result = md.convert(input_file)
        
        if result and result.text_content:
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(result.text_content)
            print(f"Success! Saved to '{output_file}'")
        else:
            print("Warning: No content converted.")
            
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    target_file = "AI 캠퍼스 상세 커리큘럼(3차)_엔코아(취합).xlsx"
    output_md = "AI_Curriculum.md"
    convert_excel_to_md(target_file, output_md)
