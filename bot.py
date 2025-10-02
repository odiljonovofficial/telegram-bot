from aiogram import Router, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart
from utils import load_data, set_user_lang, get_user_lang, set_last_category, get_last_category
import config

router = Router()  # ⬅ nomni dp o'rniga router qildik, shunda import ishlaydi

LANG_BUTTONS = {"🇺🇿 UZ": "UZ", "🇷🇺 RU": "RU", "🇬🇧 ENG": "ENG"}
BACK_BUTTON = "🔙 Orqaga"

def make_reply_kb(items, row_width=1, include_back=True):
    keyboard = []
    for i in range(0, len(items), row_width):
        row = [KeyboardButton(text=text) for text in items[i:i+row_width]]
        keyboard.append(row)
    if include_back:
        keyboard.append([KeyboardButton(text=BACK_BUTTON)])
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

@router.message(CommandStart())
async def cmd_start(message: types.Message):
    kb = make_reply_kb(list(LANG_BUTTONS.keys()), include_back=False)
    await message.answer("Tilni tanlang 👇", reply_markup=kb)

@router.message()
async def handle_message(message: types.Message):
    text = (message.text or "").strip()
    user_id = message.from_user.id

    # 1) Til tanlash
    if text in LANG_BUTTONS:
        lang = LANG_BUTTONS[text]
        set_user_lang(user_id, lang)
        data = load_data()
        categories = list(data.get(lang, {}).keys())
        kb = make_reply_kb(categories)
        await message.answer("Kategoriya tanlang 👇", reply_markup=kb)
        return

    # 2) Orqaga tugmasi
    if text == BACK_BUTTON:
        last_cat = get_last_category(user_id)
        lang = get_user_lang(user_id)
        data = load_data()

        if last_cat:
            categories = list(data.get(lang, {}).keys())
            kb = make_reply_kb(categories)
            await message.answer("Kategoriya tanlang 👇", reply_markup=kb)
            set_last_category(user_id, None)
            return
        else:
            kb = make_reply_kb(list(LANG_BUTTONS.keys()), include_back=False)
            await message.answer("Tilni tanlang 👇", reply_markup=kb)
            return

    # 3) Kategoriya tanlash
    lang = get_user_lang(user_id)
    data = load_data()
    categories = list(data.get(lang, {}).keys())

    if text in categories:
        set_last_category(user_id, text)
        rests = data[lang][text]
        kb = make_reply_kb([r["name"] for r in rests])
        await message.answer(f"{text} ro'yxati 👇", reply_markup=kb)
        return

    # 4) Restoran tanlash
    last_cat = get_last_category(user_id)
    if last_cat and lang in data:
        for rest in data[lang].get(last_cat, []):
            if rest["name"] == text:
                await message.answer(f"🏛 {rest['name']}\n\n{rest['desc']}")
                await message.answer(f"🕒 {rest['time']}")
                await message.answer(f"📍 {rest['address']}")
                if rest.get("lat") and rest.get("lon"):
                    await message.answer_location(latitude=rest["lat"], longitude=rest["lon"])
                await message.answer(f"🔗 Bizning bot: {config.BOT_USERNAME}")

                kb = make_reply_kb([r["name"] for r in data[lang][last_cat]])
                await message.answer("Orqaga qaytish uchun tanlang 👇", reply_markup=kb)
                return

    await message.answer("Iltimos menyudan tanlang yoki /start bosing.")
