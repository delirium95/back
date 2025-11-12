import json

import pandas as pd

data = [
    # {
    #     "quiz_title": "Math123 bal Quiz",
    #     "quiz_description": "Basic math",
    #     "company_id": "64417394-2aea-4def-b15e-8e77dccfc1c9",
    #     "questions": json.dumps([
    #         {
    #             "title": "What is 2+2?",
    #             "answers": [
    #                 {"title": "4", "is_correct": True},
    #                 {"title": "5", "is_correct": False}
    #             ]
    #         },
    #         {
    #             "title": "What is 3*3?",
    #             "answers": [
    #                 {"title": "9", "is_correct": True},
    #                 {"title": "6", "is_correct": False}
    #             ]
    #         }
    #     ])
    # },
    # {
    #     "quiz_title": "Science123 bal Quiz",
    #     "quiz_description": "Basic science",
    #     "company_id": "64417394-2aea-4def-b15e-8e77dccfc1c9",
    #     "questions": json.dumps([
    #         {
    #             "title": "Water formula?",
    #             "answers": [
    #                 {"title": "H2O", "is_correct": True},
    #                 {"title": "CO2", "is_correct": False}
    #             ]
    #         }
    #     ])
    # }
    {
        "quiz_id": "7cf54347-43cd-4141-9023-c8776b4adaa4",
        "quiz_title": "Math9999 bal Quiz",
        "quiz_description": "Basic math",
        "questions": json.dumps([
            {
                "title": "What is 221+211?",
                "answers": [
                    {"title": "114", "is_correct": True},
                    {"title": "522", "is_correct": False}
                ]
            }
        ]),
        "company_id": "64417394-2aea-4def-b15e-8e77dccfc1c9"
    }
]

# Створюємо DataFrame
df = pd.DataFrame(data)

# Зберігаємо у файл Excel
df.to_excel("quiz_import.json_excel.xlsx", index=False)
print("Файл quiz_import.json_excel.xlsx створено!")
print(df)