from datetime import datetime
import os
from dotenv import load_dotenv
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.enums import ParseMode
from aiogram.utils.keyboard import InlineKeyboardBuilder, InlineKeyboardButton
from aiogram.client.default import DefaultBotProperties
from aiogram.filters.callback_data import CallbackData
from PIL import Image, ImageDraw, ImageFont
import random

load_dotenv()
TOKEN = os.getenv("TOKEN")
PHOTO_SAVE_PATH = os.getenv("PHOTO_SAVE_PATH")
CHANNEL_ID = os.getenv("CHANNEL_ID")
FILE_COLLECTION_PATH = os.getenv("FILE_COLLECTION_PATH")

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

class myCallback(CallbackData, prefix='mycb'):
    filename: str
    action: str  # добавим поле action для согласия/отказа


class ImageEditingBot:
    def __init__(self):
        # Регистрируем хэндлеры с привязкой к методам экземпляра
        dp.message.register(self.get_photo, F.photo)
        dp.message.register(self.get_text, F.text)
        dp.callback_query.register(self.process_callback, F.data.startswith("mycb:"))

    async def get_photo(self, message: Message):
        try:
            date_current = datetime.now().strftime("%Y-%m-%d_%H-%M")
            os.makedirs(PHOTO_SAVE_PATH, exist_ok=True)
            photo = message.photo[-1]
            file_info = await bot.get_file(photo.file_id)
            user_id = message.from_user.id
            filename = os.path.join(PHOTO_SAVE_PATH, f'{date_current}_{user_id}.jpg')
            await bot.download_file(file_info.file_path, destination=filename)
            await self._edit_photo(message, filename)
        except Exception as e:
            await message.reply(f"Ошибка при сохранении фото: {e}")

    async def _edit_photo(self, message, filename):
        image = Image.open(filename)
        draw = ImageDraw.Draw(image)
        font = ImageFont.truetype("Lobster.ttf", size=60)
        with open(FILE_COLLECTION_PATH, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            print(lines)
            caption = random.choice(lines).strip()
        bbox = draw.textbbox((0, 0),  caption, font=font)
        text_width, text_height = bbox[2]-bbox[0], bbox[3]-bbox[1]
        img_width, img_height = image.size
        x = (img_width-text_width) / 2
        y = img_height - text_height - 100
        draw.text((x, y), caption, fill="black", font=font)
        image.save(filename)
        await message.answer_photo(photo=FSInputFile(filename))
        await self._confirm(message, filename)

    async def _confirm(self, message: Message, filename):
        keyboard = InlineKeyboardBuilder()
        keyboard.row(
            InlineKeyboardButton(
                text='Согласен',
                callback_data=myCallback(filename=filename, action="agree").pack()
            ),
            InlineKeyboardButton(
                text='Не согласен',
                callback_data=myCallback(filename=filename, action="disagree").pack()
            )
        )
        await message.answer("Зарепостить фото в наш канал?", reply_markup=keyboard.as_markup())

    async def process_callback(self, callback: CallbackQuery):
        data = myCallback.unpack(callback.data)
        if data.action == "agree":
            await self._send_photo_to_channel(data.filename)
            await callback.message.answer("Спасибо! фото зарепостено на наш канал!")
        else:
            await callback.message.answer("Согласие не получено")
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.answer()

    async def _send_photo_to_channel(self, filename):
        photo = FSInputFile(filename)
        await bot.send_photo(chat_id=CHANNEL_ID, photo=photo)

    async def get_text(self, message: Message):
        await message.reply("Отправь мне фото быстро!!!")

    async def main(self):
        await dp.start_polling(bot)


if __name__ == '__main__':
    start_bot = ImageEditingBot()
    asyncio.run(start_bot.main())