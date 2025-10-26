from fastapi import FastAPI, HTTPException
from app.models import PerevalData, SubmitResponse
from app.database import DatabaseManager
import uvicorn

app = FastAPI(
    title="Pereval API",
    description="API для добавления данных о перевалах",
    version="1.0.0"
)

# Инициализируем менеджер базы данных
db_manager = DatabaseManager()


@app.post("/submitData", response_model=SubmitResponse)
async def submit_data(pereval_data: PerevalData):
    """
    Добавляет информацию о новом перевале
    """
    try:
        # Преобразуем Pydantic модель в словарь
        data_dict = pereval_data.dict()

        # Валидируем данные
        if not db_manager.validate_data(data_dict):
            return SubmitResponse(
                status=400,
                message="Недостаточно обязательных полей",
                id=None
            )

        # Добавляем данные в БД
        result = db_manager.add_pereval(data_dict)

        return SubmitResponse(
            status=result['status'],
            message=result['message'],
            id=result['id']
        )

    except Exception as e:
        return SubmitResponse(
            status=500,
            message=f"Ошибка при обработке запроса: {str(e)}",
            id=None
        )


@app.get("/")
async def root():
    return {"message": "Pereval API работает"}


@app.get("/health")
async def health_check():
    """Проверка здоровья приложения"""
    try:
        # Проверяем подключение к БД
        conn = db_manager.get_connection()
        conn.close()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
