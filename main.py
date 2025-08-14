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
    date_folder = datetime.now().strftime("%Y-%m-%d")
    global save_path
    save_path = os.path.join(save_path, date_folder)
    os.makedirs(save_path, exist_ok=True)
    photo = message.photo[-1]
    file_info = await bot.get_file(photo.file_id)
    file_data = await bot.download_file(file_info.file_path)
    filename = os.path.join(save_path, f'photo_{photo.file_unique_id}.jpg')
    with open(filename, 'wb') as f:
        f.write(file_data.read())

    await message.reply(f'Фото сохранено как {filename}')

@dp.message(F.text)
async def get_text(message: Message):
    await message.reply("Отправь мне фото быстро!!!")

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())