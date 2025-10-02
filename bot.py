import asyncio
import json
import os
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

# --- Настройки из переменных окружения ---
TOKEN = os.getenv("TOKEN")
if not TOKEN:
    raise ValueError("❌ Переменная окружения TOKEN не задана!")

try:
    ADMIN_ID = int(os.getenv("ADMIN_ID", 0))
except ValueError:
    ADMIN_ID = 0

TIMEZONE = pytz.timezone("Europe/Moscow")
SCHEDULE_FILE = "schedule.json"

bot = Bot(token=TOKEN)
dp = Dispatcher()
scheduler = AsyncIOScheduler(timezone=TIMEZONE)

# --- Вспомогательные функции ---
def load_schedule():
    if not os.path.exists(SCHEDULE_FILE):
        default_data = {
            "week_type": "odd",
            "last_updated": "2025-10-02",
            "schedule_odd": {
                "Понедельник": [
                    {"start": "08:00", "end": "09:40", "subject": "Изучение основ делопроизводства (1)", "teacher": "Пономаренко С.Г.", "room": "Севастопольская 2, ауд. 20"},
                    {"start": "09:50", "end": "11:30", "subject": "Соблюдение норм этики делового общения", "teacher": "Еременко С.И.", "room": "Гоголя 8, ауд. 29"},
                    {"start": "11:30", "end": "13:10", "subject": "Изучение основ делопроизводства", "teacher": "Пономаренко С.Г.", "room": "Гоголя 8, ауд. 29"},
                    {"start": "13:20", "end": "15:00", "subject": "Предпринимательская деятельность в сфере ТиГБ", "teacher": "Буфанова Е.В.", "room": "Гоголя 8, ауд. 44"},
                    {"start": "15:00", "end": "16:40", "subject": "Изучение основ делопроизводства (2)", "teacher": "Пономаренко С.Г.", "room": "Севастопольская 2, ауд. 20"}
                ],
                "Вторник": [
                    {"start": "08:00", "end": "09:40", "subject": "Соблюдение норм этики делового общения", "teacher": "Еременко С.И.", "room": "Севастопольская 2, ауд. 24"},
                    {"start": "09:50", "end": "11:30", "subject": "Основы финансовой грамотности", "teacher": "Тихонов А.В.", "room": "Гоголя 8, ауд. 26"},
                    {"start": "11:30", "end": "13:10", "subject": "Сервисная деятельность в туризме и гостеприимстве", "teacher": "Кияшко М.В.", "room": "Гоголя 8, ауд. 32"}
                ],
                "Среда": [
                    {"start": "08:00", "end": "09:40", "subject": "Экономика и бухгалтерский учет предприятий ТиГП", "teacher": "Буфанова Е.В.", "room": "Гоголя 8, ауд. 426"},
                    {"start": "09:50", "end": "11:30", "subject": "Сервисная деятельность в туризме и гостеприимстве", "teacher": "Кияшко М.В.", "room": "Гоголя 8, ауд. 27"},
                    {"start": "11:30", "end": "13:10", "subject": "Менеджмент в туризме и гостеприимстве", "teacher": "Гаврилова Е.А.", "room": "Гоголя 8, ауд. 29"},
                    {"start": "13:20", "end": "15:00", "subject": "Физическая культура", "teacher": "Мещанкин А.П.", "room": "стадион"}
                ],
                "Четверг": [],
                "Пятница": [
                    {"start": "08:00", "end": "09:40", "subject": "Правовое и документационное обеспечение в ТиГП", "teacher": "Кияшко М.В.", "room": "Гоголя 8, ауд. 27"},
                    {"start": "09:50", "end": "11:30", "subject": "Координация работы служб предприятий ТиГП", "teacher": "Мазуренко Н.А.", "room": "Гоголя 8, ауд. 27"},
                    {"start": "11:30", "end": "13:10", "subject": "Иностранный язык в ПД", "teacher": "Аметова Л.Э., Гайдаенко А.В.", "room": "Гоголя 8, ауд. 35 / 42"},
                    {"start": "13:20", "end": "15:00", "subject": "Основы финансовой грамотности", "teacher": "Тихонов А.В.", "room": "Гоголя 8, ауд. 28"}
                ]
            },
            "schedule_even": {
                "Понедельник": [
                    {"start": "08:00", "end": "09:40", "subject": "Изучение основ делопроизводства (1)", "teacher": "Пономаренко С.Г.", "room": "Севастопольская 2, ауд. 20"},
                    {"start": "09:50", "end": "11:30", "subject": "Координация работы служб предприятий ТиГП", "teacher": "Мазуренко Н.А.", "room": "Гоголя 8, ауд. 29"},
                    {"start": "11:30", "end": "13:10", "subject": "Правовое и документационное обеспечение в ТиГП", "teacher": "Кияшко М.В.", "room": "Гоголя 8, ауд. 29"},
                    {"start": "13:20", "end": "15:00", "subject": "Экономика и бухгалтерский учет предприятий ТиГП", "teacher": "Буфанова Е.В.", "room": "Гоголя 8, ауд. 44"},
                    {"start": "15:00", "end": "16:40", "subject": "Изучение основ делопроизводства (2)", "teacher": "Пономаренко С.Г.", "room": "Севастопольская 2, ауд. 20"}
                ],
                "Вторник": [
                    {"start": "08:00", "end": "09:40", "subject": "Соблюдение норм этики делового общения", "teacher": "Еременко С.И.", "room": "Севастопольская 2, ауд. 24"},
                    {"start": "09:50", "end": "11:30", "subject": "Основы финансовой грамотности", "teacher": "Тихонов А.В.", "room": "Гоголя 8, ауд. 26"},
                    {"start": "11:30", "end": "13:10", "subject": "Сервисная деятельность в туризме и гостеприимстве", "teacher": "Кияшко М.В.", "room": "Гоголя 8, ауд. 32"}
                ],
                "Среда": [
                    {"start": "08:00", "end": "09:40", "subject": "Предпринимательская деятельность в сфере ТиГБ", "teacher": "Буфанова Е.В.", "room": "Гоголя 8, ауд. 426"},
                    {"start": "09:50", "end": "11:30", "subject": "Сервисная деятельность в туризме и гостеприимстве", "teacher": "Кияшко М.В.", "room": "Гоголя 8, ауд. 27"},
                    {"start": "11:30", "end": "13:10", "subject": "Менеджмент в туризме и гостеприимстве", "teacher": "Гаврилова Е.А.", "room": "Гоголя 8, ауд. 29"},
                    {"start": "13:20", "end": "15:00", "subject": "Физическая культура", "teacher": "Мещанкин А.П.", "room": "стадион"}
                ],
                "Четверг": [],
                "Пятница": [
                    {"start": "08:00", "end": "09:40", "subject": "Правовое и документационное обеспечение в ТиГП", "teacher": "Кияшко М.В.", "room": "Гоголя 8, ауд. 27"},
                    {"start": "09:50", "end": "11:30", "subject": "Менеджмент в туризме и гостеприимстве", "teacher": "Гаврилова Е.А.", "room": "Гоголя 8, ауд. 27"},
                    {"start": "11:30", "end": "13:10", "subject": "Иностранный язык в ПД", "teacher": "Аметова Л.Э., Гайдаенко А.В.", "room": "Гоголя 8, ауд. 35 / 42"},
                    {"start": "13:20", "end": "15:00", "subject": "Основы финансовой грамотности", "teacher": "Тихонов А.В.", "room": "Гоголя 8, ауд. 28"}
                ]
            },
            "subscribers": []
        }
        with open(SCHEDULE_FILE, 'w', encoding='utf-8') as f:
            json.dump(default_data, f, ensure_ascii=False, indent=2)
        return default_data
    with open(SCHEDULE_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_schedule(data):
    with open(SCHEDULE_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def is_odd_week_for_date(date: datetime):
    start_date = datetime(2025, 10, 2, tzinfo=TIMEZONE)
    weeks_passed = (date.replace(tzinfo=TIMEZONE) - start_date).days // 7
    return weeks_passed % 2 == 0

def format_lesson(lesson):
    return f"⏰ {lesson['start']}–{lesson['end']}\n📚 {lesson['subject']}\n👨‍🏫 {lesson['teacher']}\n📍 {lesson['room']}"

def format_break(start, end):
    duration = (datetime.strptime(end, "%H:%M") - datetime.strptime(start, "%H:%M")).seconds // 60
    return f"⏸ Перемена: {start}–{end} ({duration} мин)"

def get_schedule_for_day(target_date: datetime):
    data = load_schedule()
    week_type = "odd" if is_odd_week_for_date(target_date) else "even"
    schedule = data.get(f"schedule_{week_type}", {})
    
    ru_days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
    day_ru = ru_days[target_date.weekday()]
    
    if day_ru in ["Суббота", "Воскресенье"]:
        return "🎉 Завтра выходной! Все отдыхаем и кайфуем!"
    
    lessons = schedule.get(day_ru, [])
    if not lessons:
        return "🎉 Завтра пар нет!"
    
    lines = [f"📅 *{day_ru}* ({'Нечетная' if week_type == 'odd' else 'Четная'} неделя)\n"]
    for i, lesson in enumerate(lessons):
        lines.append(format_lesson(lesson))
        if i < len(lessons) - 1:
            lines.append(format_break(lesson["end"], lessons[i + 1]["start"]))
    return "\n\n".join(lines)

def build_daily_message():
    now = datetime.now(TIMEZONE)
    return get_schedule_for_day(now)

# --- Клавиатура ---
main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📅 Сегодня"), KeyboardButton(text="📅 Завтра")]
    ],
    resize_keyboard=True,
    one_time_keyboard=False
)

