import asyncio
import os
from threading import Thread
from datetime import datetime, timedelta

from flask import Flask, request

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery
)

from dotenv import load_dotenv
from email_validator import validate_email, EmailNotValidError

from services.lava import create_invoice
from data.database import (
    save_payment,
    get_telegram_id
)

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

PRIVATE_CHANNEL_ID = int(
    os.getenv("PRIVATE_CHANNEL_ID", "-1000000000000")
)

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(
        parse_mode=ParseMode.HTML
    )
)

dp = Dispatcher()

main_loop = None

app = Flask(__name__)


class PaymentState(StatesGroup):
    waiting_for_email = State()


@dp.message(CommandStart())
async def start_handler(message: Message):

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🇺🇸 USD • 20$",
                    callback_data="buy_usd"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🇪🇺 EUR • 20€",
                    callback_data="buy_eur"
                )
            ],
            [
                InlineKeyboardButton(
                    text="💷 GBP • 20£",
                    callback_data="buy_gbp"
                )
            ]
        ]
    )

    await message.answer(
        (
            "🚀 Telegram Payment Access Bot\n\n"

            "This project demonstrates a complete payment "
            "and access automation workflow.\n\n"

            "Features:\n"
            "• Multi-currency payments\n"
            "• Email collection\n"
            "• Payment processing\n"
            "• Webhook handling\n"
            "• Automatic access delivery\n"
            "• One-time invite links\n\n"

            "Select your preferred currency below 👇"
        ),
        reply_markup=keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("buy_"))
async def buy_handler(
    callback: CallbackQuery,
    state: FSMContext
):

    await callback.answer()

    currency_map = {
        "buy_usd": ("USD", 20),
        "buy_eur": ("EUR", 20),
        "buy_gbp": ("GBP", 20)
    }

    currency, amount = currency_map[callback.data]

    await state.update_data(
        currency=currency,
        amount=amount
    )

    await state.set_state(
        PaymentState.waiting_for_email
    )

    await callback.message.answer(
        "📧 Enter your email address for payment:"
    )


@dp.message(PaymentState.waiting_for_email)
async def process_email(
    message: Message,
    state: FSMContext
):

    email = message.text.strip().lower()

    try:

        validate_email(email)

    except EmailNotValidError:

        await message.answer(
            "❌ Please enter a valid email address."
        )

        return

    data = await state.get_data()

    currency = data["currency"]
    amount = data["amount"]

    save_payment(
        email=email,
        telegram_id=message.from_user.id
    )

    invoice = await create_invoice(
        email=email,
        currency=currency,
        amount=amount
    )

    payment_url = invoice.get("paymentUrl")

    if not payment_url:

        await message.answer(
            f"Failed to create payment invoice:\n{invoice}"
        )

        return

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"💳 Pay {amount} {currency}",
                    url=payment_url
                )
            ]
        ]
    )

    await message.answer(
        (
            "🚀 Your spot is almost reserved!\n\n"

            "Click the button below to complete "
            "your payment.\n\n"

            "After successful payment the bot "
            "will automatically grant access "
            "to the private Telegram community."
        ),
        reply_markup=keyboard
    )

    await state.clear()


@app.route("/webhook", methods=["POST"])
def webhook():

    data = request.json

    print("🔥 WEBHOOK RECEIVED 🔥")
    print(data)

    event_type = data.get("eventType")

    if event_type == "payment.success":

        buyer = data.get("buyer", {})

        email = buyer.get("email")

        asyncio.run_coroutine_threadsafe(
            process_success_payment(email),
            main_loop
        )

    return {
        "status": "ok"
    }


async def process_success_payment(email: str):

    telegram_id = get_telegram_id(email)

    if not telegram_id:

        print(f"Telegram ID not found for {email}")

        return

    expire_date = datetime.now() + timedelta(hours=1)

    try:

        invite_link = await bot.create_chat_invite_link(
            chat_id=PRIVATE_CHANNEL_ID,
            member_limit=1,
            expire_date=expire_date
        )

        await bot.send_message(
            chat_id=telegram_id,
            text=(
                "🎉 Payment successfully confirmed!\n\n"
                "Your access has been granted.\n\n"
                "Use the invite link below to join "
                "the private Telegram community:\n\n"
                f"{invite_link.invite_link}\n\n"
                "⚠️ This invite link is valid for a limited time."
            )
        )

    except Exception as e:

        print(f"ERROR SENDING INVITE: {e}")

        await bot.send_message(
            chat_id=telegram_id,
            text=(
                "⚠️ Payment was successful,\n"
                "but access delivery failed.\n\n"
                "Please contact support."
            )
        )

async def start_bot():

    global main_loop

    main_loop = asyncio.get_running_loop()

    await dp.start_polling(
        bot,
        handle_signals=False
    )


if __name__ == "__main__":

    bot_thread = Thread(
        target=lambda: asyncio.run(start_bot())
    )

    bot_thread.start()

    app.run(
        host="0.0.0.0",
        port=5000,
        use_reloader=False
    )