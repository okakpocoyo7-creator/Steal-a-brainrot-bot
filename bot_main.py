import asyncio
from aiohttp import web
import html
import math
import os
import sqlite3
import time
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

# === НАСТРОЙКИ ===
BOT_TOKEN = "8582298492:AAHgWDakTs3Z2mxAxhwe4Fq-2iBLvaSKWYI"
ADMIN_USERNAME = "true_Ad0m"  # Твой юзернейм администратора
ITEMS_PER_PAGE = 3             # По 3 штуки на страницу
SPAM_COOLDOWN = 600            # Кулдаун 10 минут (10 * 60 сек)

# Список гарантов
GARANTS = [
    {"role": "👑 Главный гарант (Создатель)", "username": "true_Ad0m"},
    {"role": "🛡 Доверенный гарант №1", "username": ""}, 
    {"role": "🛡 Доверенный гарант №2", "username": ""}  
]

bot = Bot(token="9131611187:AAFuZaN9HFWTE92JprejEOdsLE3XlAlhkLE")
dp = Dispatcher()

# === СПИСКИ ДАННЫХ (ОБНОВЛЕННЫЕ С LOS CHICLETEIRAS) ===
BRAINROTS = [
    "1x1x1x1", "25", "67", "Anpali Babel", "Antonio", "Arcadopus", "Arcadragon",
    "Avocadini Antilopini", "Avocadini Guffo", "Bacuru and Egguru",
    "Ballerina Peppermintina", "Bambini Crostini", "Bananita Dolphinita",
    "Bandito Bobritto", "Bisonte Giuppitere", "Bombardini Tortinii",
    "Bombardiro Vaccariro", "Boneca Ambalabu", "Brr Brr Patapim",
    "Brr es Teh Patipum", "Brri Brri Bicus Dicus Bombicus",
    "Bulbito Bandito Traktorito", "Burguro and Fryuro", "Burrito Bandito",
    "Cacto Hipopotamo", "Capi Taco", "Capitano Moby", "Cappuccino Assassino",
    "Cash or Card", "Celestial Pegasus", "Celularcini Viciosini",
    "Centrucci Nuclucci", "Chachechi", "Chicleteira Bicicleteira",
    "Chicleteira Noelteira", "Chicleteirina Bicicleteirina", "Chimnino",
    "Chipso and Queso", "Cigno Fulgoro", "Clickerino Crabo", "Coco and Mango",
    "Coffin Tung Tung Tung Sahur", "Cooki and Milki", "Corn Corn Corn Sahur",
    "Cuadramat and Pakrahmatmamat", "Cupcake Koala", "Doi Doi Do",
    "Donkeyturbo Express", "Dragon Aquanini", "Dragon Cannelloni",
    "Dug dug dug", "Esok Sekolah", "Extinct Matteo", "fang fang dracula",
    "Festive 67", "Fishino Clownino", "Flancito", "Flipa Sandala", "Fluriflura",
    "Foxini Lanternini", "Fragola La La La", "Fragrama and Chocrama",
    "Frogo Elfo", "Futbolini Skatini", "Gangster Footera",
    "Garama and Madundung", "Gattito Tacoto", "Giftini Spyderini",
    "Ginger Gerat", "Gobblino Uniciclino", "Graipuss Medussi", "Granny",
    "Guerriro Digitale", "Headless Horseman", "Holy Arepa",
    "Hydra Dragon Cannelloni", "Jelly Moby", "Job Job Job Sahur",
    "John Doe", "John Pork", "Ketchuru and Musturu", "Ketupat Kepat",
    "La Anniversary Grande", "La Casa Boo", "La Cucaracha",
    "La Extinct Grande", "La Food Combinasion", "La Ginger Sekolah",
    "La Grande Combinasion", "La Karkerkar Combinasion",
    "La Romantic Grande", "La Secret Combinasion", "La Spooky Grande",
    "La Supreme Combinasion", "La Taco Combinasion",
    "La Vacca Prese Presente", "La Vacca Saturno Saturnita",
    "Las Capuchinas", "Las Sis", "Las Tralaleritas",
    "Las Vaquitas Saturnitas", "Lavadorito Spinito", "Lazy Ducky",
    "Leruleruleru", "Lirilì Larilà", "Los Bros", "Los Candies",
    "Los Chicleteiras", "Los Combinasionas", "Los Cupids", "Los Hackers",
    "Los Hotspotsitos", "Los Mi Gatitos", "Los Mobilis", "Los Nooo My Hotspotsitos",
    "Los Planitos", "Los Primos", "Los Puggies", "Los Sekolahs",
    "Los Spaghettis", "Los Spyderinis", "Los Sweethearts", "Los Tipi Tacos",
    "Los Tralaleritas", "Los Trios", "Los Tungtungtungcitos",
    "Love Love Bear", "Mariachi Corazoni", "Mastodontico Telepiedone",
    "Meowl", "Mieteteira Bicicleteira", "Money Money Man",
    "Money Money Puggy", "Noo La Polizia", "Noobini Pizzanini",
    "Noobini Santanini", "Nooo My Hotspot", "Nuclearo Dinossauro",
    "Odin Din Din Dun", "Orcaledon", "Orcalero Orcala", "Orcalita Orcala",
    "Pakrahmatmamat", "Pancake and Syrup", "Perochello Lemonchello",
    "Piccione Macchina", "Pinealotto Fruttarino", "Pipi Avocado",
    "Pipi Corni", "Pipi Kiwi", "Pirulitoita Bicicleteira",
    "Pizza and Runch", "Popcuru and Fizzuru", "Pot Hotspot", "Quackini Snackini",
    "Quesadilla Crocodila", "Raccooni Jandelini", "Rhino Toasterino",
    "Rosey and Teddy", "Rubrikiko", "Salamino Penguino", "Sammyni Fattini",
    "Santteo", "Sigma Girl", "Signore Carapace", "Smurf Cat",
    "Spaghetti Tualetti", "Spooky and Pumpky", "Spyder Elephant",
    "Stoppo Luminino", "Strawberry Elephant", "Svinina Bombardino",
    "Swag Soda", "Ta Ta Ta Ta Sahur", "Tacorita Bicicleta", "Talpa Di Fero",
    "Tang Tang Keletang", "Tartaragno", "Tik tak sahur", "Tictac Sahur", "Tim Cheese",
    "Tipi Topi Taco", "Tirilikalikа Tirilikalako", "To to to Sahur",
    "Torrtuginni Dragonfrutini", "Tractoro Dinosauro", "Tralaledon",
    "Trenostruzzo Turbo 4000", "Tric Trac Baraboom", "Trippi Troppi",
    "Trulimero Trulicina", "Tung Tung Tung Sahur", "Unclito Samito",
    "Urubini Flamenguini", "Ventoliero Pavonero", "Vulturino Skeletono",
    "W or L", "Wheelchair Granny", "Wombo Rollo", "Админский Лаки Блок",
    "Лос Лаки Блокс", "Новогодний Лаки Блок", "Секретный Лаки Блок"
]

BUFFS = [
    "⚪ Обычная", "🟡 Золотая", "💎 Алмазная", "🌈 Радужная",
    "🩸 Кровавая", "🍬 Конфетная", "🌋 Лавовая", "🌌 Галактическая",
    "☯️ Инь Янь", "☢️ Радиоактивная", "🔮 Проклятая", "👑 Божественная",
    "🤖 Кибер", "👻 Фантомная", "💠 Кристальная", "🌑 Затмение"
]

MUTATIONS = [
    "😴 Sleepy", "🌧 Rain", "❄️ Snow", "🦈 Shark",
    "☄️ Starfall / Cometstruck", "🛸 UFO", "🌮 Taco", "🎉 10B / 1 Year",
    "💣 Bombardiro", "🌌 Galactic", "🫧 Bubblegum", "🕷 Sammyni Spyderini",
    "🎩 Matteo Hat", "🪩 Disco / Concert", "👾 Glitched", "🦀 Crab Claw",
    "🧟 Zombie", "😇 Halo", "🍔 Burger / :3", "🔥 Fire / Solar Flare",
    "🐱 Nyan", "🎆 Fireworks", "⚡ Lightning", "🇧🇷 Brazil",
    "👵 Granny", "🦉 Meowl", "🍓 Strawberry"
]

