import asyncio
import logging
import os
import random
from datetime import datetime, timedelta, timezone

from aiogram import Bot, Dispatcher, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

MSK = timezone(timedelta(hours=3))  # по этому времени меняется день

SIGNS = {
    "aries": "♈ Овен", "taurus": "♉ Телец", "gemini": "♊ Близнецы",
    "cancer": "♋ Рак", "leo": "♌ Лев", "virgo": "♍ Дева",
    "libra": "♎ Весы", "scorpio": "♏ Скорпион", "sagittarius": "♐ Стрелец",
    "capricorn": "♑ Козерог", "aquarius": "♒ Водолей", "pisces": "♓ Рыбы",
}

GENERAL = [
    "Звёзды советуют не торопиться: спокойный темп принесёт лучший результат.",
    "День подходит для новых начинаний. Сделайте первый шаг.",
    "Возможна приятная неожиданность, будьте открыты к переменам.",
    "Хорошее время, чтобы закончить то, что давно откладывали.",
    "Интуиция сегодня особенно сильна, прислушайтесь к ней.",
    "Небольшое усилие даст заметный эффект.",
    "Планы могут измениться, и это окажется к лучшему.",
    "Удачный момент, чтобы навести порядок в делах и мыслях.",
]
LOVE = [
    "Тёплый разговор сблизит вас с дорогим человеком.",
    "Не бойтесь первыми сказать что-то доброе.",
    "Возможно интересное знакомство.",
    "Близким нужно ваше внимание.",
    "Старая обида легко забудется, если дать ей шанс.",
    "Маленький сюрприз порадует того, кто рядом.",
]
WORK = [
    "Ваши идеи заметят, не держите их при себе.",
    "Перепроверьте детали перед отправкой.",
    "Коллеги готовы помочь, просто попросите.",
    "С крупными тратами лучше повременить.",
    "Сосредоточьтесь на одной задаче, и всё получится.",
    "Может появиться выгодное предложение, изучите его внимательно.",
]
ADVICE = [
    "Пейте больше воды.", "Прогуляйтесь перед сном.", "Улыбнитесь незнакомцу.",
    "Отложите телефон хотя бы на час.", "Позвоните тому, о ком давно вспоминали.",
    "Скажите себе спасибо.",
]
DAYS = {"today": (0, "сегодня"), "tomorrow": (1, "завтра")}

dp = Dispatcher()


def horoscope(sign: str, day: str) -> str:
    offset, label = DAYS[day]
    date = datetime.now(MSK).date() + timedelta(days=offset)
    # одно и то же зерно даёт один и тот же текст для знака на весь день
    rnd = random.Random(f"{date.isoformat()}:{sign}")
    return (
        f"{SIGNS[sign]}: гороскоп на {label}, {date:%d.%m.%Y}\n\n"
        f"🔮 {rnd.choice(GENERAL)}\n\n"
        f"❤️ Любовь: {rnd.choice(LOVE)}\n\n"
        f"💼 Дела: {rnd.choice(WORK)}\n\n"
        f"✨ Совет дня: {rnd.choice(ADVICE)}\n\n"
        f"🍀 Счастливое число: {rnd.randint(1, 99)}"
    )


def signs_keyboard():
    kb = InlineKeyboardBuilder()
    for key, name in SIGNS.items():
        kb.button(text=name, callback_data=f"sign:{key}")
    kb.adjust(3)
    return kb.as_markup()


def result_keyboard(sign: str, day: str):
    other = "tomorrow" if day == "today" else "today"
    kb = InlineKeyboardBuilder()
    kb.button(text=f"На {DAYS[other][1]}", callback_data=f"show:{sign}:{other}")
    kb.button(text="Другой знак", callback_data="menu")
    return kb.as_markup()


@dp.message(Command("start", "help"))
async def start(message: Message):
    await message.answer("Привет! Выберите свой знак зодиака:", reply_markup=signs_keyboard())


@dp.message()
async def fallback(message: Message):
    await message.answer("Выберите свой знак зодиака:", reply_markup=signs_keyboard())


async def edit(callback: CallbackQuery, text: str, markup):
    await callback.answer()
    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):  # двойное нажатие
            raise


@dp.callback_query(F.data == "menu")
async def menu(callback: CallbackQuery):
    await edit(callback, "Выберите свой знак зодиака:", signs_keyboard())


@dp.callback_query(F.data.startswith("sign:"))
async def pick_sign(callback: CallbackQuery):
    sign = callback.data.split(":")[1]
    await edit(callback, horoscope(sign, "today"), result_keyboard(sign, "today"))


@dp.callback_query(F.data.startswith("show:"))
async def show_day(callback: CallbackQuery):
    _, sign, day = callback.data.split(":")
    await edit(callback, horoscope(sign, day), result_keyboard(sign, day))


async def main():
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise SystemExit("Задайте переменную окружения BOT_TOKEN (токен от @BotFather)")
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(Bot(token))


if __name__ == "__main__":
    asyncio.run(main())