# --- Команды ---
@dp.message(Command("start"))
async def cmd_start(message: Message):
    data = load_schedule()
    chat_id = message.chat.id
    if chat_id not in data["subscribers"]:
        data["subscribers"].append(chat_id)
        save_schedule(data)
        await message.answer("✅ Вы подписаны на расписание!\n\nВыберите:", reply_markup=main_kb)
    else:
        await message.answer("✅ Вы уже подписаны. Выберите:", reply_markup=main_kb)

@dp.message(Command("schedule"))
async def show_schedule(message: Message):
    await message.answer("Выберите:", reply_markup=main_kb)

@dp.message(lambda m: m.text in ["📅 Сегодня", "📅 Завтра"])
async def handle_schedule_request(message: Message):
    now = datetime.now(TIMEZONE)
    if message.text == "📅 Сегодня":
        msg = build_daily_message()
    else:
        msg = get_schedule_for_day(now + timedelta(days=1))
    await message.answer(msg, parse_mode="Markdown")

# --- Рассылка и напоминания ---
async def send_daily_schedule():
    now = datetime.now(TIMEZONE)
    if now.hour == 5:
        msg = build_daily_message()
    else:  # 17:00 — расписание на завтра
        msg = get_schedule_for_day(now + timedelta(days=1))
    
    data = load_schedule()
    for chat_id in data["subscribers"]:
        try:
            await bot.send_message(chat_id, msg, parse_mode="Markdown")
        except Exception as e:
            print(f"Ошибка отправки в {chat_id}: {e}")

