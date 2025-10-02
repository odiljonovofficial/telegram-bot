# utils.py
import json, os

DATA_FILE = "data.json"
USER_STATE_FILE = "user_state.json"  # optional, agar xohlasangiz saqlash uchun

# data.json ni o'qish
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# foydalanuvchi til va oxirgi kategoriya vaqtinchalik xotirada
_user_lang = {}
_last_category = {}

def set_user_lang(user_id, lang):
    _user_lang[user_id] = lang

def get_user_lang(user_id):
    return _user_lang.get(user_id, "UZ")

def set_last_category(user_id, category):
    _last_category[user_id] = category

def get_last_category(user_id):
    return _last_category.get(user_id)
