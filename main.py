from datetime import datetime
import os
from dotenv import load_dotenv
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

load_dotenv()
TOKEN = os.getenv("TOKEN")
save_path = os.getenv("PHOTO_SAVE_PATH")

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

@dp.message(F.photo)
async def get_photo(message: Message):
    try:
        date_current = datetime.now().strftime("%Y-%m-%d_%H-%M")
        os.makedirs(save_path, exist_ok=True)
        photo = message.photo[-1]
        file_info = await bot.get_file(photo.file_id)
        user_id = message.from_user.id
        filename = os.path.join(save_path, f'{date_current}_{user_id}.jpg')
        await bot.download_file(file_info.file_path, destination=filename)
        await message.reply(f'Фото сохранено как {filename}')
    except Exception as e:
        await message.reply(f"Ошибка при сохранении фото: {e}")

@dp.message(F.text)
async def get_text(message: Message):
    await message.reply("Отправь мне фото быстро!!!")

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())