async def check_and_send_reminders():
    now = datetime.now(TIMEZONE)
    ru_days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
    day_name = ru_days[now.weekday()]
    
    if day_name in ["Суббота", "Воскресенье"]:
        return

    data = load_schedule()
    week_type = "odd" if is_odd_week_for_date(now) else "even"
    lessons_data = data.get(f"schedule_{week_type}", {}).get(day_name, [])
    
    now_naive = now.replace(tzinfo=None)
    for lesson in lessons_data:
        try:
            start_dt = datetime.strptime(lesson["start"], "%H:%M")
            end_dt = datetime.strptime(lesson["end"], "%H:%M")
            
            # Напоминание за 5 мин до начала
            if 0 < (start_dt - now_naive).total_seconds() <= 300:
                msg = f"🔔 Начало пары через 5 минут!\n\n{format_lesson(lesson)}"
                for chat_id in data["subscribers"]:
                    try:
                        await bot.send_message(chat_id, msg, parse_mode="Markdown")
                    except: pass
            
            # Напоминание за 5 мин до конца (начала перемены)
            if 0 < (end_dt - now_naive).total_seconds() <= 300:
                idx = lessons_data.index(lesson)
                if idx < len(lessons_data) - 1:
                    next_start = lessons_data[idx + 1]["start"]
                    duration = (datetime.strptime(next_start, "%H:%M") - end_dt).seconds // 60
                    msg = f"⏸ Перемена начинается через 5 минут!\n\n{lesson['end']}–{next_start} ({duration} мин)"
                    for chat_id in data["subscribers"]:
                        try:
                            await bot.send_message(chat_id, msg, parse_mode="Markdown")
                        except: pass
        except Exception as e:
            print(f"Ошибка при обработке пары: {e}")

# --- Запуск ---
async def setup_schedules():
    scheduler.add_job(send_daily_schedule, CronTrigger(hour=5, minute=0, timezone=TIMEZONE))
    scheduler.add_job(send_daily_schedule, CronTrigger(hour=17, minute=0, timezone=TIMEZONE))
    scheduler.add_job(check_and_send_reminders, 'interval', minutes=1)

async def main():
    await setup_schedules()
    scheduler.start()
    print("✅ Бот запущен и готов к работе!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())