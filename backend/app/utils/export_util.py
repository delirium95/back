import io

import pandas as pd
from fastapi.responses import StreamingResponse


class ExportUtil:
    @staticmethod
    def dataframe_to_csv_response(df: pd.DataFrame, filename="data.csv"):
        buffer = io.StringIO()
        df.to_csv(buffer, index=False)
        buffer.seek(0)
        headers = {"Content-Disposition": f"attachment; filename={filename}"}
        return StreamingResponse(buffer, media_type="text/csv", headers=headers)
