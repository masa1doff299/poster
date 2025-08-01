import json
import os
from aiogram import Bot, Dispatcher, executor, types
from aiogram.types import ChatMemberUpdated

# 🔐 ВСТАВЬ свой токен
TOKEN = "7822075550:AAFdmU7zgRHoHCBG_6GdEUF9yZSRX7tB3IQ"
ADMIN_ID = 1475749765 # <-- Вставь свой Telegram user ID

GROUPS_FILE = "groups.json"

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)


# ✅ Загружаем список групп
def load_groups():
    if not os.path.exists(GROUPS_FILE):
        return []
    with open(GROUPS_FILE, "r") as f:
        return json.load(f)


# ✅ Сохраняем список групп
def save_groups(group_ids):
    with open(GROUPS_FILE, "w") as f:
        json.dump(group_ids, f)


# ✅ Добавляем новую группу
def add_group_id(group_id):
    groups = load_groups()
    if group_id not in groups:
        groups.append(group_id)
        save_groups(groups)


# 📌 Бота добавили в группу
@dp.chat_member_handler()
async def on_bot_added(event: ChatMemberUpdated):
    if event.new_chat_member.user.id == (await bot.get_me()).id:
        if event.new_chat_member.status in ["administrator", "member"]:
            add_group_id(event.chat.id)
            await bot.send_message(event.chat.id, "✅ Бот подключён к группе.")


# 📩 Обработка любых сообщений от админа
@dp.message_handler(content_types=types.ContentType.ANY)
async def relay_to_all_groups(message: types.Message):
    if message.chat.type != "private" or message.from_user.id != ADMIN_ID:
        return

    groups = load_groups()
    if not groups:
        await message.reply("❌ Бот не подключён ни к одной группе.")
        return

    success = 0
    for gid in groups:
        try:
            await message.copy_to(chat_id=gid)
            success += 1
        except Exception as e:
            print(f"❌ Не удалось отправить в группу {gid}: {e}")

    await message.reply(f"✅ Отправлено в {success} групп(у/ы).")


# 📋 Команда /groups — показать список групп
@dp.message_handler(commands=["groups"])
async def show_groups(message: types.Message):
    if message.chat.type != "private" or message.from_user.id != ADMIN_ID:
        return

    groups = load_groups()
    if not groups:
        await message.reply("📭 Пока нет подключённых групп.")
    else:
        text = "📋 Список групп:\n\n" + "\n".join(str(g) for g in groups)
        await message.reply(text)


if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)