import json
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from config import ADMIN_ID

router = Router()

# JSONni o‘qish va yozish
def load_data():
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# FSM uchun state’lar
class AddRest(StatesGroup):
    lang = State()
    category = State()
    name = State()
    desc = State()
    time = State()
    address = State()
    location = State()

class EditRest(StatesGroup):
    lang = State()
    category = State()
    name = State()
    field = State()
    value = State()

class DeleteRest(StatesGroup):
    lang = State()
    category = State()
    name = State()


# ✅ Qo‘shish
@router.message(Command("add"))
async def add_rest(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return await message.answer("❌ Siz admin emassiz!")
    await message.answer("Tilni tanlang: (UZ / RU / ENG)")
    await state.set_state(AddRest.lang)

@router.message(F.text, AddRest.lang)
async def get_lang(message: types.Message, state: FSMContext):
    await state.update_data(lang=message.text.strip())
    await message.answer("Kategoriya nomini yuboring:")
    await state.set_state(AddRest.category)

@router.message(F.text, AddRest.category)
async def get_category(message: types.Message, state: FSMContext):
    await state.update_data(category=message.text.strip())
    await message.answer("Restoran nomini yuboring:")
    await state.set_state(AddRest.name)

@router.message(F.text, AddRest.name)
async def get_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await message.answer("Qisqacha tavsif yuboring:")
    await state.set_state(AddRest.desc)

@router.message(F.text, AddRest.desc)
async def get_desc(message: types.Message, state: FSMContext):
    await state.update_data(desc=message.text.strip())
    await message.answer("Ish vaqtini yuboring:")
    await state.set_state(AddRest.time)

@router.message(F.text, AddRest.time)
async def get_time(message: types.Message, state: FSMContext):
    await state.update_data(time=message.text.strip())
    await message.answer("Manzilni yuboring:")
    await state.set_state(AddRest.address)

@router.message(F.text, AddRest.address)
async def get_address(message: types.Message, state: FSMContext):
    await state.update_data(address=message.text.strip())
    await message.answer("Lokatsiya yuboring 📍")
    await state.set_state(AddRest.location)

@router.message(F.location, AddRest.location)
async def get_location(message: types.Message, state: FSMContext):
    data = await state.get_data()
    new_item = {
        "name": data["name"],
        "desc": data["desc"],
        "time": data["time"],
        "address": data["address"],
        "lat": message.location.latitude,
        "lon": message.location.longitude
    }

    db = load_data()
    lang = data["lang"]
    cat = data["category"]

    if lang not in db:
        db[lang] = {}
    if cat not in db[lang]:
        db[lang][cat] = []
    db[lang][cat].append(new_item)

    save_data(db)
    await message.answer("✅ Restoran muvaffaqiyatli qo‘shildi!")
    await state.clear()


# ✅ Tahrirlash
@router.message(Command("edit"))
async def edit_rest(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return await message.answer("❌ Siz admin emassiz!")
    await message.answer("Tilni tanlang: (UZ / RU / ENG)")
    await state.set_state(EditRest.lang)

@router.message(F.text, EditRest.lang)
async def edit_lang(message: types.Message, state: FSMContext):
    await state.update_data(lang=message.text.strip())
    await message.answer("Kategoriya nomini yuboring:")
    await state.set_state(EditRest.category)

@router.message(F.text, EditRest.category)
async def edit_category(message: types.Message, state: FSMContext):
    await state.update_data(category=message.text.strip())
    await message.answer("Restoran nomini yuboring:")
    await state.set_state(EditRest.name)

@router.message(F.text, EditRest.name)
async def edit_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await message.answer("Qaysi maydonni o‘zgartirmoqchisiz? (name, desc, time, address)")
    await state.set_state(EditRest.field)

@router.message(F.text, EditRest.field)
async def edit_field(message: types.Message, state: FSMContext):
    await state.update_data(field=message.text.strip())
    await message.answer("Yangi qiymatni yuboring:")
    await state.set_state(EditRest.value)

@router.message(F.text, EditRest.value)
async def edit_value(message: types.Message, state: FSMContext):
    data = await state.get_data()
    db = load_data()

    lang, cat, name, field, value = data["lang"], data["category"], data["name"], data["field"], message.text.strip()

    if lang in db and cat in db[lang]:
        for rest in db[lang][cat]:
            if rest["name"] == name:
                rest[field] = value
                save_data(db)
                await message.answer("✅ Ma’lumot yangilandi!")
                await state.clear()
                return
    await message.answer("❌ Restoran topilmadi")
    await state.clear()


# ✅ O‘chirish
@router.message(Command("delete"))
async def delete_rest(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return await message.answer("❌ Siz admin emassiz!")
    await message.answer("Tilni tanlang: (UZ / RU / ENG)")
    await state.set_state(DeleteRest.lang)

@router.message(F.text, DeleteRest.lang)
async def delete_lang(message: types.Message, state: FSMContext):
    await state.update_data(lang=message.text.strip())
    await message.answer("Kategoriya nomini yuboring:")
    await state.set_state(DeleteRest.category)

@router.message(F.text, DeleteRest.category)
async def delete_category(message: types.Message, state: FSMContext):
    await state.update_data(category=message.text.strip())
    await message.answer("Restoran nomini yuboring:")
    await state.set_state(DeleteRest.name)

@router.message(F.text, DeleteRest.name)
async def delete_name(message: types.Message, state: FSMContext):
    data = await state.get_data()
    db = load_data()
    lang, cat, name = data["lang"], data["category"], message.text.strip()

    if lang in db and cat in db[lang]:
        for rest in db[lang][cat]:
            if rest["name"] == name:
                db[lang][cat].remove(rest)
                save_data(db)
                await message.answer("🗑 Restoran muvaffaqiyatli o‘chirildi!")
                await state.clear()
                return
    await message.answer("❌ Restoran topilmadi")
    await state.clear()
