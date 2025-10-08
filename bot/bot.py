import asyncio
import aiohttp
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Получаем токен бота и URL API
BOT_TOKEN = os.getenv('BOT_TOKEN')
API_URL = os.getenv('API_URL', 'http://api:5000')

# Создаем экземпляры бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

async def make_api_request(endpoint: str, method: str = 'GET', data: dict = None):
    """Выполняет запрос к API"""
    try:
        async with aiohttp.ClientSession() as session:
            if method == 'GET':
                async with session.get(f"{API_URL}{endpoint}") as response:
                    return await response.json()
            elif method == 'POST':
                async with session.post(f"{API_URL}{endpoint}", json=data) as response:
                    return await response.json()
    except Exception as e:
        return {"error": f"API request failed: {str(e)}"}

@dp.message(Command("start"))
async def start_handler(message: Message):
    """Обработчик команды /start"""
    await message.answer(
        "🎯 Привет! Я бот для работы с API подбрасывания монетки.\n\n"
        "Доступные команды:\n"
        "/ping - проверить статус API\n"
        "/flip - подбросить монетку\n"
        "/echo <текст> - отправить текст в API\n"
        "/help - показать эту справку"
    )

@dp.message(Command("help"))
async def help_handler(message: Message):
    """Обработчик команды /help"""
    await message.answer(
        "📋 Справка по командам:\n\n"
        "/ping - проверяет доступность API и возвращает временную метку\n"
        "/flip - подбрасывает монетку (орел или решка)\n"
        "/echo <текст> - отправляет ваш текст в API и возвращает его обратно\n"
        "/help - показывает эту справку"
    )

@dp.message(Command("ping"))
async def ping_handler(message: Message):
    """Обработчик команды /ping"""
    result = await make_api_request('/ping')
    if 'error' in result:
        await message.answer(f"❌ Ошибка: {result['error']}")
    else:
        await message.answer(f"✅ API работает!\nВременная метка: {result.get('ts', 'N/A')}")

@dp.message(Command("flip"))
async def flip_handler(message: Message):
    """Обработчик команды /flip"""
    result = await make_api_request('/flip')
    if 'error' in result:
        await message.answer(f"❌ Ошибка: {result['error']}")
    else:
        coin_result = result.get('result', 'unknown')
        emoji = "🦅" if coin_result == 'heads' else "🪙"
        await message.answer(f"{emoji} Результат: {coin_result}")

@dp.message(Command("echo"))
async def echo_handler(message: Message):
    """Обработчик команды /echo"""
    # Получаем текст после команды /echo
    text = message.text[5:].strip()  # Убираем "/echo" и пробелы
    
    if not text:
        await message.answer("❌ Пожалуйста, укажите текст после команды /echo")
        return
    
    # Отправляем текст в API
    result = await make_api_request('/echo', method='POST', data={"text": text})
    
    if 'error' in result:
        await message.answer(f"❌ Ошибка: {result['error']}")
    else:
        await message.answer(f"📤 Отправлено в API: {result.get('text', text)}")

@dp.message()
async def unknown_handler(message: Message):
    """Обработчик неизвестных сообщений"""
    await message.answer(
        "❓ Неизвестная команда. Используйте /help для просмотра доступных команд."
    )

async def main():
    """Основная функция запуска бота"""
    print(f"🤖 Запуск бота с токеном: {BOT_TOKEN[:10]}...")
    print(f"🌐 API URL: {API_URL}")
    
    try:
        # Запускаем бота
        await dp.start_polling(bot)
    except Exception as e:
        print(f"❌ Ошибка запуска бота: {e}")
    finally:
        await bot.session.close()

if __name__ == '__main__':
    asyncio.run(main())