RU_ALIASES = {
    "гарама": "garama and madundung",
    "вентилеро": "ventoliero pavonero",
    "лаки блок": "лаки блок",
    "лаки": "лаки блок",
    "дракон": "dragon",
    "кошка": "meowl",
    "бабушка": "granny",
    "антонио": "antonio",
    "пицца": "pizza and runch",
    "чицлетеирас": "los chicleteiras",
    "чицлетеира": "los chicleteiras"
}


# === БАЗА ДАННЫХ ===
def init_db():
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bot_users (
            user_id INTEGER PRIMARY KEY,
            username TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            brainrot TEXT,
            mutations TEXT,
            buff TEXT,
            comment TEXT,
            created_at REAL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS win_trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            photo_id TEXT,
            wins INTEGER DEFAULT 0,
            loses INTEGER DEFAULT 0,
            created_at REAL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_votes (
            user_id INTEGER,
            trade_id INTEGER,
            vote_type TEXT,
            PRIMARY KEY (user_id, trade_id)
        )
    """)
    conn.commit()
    conn.close()


def register_user(user_id: int, username: str):
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO bot_users (user_id, username) VALUES (?, ?)", (user_id, username))
    conn.commit()
    conn.close()


def get_last_ad_time(user_id: int):
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT MAX(created_at) FROM ads WHERE user_id = ?", (user_id,))
    res = cur.fetchone()
    conn.close()
    return res[0] if res and res[0] else 0


def check_duplicate_ad(user_id: int, brainrot: str, mutations: str, buff: str):
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute(
        "SELECT id FROM ads WHERE user_id = ? AND brainrot = ? AND mutations = ? AND buff = ?",
        (user_id, brainrot, mutations, buff)
    )
    row = cur.fetchone()
    conn.close()
    return row is not None


def add_ad(user_id: int, username: str, brainrot: str, mutations: str, buff: str, comment: str):
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO ads (user_id, username, brainrot, mutations, buff, comment, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (user_id, username, brainrot, mutations, buff, comment, time.time()),
    )
    conn.commit()
    conn.close()


def get_ads(search_query: str = ""):
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT id, user_id, username, brainrot, mutations, buff, comment FROM ads ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()

    if search_query:
        q = search_query.lower()
        filtered = []
        for row in rows:
            full_text = f"{row[3]} {row[4]} {row[5]} {row[6]}".lower()
            if q in full_text:
                filtered.append(row)
        return filtered
    return rows


def get_user_ads(user_id: int):
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT id, user_id, username, brainrot, mutations, buff, comment FROM ads WHERE user_id = ? ORDER BY id DESC", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows


def get_ad_by_id(ad_id: int):
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT id, user_id, username, brainrot, mutations, buff, comment FROM ads WHERE id = ?", (ad_id,))
    row = cur.fetchone()
    conn.close()
    return row


def delete_ad(ad_id: int):
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM ads WHERE id = ?", (ad_id,))
    conn.commit()
    conn.close()


def get_win_trade_by_id(trade_id: int):
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT id, user_id, username, photo_id, wins, loses FROM win_trades WHERE id = ?", (trade_id,))
    row = cur.fetchone()
    conn.close()
    return row


def delete_win_trade(trade_id: int):
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM win_trades WHERE id = ?", (trade_id,))
    cur.execute("DELETE FROM user_votes WHERE trade_id = ?", (trade_id,))
    conn.commit()
    conn.close()


# === СОСТОЯНИЯ ===
class AdStates(StatesGroup):
    choosing_brainrot = State()
    searching_brainrot = State()
    choosing_mutations = State()
    choosing_buff = State()
    entering_comment = State()
    waiting_for_catalog_search = State()
    
    offer_choosing_br = State()
    offer_searching_br = State()
    offer_choosing_mut = State()
    offer_choosing_buff = State()

    waiting_for_winlose_photo = State()
    waiting_for_ad_delete_reason = State()
    waiting_for_trade_delete_reason = State()
    waiting_for_broadcast_text = State()
    waiting_for_support_message = State()


# === КРАСИВЫЕ КЛАВИАТУРЫ ГЛАВНОГО МЕНЮ ===
def get_main_menu(is_admin: bool = False):
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📢 Выставить объявление", callback_data="create_ad"),
        InlineKeyboardButton(text="📋 Каталог", callback_data="catalog_0")
    )
    builder.row(
        InlineKeyboardButton(text="📦 Мои объявления", callback_data="my_ads_0"),
        InlineKeyboardButton(text="⚖️ Вин или Луз", callback_data="winlose_menu")
    )
    builder.row(
        InlineKeyboardButton(text="🛡 Гаранты", callback_data="garants_menu"),
        InlineKeyboardButton(text="🏆 Топ игроков", callback_data="top_players")
    )
    builder.row(
        InlineKeyboardButton(text="👤 Мой профиль", callback_data="my_profile"),
        InlineKeyboardButton(text="🛠 Техподдержка", url="https://t.me/Stealabrainrottsupport_bot")
    )
    builder.row(
        InlineKeyboardButton(text="📰 Новости ТГ", url="https://t.me/stealabrainrottradesnews")
    )
    if is_admin:
        builder.row(
            InlineKeyboardButton(text="⚙️ Статистика (/stats)", callback_data="admin_stats"),
            InlineKeyboardButton(text="📢 Рассылка", callback_data="admin_broadcast")
        )
    return builder.as_markup()


def get_winlose_menu():
    builder = InlineKeyboardBuilder()
    builder.button(text="📤 Выставить трейд", callback_data="winlose_post")
    builder.button(text="👀 Смотреть трейды", callback_data="winlose_list_0")
    builder.button(text="↩️ В главное меню", callback_data="main_menu")
    builder.adjust(1)
    return builder.as_markup()


def get_winlose_vote_keyboard(trade_id: int, wins: int, loses: int, is_admin: bool = False):
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=f"🟢 Вин ({wins})", callback_data=f"vote_win_{trade_id}"),
        InlineKeyboardButton(text=f"🔴 Луз ({loses})", callback_data=f"vote_lose_{trade_id}")
    )
    if is_admin:
        builder.row(InlineKeyboardButton(text="🗑 Удалить трейд (Админ)", callback_data=f"admin_del_trade_{trade_id}"))
    return builder.as_markup()


def filter_brainrots(query: str):
    if not query:
        return BRAINROTS
    q = query.lower().strip()
    matched_keyword = RU_ALIASES.get(q, q)
    filtered = []
    for b in BRAINROTS:
        if q in b.lower() or matched_keyword in b.lower():
            filtered.append(b)
    return filtered


def get_brainrot_select_kb(page: int = 0, search_query: str = "", is_offer: bool = False):
    items = filter_brainrots(search_query)
    total_items = len(items)
    total_pages = max(1, math.ceil(total_items / ITEMS_PER_PAGE))
    page = max(0, min(page, total_pages - 1))

    page_items = items[page * ITEMS_PER_PAGE : (page + 1) * ITEMS_PER_PAGE]
    builder = InlineKeyboardBuilder()

    prefix = "off_sel_br_" if is_offer else "sel_br_"
    for b in page_items:
        real_idx = BRAINROTS.index(b)
        builder.row(InlineKeyboardButton(text=f"🧠 {b}", callback_data=f"{prefix}{real_idx}"))

    prev_p = page - 1 if page > 0 else total_pages - 1
    next_p = page + 1 if page < total_pages - 1 else 0

    page_cb = "off_br_page_" if is_offer else "br_page_"
    builder.row(
        InlineKeyboardButton(text="◀️", callback_data=f"{page_cb}{prev_p}"),
        InlineKeyboardButton(text=f"📄 {page + 1} / {total_pages}", callback_data="ignore"),
        InlineKeyboardButton(text="▶️", callback_data=f"{page_cb}{next_p}"),
    )

    search_cb = "off_search_br" if is_offer else "search_br"
    search_text = f"🔍 Поиск: {search_query}" if search_query else "🔍 Поиск по названию"
    builder.row(InlineKeyboardButton(text=search_text, callback_data=search_cb))

    if search_query:
        reset_cb = "off_reset_br_search" if is_offer else "reset_br_search"
        builder.row(InlineKeyboardButton(text="❌ Сбросить поиск", callback_data=reset_cb))

    cancel_cb = "main_menu" if not is_offer else "cancel_offer"
    builder.row(InlineKeyboardButton(text="↩️ Отмена", callback_data=cancel_cb))
    return builder.as_markup()


def get_mutation_select_kb(page: int = 0, selected_indices: list = None, is_offer: bool = False):
    if selected_indices is None:
        selected_indices = []

    builder = InlineKeyboardBuilder()
    none_cb = "off_mut_none" if is_offer else "mut_none"
    done_cb = "off_mut_done" if is_offer else "mut_done"
    page_prefix = "off_mut_page_" if is_offer else "mut_page_"

    if len(selected_indices) == 0:
        builder.row(InlineKeyboardButton(text="🚫 Без мутаций", callback_data=none_cb))
    else:
        builder.row(
            InlineKeyboardButton(text="✅ Готово (продолжить)", callback_data=done_cb),
            InlineKeyboardButton(text="➕ Выбрать еще", callback_data=f"{page_prefix}{(page + 1) % math.ceil(len(MUTATIONS) / ITEMS_PER_PAGE)}"),
        )

    total_pages = max(1, math.ceil(len(MUTATIONS) / ITEMS_PER_PAGE))
    page = max(0, min(page, total_pages - 1))
    start_idx = page * ITEMS_PER_PAGE
    end_idx = start_idx + ITEMS_PER_PAGE

    tog_prefix = "off_tog_mut_" if is_offer else "tog_mut_"
    for idx in range(start_idx, min(end_idx, len(MUTATIONS))):
        mut_name = MUTATIONS[idx]
        mark = "✅ " if idx in selected_indices else ""
        builder.row(InlineKeyboardButton(text=f"{mark}{mut_name}", callback_data=f"{tog_prefix}{idx}_{page}"))

    prev_p = page - 1 if page > 0 else total_pages - 1
    next_p = page + 1 if page < total_pages - 1 else 0

    builder.row(
        InlineKeyboardButton(text="◀️", callback_data=f"{page_prefix}{prev_p}"),
        InlineKeyboardButton(text=f"📄 {page + 1} / {total_pages}", callback_data="ignore"),
        InlineKeyboardButton(text="▶️", callback_data=f"{page_prefix}{next_p}"),
    )

    back_cb = "create_ad" if not is_offer else "cancel_offer"
    builder.row(InlineKeyboardButton(text="↩️ Отмена", callback_data=back_cb))
    return builder.as_markup()


def get_buff_select_kb(is_offer: bool = False):
    builder = InlineKeyboardBuilder()
    prefix = "off_sel_buff_" if is_offer else "sel_buff_"
    for idx, buff in enumerate(BUFFS):
        builder.button(text=buff, callback_data=f"{prefix}{idx}")
    builder.adjust(2)
    back_cb = "back_to_mutations" if not is_offer else "cancel_offer"
    builder.row(InlineKeyboardButton(text="↩️ Отмена", callback_data=back_cb))
    return builder.as_markup()


def get_catalog_keyboard(page: int = 0, search_query: str = ""):
    ads = get_ads(search_query)
    total_ads = len(ads)
    total_pages = max(1, math.ceil(total_ads / ITEMS_PER_PAGE))
    page = max(0, min(page, total_pages - 1))

    page_ads = ads[page * ITEMS_PER_PAGE : (page + 1) * ITEMS_PER_PAGE]
    builder = InlineKeyboardBuilder()

    for ad in page_ads:
        ad_id, _, _, brainrot, mutations, buff, comment = ad
        label = f"{buff} | {brainrot}"
        if mutations and mutations != "Нету":
            label += f" ({mutations})"
        short_label = label if len(label) <= 38 else label[:35] + "..."
        builder.row(InlineKeyboardButton(text=short_label, callback_data=f"view_ad_{ad_id}_{page}"))

    if total_ads > 0:
        prev_page = page - 1 if page > 0 else total_pages - 1
        next_page = page + 1 if page < total_pages - 1 else 0
        builder.row(
            InlineKeyboardButton(text="◀️", callback_data=f"catalog_{prev_page}"),
            InlineKeyboardButton(text=f"📄 {page + 1} / {total_pages}", callback_data="ignore"),
            InlineKeyboardButton(text="▶️", callback_data=f"catalog_{next_page}"),
        )

    search_btn_text = f"🔍 Поиск: {search_query}" if search_query else "🔍 Поиск по каталогу"
    builder.row(InlineKeyboardButton(text=search_btn_text, callback_data="search_ads"))

    if search_query:
        builder.row(InlineKeyboardButton(text="❌ Сбросить поиск", callback_data="reset_search"))

    builder.row(InlineKeyboardButton(text="↩️ В главное меню", callback_data="main_menu"))
    return builder.as_markup()


def get_my_ads_keyboard(user_id: int, page: int = 0):
    ads = get_user_ads(user_id)
    total_ads = len(ads)
    total_pages = max(1, math.ceil(total_ads / ITEMS_PER_PAGE))
    page = max(0, min(page, total_pages - 1))

    page_ads = ads[page * ITEMS_PER_PAGE : (page + 1) * ITEMS_PER_PAGE]
    builder = InlineKeyboardBuilder()

    for ad in page_ads:
        ad_id, _, _, brainrot, mutations, buff, comment = ad
        label = f"📌 #{ad_id} | {buff} | {brainrot}"
        short_label = label if len(label) <= 38 else label[:35] + "..."
        builder.row(InlineKeyboardButton(text=short_label, callback_data=f"my_view_{ad_id}_{page}"))

    if total_ads > ITEMS_PER_PAGE:
        prev_page = page - 1 if page > 0 else total_pages - 1
        next_page = page + 1 if page < total_pages - 1 else 0
        builder.row(
            InlineKeyboardButton(text="◀️", callback_data=f"my_ads_{prev_page}"),
            InlineKeyboardButton(text=f"📄 {page + 1} / {total_pages}", callback_data="ignore"),
            InlineKeyboardButton(text="▶️", callback_data=f"my_ads_{next_page}"),
        )

    builder.row(InlineKeyboardButton(text="↩️ В главное меню", callback_data="main_menu"))
    return builder.as_markup()


# === ОБРАБОТЧИКИ СТАРТА И МЕНЮ ===
@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    register_user(message.from_user.id, message.from_user.username)
    
    is_admin = (message.from_user.username == ADMIN_USERNAME)
    menu_markup = get_main_menu(is_admin=is_admin)

    welcome_text = (
        "✨ <b>Добро пожаловать в официальный бот</b>\n"
        "🏛 <b>Steal a Brainrot Trades!</b>\n\n"
        "💬 <i>Здесь ты можешь безопасно находить лучшие обмены, оценивать трейды и общаться с трейдерами.</i>\n\n"
        "👇 <b>Выберите нужный раздел в меню ниже:</b>"
    )

    if os.path.exists("welcome.jpg"):
        photo = FSInputFile("welcome.jpg")
        await message.answer_photo(photo=photo, caption=welcome_text, reply_markup=menu_markup, parse_mode="HTML")
    else:
        await message.answer(welcome_text, reply_markup=menu_markup, parse_mode="HTML")


@dp.callback_query(F.data == "main_menu")
async def back_to_main(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear()
    register_user(callback.from_user.id, callback.from_user.username)
    
    is_admin = (callback.from_user.username == ADMIN_USERNAME)
    menu_markup = get_main_menu(is_admin=is_admin)

    menu_text = (
        "🏛 <b>Главное меню торговой площадки</b>\n\n"
        "👇 <b>Выберите нужный раздел:</b>"
    )
    if os.path.exists("welcome.jpg"):
        photo = FSInputFile("welcome.jpg")
        await callback.message.answer_photo(photo=photo, caption=menu_text, reply_markup=menu_markup, parse_mode="HTML")
        try: await callback.message.delete()
        except: pass
    else:
        await callback.message.edit_text(menu_text, reply_markup=menu_markup, parse_mode="HTML")


@dp.callback_query(F.data == "ignore")
async def ignore_cb(callback: types.CallbackQuery):
    await callback.answer()


# === РАЗДЕЛ ГАРАНТОВ ===
@dp.callback_query(F.data == "garants_menu")
async def show_garants(callback: types.CallbackQuery):
    await callback.answer()
    text = (
        "🛡 <b>Список проверенных гарантов (Мидлменов)</b>\n\n"
        "⚠️ <i>Остерегайтесь фейков! Настоящие гаранты никогда не пишут первыми в личные сообщения.</i>\n\n"
    )
    
    builder = InlineKeyboardBuilder()
    for g in GARANTS:
        uname = g['username']
        if uname:
            text += f"🔹 <b>{g['role']}:</b> @{uname}\n"
            builder.row(InlineKeyboardButton(text=f"💬 Написать @{uname}", url=f"https://t.me/{uname}"))
        else:
            text += f"🔹 <b>{g['role']}:</b> <i>(скоро будет добавлен)</i>\n"
            
    builder.row(InlineKeyboardButton(text="↩️ В главное меню", callback_data="main_menu"))
    
    if callback.message.photo:
        await callback.message.answer(text, reply_markup=builder.as_markup(), parse_mode="HTML")
        try: await callback.message.delete()
        except: pass
    else:
        await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")


# === МОЙ ПРОФИЛЬ ===
@dp.callback_query(F.data == "my_profile")
async def show_my_profile(callback: types.CallbackQuery):
    await callback.answer()
    user = callback.from_user
    user_id = user.id

    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM ads WHERE user_id = ?", (user_id,))
    ads_count = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*), SUM(wins) FROM win_trades WHERE user_id = ?", (user_id,))
    trade_row = cur.fetchone()
    trades_count = trade_row[0] if trade_row[0] else 0
    total_wins = trade_row[1] if trade_row[1] else 0
    conn.close()

    if ads_count >= 10 or total_wins >= 15:
        status = "👑 Легенда трейдов"
    elif ads_count >= 5 or total_wins >= 5:
        status = "🔥 Опытный трейдер"
    else:
        status = "🌱 Новичок"

    text = (
        f"👤 <b>Ваш личный профиль:</b>\n\n"
        f"🔗 <b>Юзернейм:</b> @{html.escape(str(user.username))}\n"
        f"🆔 <b>ID игрока:</b> <code>{user_id}</code>\n"
        f"⭐ <b>Статус:</b> <b>{status}</b>\n\n"
        f"📊 <b>Ваша статистика:</b>\n"
        f" • Выставлено объявлений: <b>{ads_count}</b>\n"
        f" • Опубликовано трейдов: <b>{trades_count}</b>\n"
        f" • Получено голосов «Вин» 🟢: <b>{total_wins}</b>"
    )

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="↩️ В главное меню", callback_data="main_menu"))

    if callback.message.photo:
        await callback.message.answer(text, reply_markup=builder.as_markup(), parse_mode="HTML")
        try: await callback.message.delete()
        except: pass
    else:
        await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")


# === ТОП ИГРОКОВ ===
@dp.callback_query(F.data == "top_players")
async def show_top_players(callback: types.CallbackQuery):
    await callback.answer()
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()

    cur.execute("SELECT username, SUM(wins) as total_wins FROM win_trades WHERE username IS NOT NULL GROUP BY user_id ORDER BY total_wins DESC LIMIT 5")
    top_wins = cur.fetchall()

    cur.execute("SELECT username, COUNT(*) as total_ads FROM ads WHERE username IS NOT NULL GROUP BY user_id ORDER BY total_ads DESC LIMIT 5")
    top_ads = cur.fetchall()
    conn.close()

    text = "🏆 <b>Таблица лидеров (Топ трейдеров):</b>\n\n"
    
    text += "🟢 <b>Топ по голосам «Вин» в трейдах:</b>\n"
    if top_wins:
        for i, (uname, wins) in enumerate(top_wins, 1):
            text += f"{i}. @{html.escape(str(uname))} — <b>{wins or 0}</b> винов\n"
    else:
        text += "<i>Пока нет данных</i>\n"

    text += "\n📢 <b>Топ по активным объявлениям:</b>\n"
    if top_ads:
        for i, (uname, count) in enumerate(top_ads, 1):
            text += f"{i}. @{html.escape(str(uname))} — <b>{count}</b> объявлений\n"
    else:
        text += "<i>Пока нет данных</i>\n"

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="↩️ В главное меню", callback_data="main_menu"))

    if callback.message.photo:
        await callback.message.answer(text, reply_markup=builder.as_markup(), parse_mode="HTML")
        try: await callback.message.delete()
        except: pass
    else:
        await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")


# === АДМИН-ПАНЕЛЬ И РАССЫЛКА ===
@dp.callback_query(F.data == "admin_stats")
async def admin_stats_callback(callback: types.CallbackQuery):
    if callback.from_user.username != ADMIN_USERNAME:
        await callback.answer("⛔ У вас нет прав администратора!", show_alert=True)
        return
    await callback.answer()

    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM bot_users")
    total_users = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM ads")
    total_ads = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM win_trades")
    total_trades = cur.fetchone()[0]
    conn.close()

    text = (
        f"⚙️ <b>Панель администратора (Статистика):</b>\n\n"
        f"👥 Всего игроков зашло в бота: <b>{total_users}</b>\n"
        f"📢 Активных объявлений: <b>{total_ads}</b>\n"
        f"⚖️ Трейдов в Вин/Луз: <b>{total_trades}</b>"
    )
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="↩️ В главное меню", callback_data="main_menu"))
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.callback_query(F.data == "admin_broadcast")
async def admin_broadcast_start(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.username != ADMIN_USERNAME:
        await callback.answer("⛔ У вас нет прав администратора!", show_alert=True)
        return
    await callback.answer()
    await state.set_state(AdStates.waiting_for_broadcast_text)

    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Отмена", callback_data="main_menu")
    await callback.message.edit_text(
        "📢 <b>Режим рассылки:</b>\n\nОтправьте текст сообщения, который будет разослан всем пользователям бота:",
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )


@dp.message(AdStates.waiting_for_broadcast_text)
async def admin_execute_broadcast(message: types.Message, state: FSMContext):
    if message.from_user.username != ADMIN_USERNAME:
        return
    broadcast_text = message.text
    await state.clear()

    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM bot_users")
    users = cur.fetchall()
    conn.close()

    success, fail = 0, 0
    status_msg = await message.answer("📤 Рассылка запущена, подождите...")

    for row in users:
        u_id = row[0]
        try:
            await bot.send_message(chat_id=u_id, text=broadcast_text, parse_mode="HTML")
            success += 1
            await asyncio.sleep(0.04)
        except Exception:
            fail += 1

    is_admin = (message.from_user.username == ADMIN_USERNAME)
    await status_msg.edit_text(
        f"✅ <b>Рассылка успешно завершена!</b>\n\n"
        f"📤 Успешно доставлено: <b>{success}</b>\n"
        f"⚠️ Заблокировали бота: <b>{fail}</b>",
        reply_markup=get_main_menu(is_admin=is_admin),
        parse_mode="HTML"
    )


@dp.message(F.text == "/stats")
async def cmd_stats(message: types.Message):
    if message.from_user.username != ADMIN_USERNAME:
        return
    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM bot_users")
    total_users = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM ads")
    total_ads = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM win_trades")
    total_trades = cur.fetchone()[0]
    conn.close()

    await message.answer(
        f"📊 <b>Статистика бота:</b>\n\n"
        f"👥 Пользователей: <b>{total_users}</b>\n"
        f"📢 Объявлений: <b>{total_ads}</b>\n"
        f"⚖️ Трейдов: <b>{total_trades}</b>",
        parse_mode="HTML"
    )


# === СОЗДАНИЕ ОБЪЯВЛЕНИЙ ===
@dp.callback_query(F.data == "create_ad")
async def start_create_ad(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    if not callback.from_user.username:
        await callback.answer("⚠️ У вас не установлен @username в Telegram!", show_alert=True)
        return

    last_time = get_last_ad_time(callback.from_user.id)
    passed = time.time() - last_time
    if passed < SPAM_COOLDOWN:
        left_min = math.ceil((SPAM_COOLDOWN - passed) / 60)
        await callback.answer(f"⏳ Антиспам: новое объявление можно будет создать через {left_min} мин.", show_alert=True)
        return

    await state.clear()
    await state.set_state(AdStates.choosing_brainrot)
    text_msg = "🧠 <b>Шаг 1 из 4: Выберите бреинрот из списка или воспользуйтесь поиском:</b>"
    if callback.message.photo:
        await callback.message.answer(text_msg, reply_markup=get_brainrot_select_kb(page=0), parse_mode="HTML")
        try: await callback.message.delete()
        except: pass
    else:
        await callback.message.edit_text(text_msg, reply_markup=get_brainrot_select_kb(page=0), parse_mode="HTML")


@dp.callback_query(F.data.startswith("br_page_"))
async def paginate_brainrots(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    page = int(callback.data.split("_")[2])
    data = await state.get_data()
    await callback.message.edit_reply_markup(reply_markup=get_brainrot_select_kb(page=page, search_query=data.get("br_search", "")))


@dp.callback_query(F.data == "search_br")
async def ask_br_search(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(AdStates.searching_brainrot)
    builder = InlineKeyboardBuilder()
    builder.button(text="↩️ Отмена", callback_data="create_ad")
    await callback.message.edit_text("🔍 Введите название бреинрота для поиска:", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.message(AdStates.searching_brainrot)
async def process_br_search(message: types.Message, state: FSMContext):
    if not message.text: return
    query = message.text.strip()
    await state.update_data(br_search=query)
    await state.set_state(AdStates.choosing_brainrot)
    await message.answer(f"🔍 Результаты поиска «{html.escape(query)}»:", reply_markup=get_brainrot_select_kb(page=0, search_query=query), parse_mode="HTML")


@dp.callback_query(F.data == "reset_br_search")
async def reset_br_search(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(br_search="")
    await callback.message.edit_text("🧠 <b>Шаг 1 из 4: Выберите бреинрот</b>", reply_markup=get_brainrot_select_kb(page=0, search_query=""), parse_mode="HTML")


@dp.callback_query(F.data.startswith("sel_br_"))
async def select_brainrot(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    br_idx = int(callback.data.split("_")[2])
    brainrot_name = BRAINROTS[br_idx]
    await state.update_data(brainrot=brainrot_name, selected_mutations=[])
    await state.set_state(AdStates.choosing_mutations)
    await callback.message.edit_text(f"✅ Выбрано: <b>{html.escape(brainrot_name)}</b>\n\n🧬 <b>Шаг 2 из 4: Выберите мутации (можно несколько):</b>", reply_markup=get_mutation_select_kb(page=0, selected_indices=[]), parse_mode="HTML")


@dp.callback_query(F.data.startswith("mut_page_"))
async def paginate_mutations(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    page = int(callback.data.split("_")[2])
    data = await state.get_data()
    await callback.message.edit_reply_markup(reply_markup=get_mutation_select_kb(page=page, selected_indices=data.get("selected_mutations", [])))


@dp.callback_query(F.data.startswith("tog_mut_"))
async def toggle_mutation(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    parts = callback.data.split("_")
    mut_idx, page = int(parts[2]), int(parts[3])
    data = await state.get_data()
    selected = data.get("selected_mutations", [])
    if mut_idx in selected: selected.remove(mut_idx)
    else: selected.append(mut_idx)
    await state.update_data(selected_mutations=selected)
    chosen_names = ", ".join([MUTATIONS[i] for i in selected]) if selected else "Пока не выбраны"
    await callback.message.edit_text(f"🧠 Бреинрот: <b>{html.escape(data['brainrot'])}</b>\n🧬 Выбрано: <i>{html.escape(chosen_names)}</i>", reply_markup=get_mutation_select_kb(page=page, selected_indices=selected), parse_mode="HTML")


@dp.callback_query(F.data.in_({"mut_none", "mut_done"}))
async def finish_mutations_to_buff(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    selected = data.get("selected_mutations", [])
    mutations_str = "Нету" if callback.data == "mut_none" or not selected else ", ".join([MUTATIONS[i] for i in selected])
    await state.update_data(mutations_str=mutations_str)
    await state.set_state(AdStates.choosing_buff)
    await callback.message.edit_text("✨ <b>Шаг 3 из 4: Выберите баф (редкость):</b>", reply_markup=get_buff_select_kb(), parse_mode="HTML")


@dp.callback_query(F.data == "back_to_mutations")
async def back_to_mutations(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    await state.set_state(AdStates.choosing_mutations)
    await callback.message.edit_text(f"✅ Выбрано: <b>{html.escape(data.get('brainrot',''))}</b>\n\n🧬 <b>Шаг 2 из 4: Выберите мутации:</b>", reply_markup=get_mutation_select_kb(page=0, selected_indices=data.get("selected_mutations", [])), parse_mode="HTML")


@dp.callback_query(F.data.startswith("sel_buff_"))
async def select_buff_to_comment(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    buff_idx = int(callback.data.split("_")[2])
    await state.update_data(buff=BUFFS[buff_idx])
    await state.set_state(AdStates.entering_comment)
    builder = InlineKeyboardBuilder()
    builder.button(text="⏭ Пропустить", callback_data="skip_comment")
    builder.button(text="↩️ Отмена", callback_data="main_menu")
    builder.adjust(1)
    await callback.message.edit_text("📝 <b>Шаг 4 из 4: Напишите цену, доход или пожелания к обмену:</b>", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.callback_query(F.data == "skip_comment")
async def skip_comment_and_publish(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await publish_ad_final(callback.message, callback.from_user, state, comment="Без описания", is_callback=True)


@dp.message(AdStates.entering_comment)
async def receive_comment_and_publish(message: types.Message, state: FSMContext):
    if not message.text: return
    await publish_ad_final(message, message.from_user, state, comment=message.text.strip(), is_callback=False)


async def publish_ad_final(message_obj, user, state: FSMContext, comment: str, is_callback: bool):
    data = await state.get_data()
    if check_duplicate_ad(user.id, data["brainrot"], data["mutations_str"], data["buff"]):
        err_text = "⚠️ У вас уже есть точно такое же активное объявление в каталоге!"
        await state.clear()
        is_admin = (user.username == ADMIN_USERNAME)
        if is_callback:
            await message_obj.answer(err_text, reply_markup=get_main_menu(is_admin=is_admin))
            try: await message_obj.delete()
            except: pass
        else:
            await message_obj.answer(err_text, reply_markup=get_main_menu(is_admin=is_admin))
        return

    add_ad(user_id=user.id, username=user.username, brainrot=data["brainrot"], mutations=data["mutations_str"], buff=data["buff"], comment=comment)
    await state.clear()
    is_admin = (user.username == ADMIN_USERNAME)

    text_msg = "✅ <b>Объявление успешно опубликовано в каталоге!</b>"
    if is_callback:
        await message_obj.answer(text_msg, reply_markup=get_main_menu(is_admin=is_admin), parse_mode="HTML")
        try: await message_obj.delete()
        except: pass
    else:
        await message_obj.answer(text_msg, reply_markup=get_main_menu(is_admin=is_admin), parse_mode="HTML")


# === УДАЛЕНИЕ ОБЪЯВЛЕНИЙ С ПРИЧИНОЙ (АДМИН) ===
@dp.callback_query(F.data.startswith("admin_del_ad_"))
async def admin_ask_ad_reason(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.username != ADMIN_USERNAME:
        await callback.answer("⛔ У вас нет прав администратора!", show_alert=True)
        return
    await callback.answer()
    ad_id = int(callback.data.split("_")[3])
    await state.update_data(deleting_ad_id=ad_id)
    await state.set_state(AdStates.waiting_for_ad_delete_reason)
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Отмена", callback_data="catalog_0")
    await callback.message.edit_text(f"✍️ Напишите **причину удаления** объявления #{ad_id}:", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.message(AdStates.waiting_for_ad_delete_reason)
async def admin_process_ad_reason(message: types.Message, state: FSMContext):
    if message.from_user.username != ADMIN_USERNAME: return
    reason = message.text.strip()
    data = await state.get_data()
    ad_id = data.get("deleting_ad_id")
    await state.clear()

    ad = get_ad_by_id(ad_id)
    is_admin = (message.from_user.username == ADMIN_USERNAME)
    if ad:
        owner_id = ad[1]
        delete_ad(ad_id)
        try:
            await bot.send_message(chat_id=owner_id, text=f"❌ Ваше объявление #{ad_id} было удалено администратором.\n📝 <b>Причина:</b> {html.escape(reason)}", parse_mode="HTML")
        except: pass
        await message.answer(f"✅ Объявление #{ad_id} удалено, уведомление отправлено автору.", reply_markup=get_main_menu(is_admin=is_admin))
    else:
        await message.answer("⚠️ Объявление уже не найдено.", reply_markup=get_main_menu(is_admin=is_admin))


# === РАЗДЕЛ "ВИН ИЛИ ЛУЗ" ===
@dp.callback_query(F.data == "winlose_menu")
async def winlose_menu_handler(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear()
    text_msg = "⚖️ <b>Раздел «Вин или Луз»:</b>\nОценивайте чужие трейды или выставляйте свои скриншоты!"
    kb = get_winlose_menu()
    if callback.message.photo:
        await callback.message.answer(text_msg, reply_markup=kb, parse_mode="HTML")
        try: await callback.message.delete()
        except: pass
    else:
        await callback.message.edit_text(text_msg, reply_markup=kb, parse_mode="HTML")


@dp.callback_query(F.data == "winlose_post")
async def winlose_post_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    if not callback.from_user.username:
        await callback.answer("⚠️ У вас не установлен @username!", show_alert=True)
        return
    await state.set_state(AdStates.waiting_for_winlose_photo)
    builder = InlineKeyboardBuilder()
    builder.button(text="↩️ Отмена", callback_data="winlose_menu")
    await callback.message.edit_text("📸 Отправьте <b>скриншот обмена</b> (картинкой) для оценки:", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.message(AdStates.waiting_for_winlose_photo, F.photo)
async def winlose_receive_photo(message: types.Message, state: FSMContext):
    photo_id = message.photo[-1].file_id
    user = message.from_user

    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO win_trades (user_id, username, photo_id, wins, loses, created_at) VALUES (?, ?, ?, 0, 0, ?)", (user.id, user.username, photo_id, time.time()))
    trade_id = cur.lastrowid
    conn.commit()
    conn.close()

    await state.clear()
    builder = InlineKeyboardBuilder()
    builder.button(text="⚖️ Открыть Вин или Луз", callback_data="winlose_menu")
    await message.answer(f"✅ Трейд #{trade_id} успешно опубликован!", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.message(AdStates.waiting_for_winlose_photo)
async def winlose_wrong_content(message: types.Message):
    await message.answer("⚠️ Пожалуйста, отправьте именно картинку (скриншот).")


@dp.callback_query(F.data.startswith("winlose_list_"))
async def winlose_show_list(callback: types.CallbackQuery):
    await callback.answer()
    page = int(callback.data.split("_")[2])

    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT id, user_id, username, photo_id, wins, loses FROM win_trades ORDER BY id ASC")
    trades = cur.fetchall()
    conn.close()

    if not trades:
        await callback.answer("В этом разделе пока нет трейдов!", show_alert=True)
        return

    total_trades = len(trades)
    total_pages = max(1, math.ceil(total_trades / ITEMS_PER_PAGE))
    page = max(0, min(page, total_pages - 1))
    page_trades = trades[page * ITEMS_PER_PAGE : (page + 1) * ITEMS_PER_PAGE]

    try: await callback.message.delete()
    except: pass

    is_admin = (callback.from_user.username == ADMIN_USERNAME)

    for t in page_trades:
        trade_id, owner_id, owner_username, photo_id, wins, loses = t
        caption = f"⚖️ <b>Трейд #{trade_id}</b>\n👤 Автор: @{html.escape(str(owner_username))}\n🟢 Вин: <b>{wins}</b> | 🔴 Луз: <b>{loses}</b>"
        kb = get_winlose_vote_keyboard(trade_id, wins, loses, is_admin=is_admin)
        await callback.message.answer_photo(photo=photo_id, caption=caption, reply_markup=kb, parse_mode="HTML")

    builder = InlineKeyboardBuilder()
    if total_trades > ITEMS_PER_PAGE:
        prev_p = page - 1 if page > 0 else total_pages - 1
        next_p = page + 1 if page < total_pages - 1 else 0
        builder.row(InlineKeyboardButton(text="◀️", callback_data=f"winlose_list_{prev_p}"), InlineKeyboardButton(text=f"📄 {page + 1} / {total_pages}", callback_data="ignore"), InlineKeyboardButton(text="▶️", callback_data=f"winlose_list_{next_p}"))
    builder.row(InlineKeyboardButton(text="↩️ В меню Вин/Луз", callback_data="winlose_menu"))
    await callback.message.answer("📄 Навигация по трейдам:", reply_markup=builder.as_markup())


# === АДМИН УДАЛЕНИЕ ТРЕЙДА С ПРИЧИНОЙ ===
@dp.callback_query(F.data.startswith("admin_del_trade_"))
async def admin_ask_trade_reason(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.username != ADMIN_USERNAME:
        await callback.answer("⛔ У вас нет прав!", show_alert=True)
        return
    await callback.answer()
    trade_id = int(callback.data.split("_")[3])
    await state.update_data(deleting_trade_id=trade_id)
    await state.set_state(AdStates.waiting_for_trade_delete_reason)
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Отмена", callback_data="winlose_menu")
    await callback.message.answer(f"✍️ Напишите <b>причину удаления</b> трейда #{trade_id} в ответ на это сообщение:", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.message(AdStates.waiting_for_trade_delete_reason)
async def admin_process_trade_reason(message: types.Message, state: FSMContext):
    if message.from_user.username != ADMIN_USERNAME: return
    reason = message.text.strip()
    data = await state.get_data()
    trade_id = data.get("deleting_trade_id")
    await state.clear()

    trade = get_win_trade_by_id(trade_id)
    is_admin = (message.from_user.username == ADMIN_USERNAME)
    if trade:
        owner_id = trade[1]
        delete_win_trade(trade_id)
        try:
            await bot.send_message(chat_id=owner_id, text=f"❌ Ваш трейд #{trade_id} был удален администратором.\n📝 <b>Причина:</b> {html.escape(reason)}", parse_mode="HTML")
        except: pass
        await message.answer(f"✅ Трейд #{trade_id} удален, причина отправлена автору.", reply_markup=get_main_menu(is_admin=is_admin))
    else:
        await message.answer("⚠️ Трейд уже удален.", reply_markup=get_main_menu(is_admin=is_admin))


@dp.callback_query(F.data.startswith("vote_"))
async def handle_vote(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    vote_type, trade_id, user_id = parts[1], int(parts[2]), callback.from_user.id

    conn = sqlite3.connect("ads.db")
    cur = conn.cursor()
    cur.execute("SELECT vote_type FROM user_votes WHERE user_id = ? AND trade_id = ?", (user_id, trade_id))
    existing = cur.fetchone()

    if existing:
        prev_vote = existing[0]
        if prev_vote == vote_type:
            await callback.answer("⚠️ Вы уже голосовали так!", show_alert=True)
            conn.close()
            return
        else:
            if vote_type == "win": cur.execute("UPDATE win_trades SET wins = wins + 1, loses = loses - 1 WHERE id = ?", (trade_id,))
            else: cur.execute("UPDATE win_trades SET wins = wins - 1, loses = loses + 1 WHERE id = ?", (trade_id,))
            cur.execute("UPDATE user_votes SET vote_type = ? WHERE user_id = ? AND trade_id = ?", (vote_type, user_id, trade_id))
    else:
        if vote_type == "win": cur.execute("UPDATE win_trades SET wins = wins + 1 WHERE id = ?", (trade_id,))
        else: cur.execute("UPDATE win_trades SET loses = loses + 1 WHERE id = ?", (trade_id,))
        cur.execute("INSERT INTO user_votes (user_id, trade_id, vote_type) VALUES (?, ?, ?)", (user_id, trade_id, vote_type))

    conn.commit()
    cur.execute("SELECT user_id, username, wins, loses FROM win_trades WHERE id = ?", (trade_id,))
    trade_data = cur.fetchone()
    conn.close()

    if trade_data:
        owner_id, owner_username, wins, loses = trade_data
        if vote_type == "win":
            try: await bot.send_message(chat_id=owner_id, text=f"🎉 Ваш трейд #{trade_id} оценили как <b>Вин!</b> 🟢", parse_mode="HTML")
            except: pass

        is_admin = (callback.from_user.username == ADMIN_USERNAME)
        new_caption = f"⚖️ <b>Трейд #{trade_id}</b>\n👤 Автор: @{html.escape(str(owner_username))}\n🟢 Вин: <b>{wins}</b> | 🔴 Луз: <b>{loses}</b>"
        try:
            await callback.message.edit_caption(caption=new_caption, reply_markup=get_winlose_vote_keyboard(trade_id, wins, loses, is_admin=is_admin), parse_mode="HTML")
        except: pass

    await callback.answer("✅ Голос учтен!")


# === СИСТЕМА ОФЕРОВ ===
@dp.callback_query(F.data.startswith("make_offer_"))
async def start_make_offer(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    if not callback.from_user.username:
        await callback.answer("⚠️ У вас не установлен @username!", show_alert=True)
        return
    ad_id = int(callback.data.split("_")[2])
    await state.update_data(target_ad_id=ad_id, offer_items=[])
    await state.set_state(AdStates.offer_choosing_br)
    await callback.message.edit_text("🤝 Выберите <b>1-й предмет</b> для офера:", reply_markup=get_brainrot_select_kb(page=0, is_offer=True), parse_mode="HTML")


@dp.callback_query(F.data.startswith("off_sel_br_"))
async def offer_select_brainrot(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    br_idx = int(callback.data.split("_")[3])
    brainrot_name = BRAINROTS[br_idx]
    await state.update_data(current_offer_br=brainrot_name, offer_selected_muts=[])
    await state.set_state(AdStates.offer_choosing_mut)
    await callback.message.edit_text(f"✅ Предмет: <b>{html.escape(brainrot_name)}</b>\n\n🧬 Выберите мутации:", reply_markup=get_mutation_select_kb(page=0, selected_indices=[], is_offer=True), parse_mode="HTML")


@dp.callback_query(F.data.startswith("off_br_page_"))
async def offer_paginate_brainrots(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    page = int(callback.data.split("_")[3])
    data = await state.get_data()
    await callback.message.edit_reply_markup(reply_markup=get_brainrot_select_kb(page=page, search_query=data.get("off_br_search", ""), is_offer=True))


@dp.callback_query(F.data == "off_search_br")
async def offer_ask_br_search(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(AdStates.offer_searching_br)
    builder = InlineKeyboardBuilder()
    builder.button(text="↩️ Отмена", callback_data="cancel_offer")
    await callback.message.edit_text("🔍 Введите название бреинрота:", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.message(AdStates.offer_searching_br)
async def offer_process_br_search(message: types.Message, state: FSMContext):
    if not message.text: return
    query = message.text.strip()
    await state.update_data(off_br_search=query)
    await state.set_state(AdStates.offer_choosing_br)
    await message.answer(f"🔍 Поиск «{html.escape(query)}»:", reply_markup=get_brainrot_select_kb(page=0, search_query=query, is_offer=True), parse_mode="HTML")


@dp.callback_query(F.data == "off_reset_br_search")
async def offer_reset_br_search(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(off_br_search="")
    await callback.message.edit_text("🤝 Выберите предмет:", reply_markup=get_brainrot_select_kb(page=0, search_query="", is_offer=True), parse_mode="HTML")


@dp.callback_query(F.data.startswith("off_mut_page_"))
async def offer_paginate_mutations(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    page = int(callback.data.split("_")[3])
    data = await state.get_data()
    await callback.message.edit_reply_markup(reply_markup=get_mutation_select_kb(page=page, selected_indices=data.get("offer_selected_muts", []), is_offer=True))


@dp.callback_query(F.data.startswith("off_tog_mut_"))
async def offer_toggle_mutation(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    parts = callback.data.split("_")
    mut_idx, page = int(parts[3]), int(parts[4])
    data = await state.get_data()
    selected = data.get("offer_selected_muts", [])
    if mut_idx in selected: selected.remove(mut_idx)
    else: selected.append(mut_idx)
    await state.update_data(offer_selected_muts=selected)
    chosen_names = ", ".join([MUTATIONS[i] for i in selected]) if selected else "Пока не выбраны"
    await callback.message.edit_text(f"🧠 Предмет: <b>{html.escape(data['current_offer_br'])}</b>\n🧬 Мутации: <i>{html.escape(chosen_names)}</i>", reply_markup=get_mutation_select_kb(page=page, selected_indices=selected, is_offer=True), parse_mode="HTML")


@dp.callback_query(F.data.in_({"off_mut_none", "off_mut_done"}))
async def offer_finish_mutations(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    selected = data.get("offer_selected_muts", [])
    mutations_str = "Нету" if callback.data == "off_mut_none" or not selected else ", ".join([MUTATIONS[i] for i in selected])
    await state.update_data(offer_temp_muts=mutations_str)
    await state.set_state(AdStates.offer_choosing_buff)
    await callback.message.edit_text("✨ Выберите баф (редкость):", reply_markup=get_buff_select_kb(is_offer=True), parse_mode="HTML")


@dp.callback_query(F.data.startswith("off_sel_buff_"))
async def offer_select_buff(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    buff_idx = int(callback.data.split("_")[3])
    data = await state.get_data()
    offer_items = data.get("offer_items", [])
    offer_items.append({"brainrot": data["current_offer_br"], "mutations": data["offer_temp_muts"], "buff": BUFFS[buff_idx]})
    await state.update_data(offer_items=offer_items)

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="➕ Еще бреинрот", callback_data="add_more_offer_item"), InlineKeyboardButton(text="📤 Отправить офер", callback_data="send_final_offer"))
    builder.row(InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_offer"))

    items_text = f"📦 <b>Предметов в офере: {len(offer_items)}</b>\n"
    for i, it in enumerate(offer_items, 1): items_text += f"{i}. {it['buff']} | {it['brainrot']} ({it['mutations']})\n"

    await callback.message.edit_text(items_text + "\nЧто делаем дальше?", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.callback_query(F.data == "add_more_offer_item")
async def add_more_offer_item(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(AdStates.offer_choosing_br)
    await callback.message.edit_text("🧠 Выберите <b>следующий бреинрот</b>:", reply_markup=get_brainrot_select_kb(page=0, is_offer=True), parse_mode="HTML")


@dp.callback_query(F.data == "cancel_offer")
async def cancel_offer(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer("❌ Офер отменен", show_alert=True)
    await state.clear()
    await back_to_main(callback, state)


@dp.callback_query(F.data == "send_final_offer")
async def send_final_offer(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    target_ad_id, offer_items = data.get("target_ad_id"), data.get("offer_items", [])
    ad = get_ad_by_id(target_ad_id)

    if not ad:
        await callback.answer("❌ Объявление уже было удалено.", show_alert=True)
        await back_to_main(callback, state)
        return

    owner_id, sender = ad[1], callback.from_user
    offer_desc = f"🤝 <b>Новый офер на ваше объявление #{target_ad_id}!</b>\n\n🎁 <b>Предлагают:</b>\n"
    for i, it in enumerate(offer_items, 1): offer_desc += f"{i}. <b>{it['buff']}</b> | {it['brainrot']} ({it['mutations']})\n"
    offer_desc += f"\n👤 От: @{html.escape(sender.username)}"

    builder = InlineKeyboardBuilder()
    if sender.username: builder.row(InlineKeyboardButton(text="💬 Написать офереру", url=f"https://t.me/{sender.username}"))

    try:
        await bot.send_message(chat_id=owner_id, text=offer_desc, reply_markup=builder.as_markup(), parse_mode="HTML")
        sent = True
    except: sent = False

    await state.clear()
    is_admin = (sender.username == ADMIN_USERNAME)
    text = "✅ Офер успешно отправлен продавцу!" if sent else "⚠️ Офер создан, но у продавца закрыты личные сообщения."
    await callback.message.edit_text(text, reply_markup=get_main_menu(is_admin=is_admin), parse_mode="HTML")


# === КАТАЛОГ И МОИ ОБЪЯВЛЕНИЯ (С ПРОВЕРКОЙ НА ПУСТОТУ) ===
@dp.callback_query(F.data.startswith("my_ads_"))
async def show_my_ads(callback: types.CallbackQuery):
    await callback.answer()
    page = int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    ads = get_user_ads(user_id)
    
    if not ads:
        builder = InlineKeyboardBuilder()
        builder.row(InlineKeyboardButton(text="📢 Выставить объявление", callback_data="create_ad"))
        builder.row(InlineKeyboardButton(text="↩️ В главное меню", callback_data="main_menu"))
        
        empty_text = "📦 <b>У вас пока нет активных объявлений.</b>\n\nХотите выставить своё первое предложение?"
        if callback.message.photo:
            await callback.message.answer(empty_text, reply_markup=builder.as_markup(), parse_mode="HTML")
            try: await callback.message.delete()
            except: pass
        else:
            await callback.message.edit_text(empty_text, reply_markup=builder.as_markup(), parse_mode="HTML")
        return

    text_msg = "📦 <b>Ваши активные объявления:</b>\nНажмите на объявление для управления:"
    kb = get_my_ads_keyboard(user_id, page=page)
    if callback.message.photo:
        await callback.message.answer(text_msg, reply_markup=kb, parse_mode="HTML")
        try: await callback.message.delete()
        except: pass
    else:
        await callback.message.edit_text(text_msg, reply_markup=kb, parse_mode="HTML")


@dp.callback_query(F.data.startswith("my_view_"))
async def view_my_single_ad(callback: types.CallbackQuery):
    await callback.answer()
    parts = callback.data.split("_")
    ad_id, return_page = int(parts[2]), int(parts[3])
    ad = get_ad_by_id(ad_id)
    if not ad:
        await callback.answer("❌ Объявление уже удалено.", show_alert=True)
        return

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🗑 Удалить объявление", callback_data=f"my_del_{ad_id}_{return_page}"))
    builder.row(InlineKeyboardButton(text="↩️ Назад к моим", callback_data=f"my_ads_{return_page}"))

    await callback.message.edit_text(f"📌 <b>Ваше объявление #{ad_id}</b>\n\n🧠 {ad[3]} | 🧬 {ad[4]} | ✨ {ad[5]}\n💬 {ad[6]}", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.callback_query(F.data.startswith("my_del_"))
async def delete_my_ad_action(callback: types.CallbackQuery):
    await callback.answer("✅ Объявление удалено!", show_alert=True)
    parts = callback.data.split("_")
    delete_ad(int(parts[2]))
    await show_my_ads(callback)


@dp.callback_query(F.data.startswith("catalog_"))
async def show_catalog(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    page = int(callback.data.split("_")[1])
    data = await state.get_data()
    search_query = data.get("search_query", "")
    ads = get_ads(search_query)

    if not ads:
        builder = InlineKeyboardBuilder()
        builder.row(InlineKeyboardButton(text="📢 Выставить объявление", callback_data="create_ad"))
        if search_query:
            builder.row(InlineKeyboardButton(text="❌ Сбросить поиск", callback_data="reset_search"))
        builder.row(InlineKeyboardButton(text="↩️ В главное меню", callback_data="main_menu"))
        
        empty_text = "📋 <b>Каталог объявлений пуст</b> или ничего не найдено по вашему запросу."
        if callback.message.photo:
            await callback.message.answer(empty_text, reply_markup=builder.as_markup(), parse_mode="HTML")
            try: await callback.message.delete()
            except: pass
        else:
            await callback.message.edit_text(empty_text, reply_markup=builder.as_markup(), parse_mode="HTML")
        return

    header = f"🔍 Результаты поиска «{html.escape(search_query)}»:" if search_query else "📋 <b>Каталог активных объявлений:</b>"
    kb = get_catalog_keyboard(page=page, search_query=search_query)

    if callback.message.photo:
        await callback.message.answer(header, reply_markup=kb, parse_mode="HTML")
        try: await callback.message.delete()
        except: pass
    else:
        await callback.message.edit_text(header, reply_markup=kb, parse_mode="HTML")


@dp.callback_query(F.data.startswith("view_ad_"))
async def view_single_ad(callback: types.CallbackQuery):
    await callback.answer()
    parts = callback.data.split("_")
    ad_id, return_page = int(parts[2]), int(parts[3])
    ad = get_ad_by_id(ad_id)
    if not ad:
        await callback.answer("❌ Объявление уже удалено.", show_alert=True)
        return

    _, owner_id, username, brainrot, mutations, buff, comment = ad
    is_admin = (callback.from_user.username == ADMIN_USERNAME)

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🤝 Предложить офер", callback_data=f"make_offer_{ad_id}"))
    if username: builder.row(InlineKeyboardButton(text="💬 Написать в ЛС", url=f"https://t.me/{username}"))
    if is_admin: builder.row(InlineKeyboardButton(text="🗑 Удалить (Админ)", callback_data=f"admin_del_ad_{ad_id}"))
    builder.row(InlineKeyboardButton(text="↩️ Назад к списку", callback_data=f"catalog_{return_page}"))

    await callback.message.edit_text(f"📌 <b>Объявление #{ad_id}</b>\n\n🧠 <b>Бреинрот:</b> {html.escape(str(brainrot))}\n🧬 <b>Мутации:</b> {html.escape(str(mutations))}\n✨ <b>Баф:</b> {html.escape(str(buff))}\n💬 <b>Описание:</b> {html.escape(str(comment))}\n\n👤 <b>Продавец:</b> @{html.escape(str(username))}", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.callback_query(F.data == "search_ads")
async def ask_search_query(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(AdStates.waiting_for_catalog_search)
    builder = InlineKeyboardBuilder()
    builder.button(text="↩️ Отмена", callback_data="catalog_0")
    await callback.message.edit_text("🔍 Введите название или баф для поиска по каталогу:", reply_markup=builder.as_markup(), parse_mode="HTML")


@dp.message(AdStates.waiting_for_catalog_search)
async def process_search(message: types.Message, state: FSMContext):
    if not message.text: return
    query = message.text.strip()
    await state.update_data(search_query=query)
    await state.set_state(None)
    await message.answer(f"🔍 Результаты поиска «{html.escape(query)}»:", reply_markup=get_catalog_keyboard(page=0, search_query=query), parse_mode="HTML")


@dp.callback_query(F.data == "reset_search")
async def reset_search(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(search_query="")
    await callback.message.edit_text("📋 <b>Каталог объявлений:</b>", reply_markup=get_catalog_keyboard(page=0, search_query=""), parse_mode="HTML")




async def web_server():
    app = web.Application()
    app.router.add_get("/", lambda req: web.Response(text="Bot is running!"))
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    init_db()
    # Запускаем веб-сервер для Render и поллинг бота одновременно
    asyncio.create_task(web_server())
    print("Бот успешно запущен со всеми обновлениями!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
