from aiogram import Router
from aiogram.types import Message
from utils import load_data, save_data
import config

router = Router()

@router.message()
async def admin_handler(message: Message):
    if message.from_user.id != config.ADMIN_ID:
        return

    if message.text.startswith("/add_rest"):
        try:
            # Misol: /add_rest UZ "Fast Food" "McDonald’s Andijon" "Mashhur menyu" "08:00-23:00" "Andijon, Shoh ko‘chasi 14" 40.784 72.365
            parts = message.text.split('"')
            args = message.text.split()
            lang = args[1]
            category = args[2]
            name = parts[1]
            desc = parts[3]
            time = parts[5]
            address = parts[7]
            lat = float(args[-2])
            lon = float(args[-1])

            data = load_data()
            new_rest = {
                "name": name,
                "desc": desc,
                "time": time,
                "address": address,
                "lat": lat,
                "lon": lon
            }
            if lang not in data:
                data[lang] = {}
            if category not in data[lang]:
                data[lang][category] = []
            data[lang][category].append(new_rest)

            save_data(data)
            await message.answer(f"✅ Restoran qo‘shildi: {name}")
        except Exception as e:
            await message.answer(f"❌ Xatolik: {e}")
