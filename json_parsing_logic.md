# JSON Conversion Logic

The Excel file has a complex, presentation-oriented structure. We will convert it into a semantic JSON structure.

## Target JSON Structure
```json
{
  "sheets": [
    {
      "sheet_name": "AI Powered Pack",
      "course_info": {
        "title": "...",
        "goal": "...",
        "target_job": "..."
      },
      "subjects": [
        {
          "id": 1,
          "name": "Programming Basics",
          "goals": "...",
          "contents": "...",
          "units": [
             {
               "name": "Python",
               "learning_goal": "...",
               "learning_content": "...",
               "solutions": "...",
               "hours": 56
             }
          ]
        }
      ]
    }
  ]
}
```

## Parsing Rules (Heuristics)
1. **Metadata Section**: Rows 0-9 usually contain Key-Value pairs like "과정명", "직군/직무". We will extract these sparsely.
2. **Subject Detection**: Look for integers in Column 0 (e.g., 1, 2, 3..). This marks the start of a `Subject`.
   - `Subject Name` is in Column 2.
3. **Subject Metadata**:
   - Rows following a Subject start often contain "교과목 훈련 목표" (Col 1).
4. **Unit Header Detection**:
   - Look for "단원명" in Col 1. The rows following this are `Units`.
5. **Unit Extraction**:
   - Rows where Col 0 is Empty/NaN and Col 1 is Empty/NaN, but Col 2 has text?
   - Wait, looking at markdown:
     - Header: | NaN | 단원명 | ...
     - Data: | NaN | Python | ...
   - So, if Col 1 is NaN and Col 2 is NOT NaN (and not "교과목..."), it is a Unit.
   - We need to map columns based on the "단원명" header row positions.
     - Col 2: Unit Name
     - Col 3: Learning Goal
     - Col 4: Content
     - Col 5: Solutions
     - Col 6: Encoa Solution
     - Col 7: Data
     - Col 8: Hours
6. **Stop Condition**:
   - A new Integer in Col 0 starts a new Subject.
   - "합계 시간" in Col 1 ends the Subject.
