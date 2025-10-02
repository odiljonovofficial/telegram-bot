from aiogram import Router
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart
from utils import load_data, get_user_lang, set_user_lang, set_last_category, get_last_category
import config

router = Router()

LANG_BUTTONS = ["🇺🇿 UZ", "🇷🇺 RU", "🇬🇧 ENG"]
BACK_BUTTON = "🔙 Orqaga"

def make_reply_kb(items, row_width=1, include_back=True):
    keyboard = []
    for i in range(0, len(items), row_width):
        row = [KeyboardButton(text=text) for text in items[i:i+row_width]]
        keyboard.append(row)
    if include_back:
        keyboard.append([KeyboardButton(text=BACK_BUTTON)])
    kb = ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
    return kb

@router.message(CommandStart())
async def cmd_start(message: Message):
    kb = make_reply_kb(LANG_BUTTONS, include_back=False)
    await message.answer("Assalomu alaykum! Tilni tanlang 👇", reply_markup=kb)

@router.message()
async def all_messages_handler(message: Message):
    text = (message.text or "").strip()
    user_id = message.from_user.id

    # 1) Language selection
    if text in LANG_BUTTONS:
        lang = text.split()[-1]
        set_user_lang(user_id, lang)
        data = load_data()
        if lang not in data or not data[lang]:
            await message.answer("Bu tilda ma'lumot mavjud emas.")
            return
        categories = list(data[lang].keys())
        kb = make_reply_kb(categories)
        await message.answer("Kategoriyani tanlang 👇", reply_markup=kb)
        return

    # 2) Back button
    if text == BACK_BUTTON:
        last_cat = get_last_category(user_id)
        lang = get_user_lang(user_id)
        data = load_data()
        if last_cat and lang in data and last_cat in data[lang]:
            rests = data[lang][last_cat]
            kb = make_reply_kb([r["name"] for r in rests])
            await message.answer(f"{last_cat} — joylar:", reply_markup=kb)
            return
        kb = make_reply_kb(LANG_BUTTONS, include_back=False)
        await message.answer("Tilni tanlang 👇", reply_markup=kb)
        return

    # 3) Category chosen
    lang = get_user_lang(user_id)
    data = load_data()
    if lang in data:
        categories = list(data[lang].keys())
        if text in categories:
            rests = data[lang].get(text, [])
            if not rests:
                await message.answer("Bu kategoriya bo'yicha joylar yo'q.")
                return
            set_last_category(user_id, text)
            kb = make_reply_kb([r["name"] for r in rests])
            await message.answer(f"{text} — tanlang:", reply_markup=kb)
            return

        # 4) Restaurant chosen
        for cat, rests in data[lang].items():
            for rest in rests:
                if rest.get("name") == text:
                    name = rest.get("name","")
                    desc = rest.get("desc","")
                    time = rest.get("time","")
                    address = rest.get("address","")
                    lat = rest.get("lat")
                    lon = rest.get("lon")
                    bot_link = getattr(config, "BOT_USERNAME", "@bilagonrobot")

                    text_msg = (
                        f"🏛 {name}\n\n"
                        f"{desc}\n\n"
                        f"🕒 Ish vaqti: {time}\n"
                        f"📍 Manzil: {address}\n\n"
                        f"🔗 Bot: {bot_link}"
                    )
                    await message.answer(text_msg)
                    try:
                        if lat is not None and lon is not None:
                            await message.answer_location(latitude=float(lat), longitude=float(lon))
                    except:
                        pass
                    last_cat = get_last_category(user_id)
                    if last_cat:
                        kb = make_reply_kb([r["name"] for r in data[lang].get(last_cat, [])])
                        await message.answer("Orqaga qaytish uchun tanlang:", reply_markup=kb)
                    else:
                        kb = make_reply_kb(list(data[lang].keys()))
                        await message.answer("Kategoriyani tanlang:", reply_markup=kb)
                    return

    await message.answer("Iltimos menyudan tanlang yoki /start bosib tilni qayta tanlang.")
