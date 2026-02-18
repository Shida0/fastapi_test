from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
from shared import models  # импорт моделей для регистрации в metadata
from user import router as auth_router
from product import router as product_router
from order import router as order_router

app = FastAPI()

# CORS middleware должен быть самым первым
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # для разработки, для продакшена укажите конкретные домены
    allow_credentials=True,
    allow_methods=["*"],  # разрешаем все методы
    allow_headers=["*"],
)

# 1. Сначала подключаем API роутеры
app.include_router(auth_router, prefix="/api")
app.include_router(product_router, prefix="/api")
app.include_router(order_router, prefix="/api")

# 2. ПОСЛЕ всех API — монтируем статику
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":    
    uvicorn.run("main:app")