import io
import json
import uuid
from unittest.mock import AsyncMock

import pandas as pd
import pytest

from app.services import ImportService


@pytest.mark.asyncio
async def test_process_file_creates_quizzes():
    data = [
        {
            "quiz_title": "Math Lab Quiz",
            "quiz_description": "Basic math",
            "company_id": str(uuid.uuid4()),
            "questions": json.dumps(
                [
                    {
                        "title": "What is 2+2?",
                        "answers": [
                            {"title": "4", "is_correct": True},
                            {"title": "5", "is_correct": False},
                        ],
                    }
                ]
            ),
        }
    ]
    df = pd.DataFrame(data)
    excel_buffer = io.BytesIO()
    df.to_excel(excel_buffer, index=False)
    excel_buffer.seek(0)
    quiz_service = AsyncMock()
    company_service = AsyncMock()
    user_id = uuid.uuid4()

    company_service.get_company.return_value = {"id": data[0]["company_id"]}

    quiz_service.create_quiz.return_value = {
        "id": str(uuid.uuid4()),
        "title": data[0]["quiz_title"],
    }

    import_service = ImportService(uow=None)

    created = await import_service.process_file(
        file=type("UploadFile", (), {"file": excel_buffer})(),
        quiz_service=quiz_service,
        user_id=user_id,
        company_service=company_service,
    )

    assert len(created) == 1
    assert created[0].title == "Math Lab Quiz"
    quiz_service.create_quiz.assert_called_once()
    company_service.get_company.assert_called_once()
