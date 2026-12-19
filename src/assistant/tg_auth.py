from __future__ import annotations

import asyncio
from getpass import getpass
from pathlib import Path

import qrcode
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from telethon.sessions import StringSession

from assistant.config import settings


async def _login() -> None:
    if not settings.tg_api_id or not settings.tg_api_hash:
        raise ValueError("Сначала задайте TG_API_ID и TG_API_HASH в .env")

    session_path = Path(settings.tg_session_file)
    session_path.parent.mkdir(parents=True, exist_ok=True)

    existing = session_path.read_text(encoding="utf-8").strip() if session_path.exists() else ""
    client = TelegramClient(
        StringSession(existing),
        settings.tg_api_id,
        settings.tg_api_hash,
        device_model="MacBook Pro",
        system_version="macOS",
        app_version="1.0.0",
        lang_code="ru",
        system_lang_code="ru",
    )

    await client.connect()
    if not await client.is_user_authorized():
        qr_login = await client.qr_login()
        qr = qrcode.QRCode(border=1)
        qr.add_data(qr_login.url)
        qr.make(fit=True)

        print("\nОткройте Telegram на телефоне:")
        print("Настройки -> Устройства -> Подключить устройство")
        print("И отсканируйте этот QR-код (действует ~30 секунд):\n")
        qr.print_ascii(invert=True)

        try:
            await qr_login.wait(timeout=60)
        except SessionPasswordNeededError:
            pw = getpass("\nВключена двухфакторная аутентификация (2FA). Введите облачный пароль: ")
            await client.sign_in(password=pw)

    me = await client.get_me()
    session_str = client.session.save()
    session_path.write_text(session_str, encoding="utf-8")
    await client.disconnect()

    print(f"\nУспешный вход как: {me.first_name} (@{me.username}, id={me.id})")
    print(f"Сессия сохранена в {session_path}. Можно пересобирать daemon!")


if __name__ == "__main__":
    asyncio.run(_login())
