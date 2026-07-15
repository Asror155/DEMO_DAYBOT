import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

from faster_whisper import WhisperModel

# ==========================
# BOT TOKEN
# ==========================

TOKEN = "8927397551:AAHFhK35GjNuz7QHyGIrlSUSWgnmexUhgLg"

bot = Bot(token=TOKEN)
dp = Dispatcher()

print("Whisper modeli yuklanmoqda...")

model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

print("Model tayyor!")

# ==========================
# /start
# ==========================

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 Assalomu alaykum!\n\n"
        "🎤 Menga ovozli xabar yuboring.\n"
        "Men uni matnga aylantirib beraman."
    )

# ==========================
# Voice
# ==========================

@dp.message(F.voice)
async def voice_handler(message: Message):

    wait = await message.answer("⏳ Ovoz qayta ishlanmoqda...")

    file_name = f"voice_{message.from_user.id}.ogg"

    try:

        file = await bot.get_file(message.voice.file_id)

        await bot.download_file(
            file.file_path,
            destination=file_name
        )

        segments, info = model.transcribe(
            file_name,
            beam_size=5,
            vad_filter=True,
            language=None
        )

        text = ""

        for segment in segments:
            text += segment.text + " "

        text = text.strip()

        await wait.delete()

        if text == "":
            await message.answer("❌ Matn aniqlanmadi.")
        else:
            await message.answer(
                f"📝 Natija:\n\n{text}"
            )

    except Exception as e:
        await message.answer(f"❌ Xatolik:\n{e}")

    finally:
        if os.path.exists(file_name):
            os.remove(file_name)

# ==========================
# Audio (.mp3, .wav)
# ==========================

@dp.message(F.audio)
async def audio_handler(message: Message):

    wait = await message.answer("⏳ Audio qayta ishlanmoqda...")

    file = await bot.get_file(message.audio.file_id)

    file_name = message.audio.file_name

    await bot.download_file(
        file.file_path,
        destination=file_name
    )

    try:

        segments, info = model.transcribe(
            file_name,
            beam_size=5,
            vad_filter=True,
            language=None
        )

        text = ""

        for segment in segments:
            text += segment.text + " "

        text = text.strip()

        await wait.delete()

        if text == "":
            await message.answer("❌ Matn topilmadi.")
        else:
            await message.answer(
                f"📝 Natija:\n\n{text}"
            )

    except Exception as e:
        await message.answer(str(e))

    finally:
        if os.path.exists(file_name):
            os.remove(file_name)

# ==========================
# Boshqa xabarlar
# ==========================

@dp.message()
async def other(message: Message):
    await message.answer(
        "🎤 Menga ovozli xabar yuboring."
    )

# ==========================
# MAIN
# ==========================

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
