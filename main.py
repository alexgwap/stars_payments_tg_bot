import asyncio
import logging
import os
from typing import cast

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, LabeledPrice, PreCheckoutQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO,
    datefmt="%Y-%m-%d %H:%M:%S",
    format="[%(asctime)s.%(msecs)03d] %(name)s:%(lineno)-3d %(levelname)-7s - %(message)s",
)
logger = logging.getLogger(__name__)


load_dotenv()

TG_TOKEN = os.environ["TG_TOKEN"]

router = Router()


def invoices_kbd(*args: int) -> InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    for price in args:
        builder.button(text=f"⭐ {price} Stars", callback_data=f"invoice:{price}")
    builder.adjust(1, 1)
    return builder


@router.message(CommandStart())
async def on_startup(message: Message):
    logger.info(
        "Start command from user_id=%s",
        message.from_user.id if message.from_user else None,
    )
    await message.answer(
        "⭐ <b>Telegram Stars demo</b>\n\nВыберите сумму для тестовой оплаты:",
        reply_markup=invoices_kbd(1, 2).as_markup(),
    )


@router.callback_query(F.data.startswith("invoice:"))
async def process_invoice_kbd_callback(callback: CallbackQuery, bot: Bot):
    callback_data = cast(str, callback.data)
    price = int(callback_data.split(":")[1])
    logger.info("Invoice requested user_id=%s price=%s", callback.from_user.id, price)
    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title=f"⭐ Telegram Stars demo · {price} Stars",
        description=f"Тестовая оплата через Telegram Stars на {price} Stars",
        payload=f"payment:{price}:service",
        currency="XTR",
        prices=[LabeledPrice(label="Telegram Stars demo", amount=price)],
        provider_token="",
    )


@router.pre_checkout_query()
async def submit_pre_checkout(pre_checkout_query: PreCheckoutQuery, bot: Bot):
    logger.info("Pre-checkout query id=%s", pre_checkout_query.id)
    await bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)


@router.message(F.successful_payment)
async def process_successful_payment(message: Message):
    payload = message.successful_payment.invoice_payload.split(":")
    logger.info(
        "Successful payment user_id=%s price=%s",
        message.from_user.id if message.from_user else None,
        payload[1],
    )
    response_message = (
        f"✅ <b>Оплата прошла</b>\n\n⭐ Telegram Stars demo: <b>{payload[1]} Stars</b>"
    )
    await message.answer(response_message)


@router.message()
async def unprocessable_message(message: Message):
    response_message = (
        "⭐ <b>Telegram Stars demo</b>\n\n"
        "Я умею создавать тестовый счет для оплаты.\n"
        "Нажмите /start, чтобы выбрать сумму."
    )
    await message.answer(response_message)


async def main() -> None:
    dp = Dispatcher()
    dp.include_routers(router)
    bot = Bot(TG_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    logger.info("Bot polling started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
