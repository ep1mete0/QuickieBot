from fastapi import APIRouter
from db import get_db_connection

router = APIRouter(prefix="/api/sql", tags=["SQL"])

@router.get("/")
async def get_users(sql: str):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(sql)
        result = cursor.fetchall()

        print("SQL: ", result)

        cursor.close()
        conn.close()

        return {"status": "ok", "result": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}
