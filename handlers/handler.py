"""
BuildSpace Bot Handlers (aiogram v3)
Modular handlers for the bot
"""
from aiogram import Router, types
from aiogram.filters import Command


router = Router()


@router.message(Command("start"))
async def start_bot(message: types.Message):
    await message.answer(
        "👋 Привет! Я BuildSpace Bot.\n"
        "Используй /help чтобы увидеть все команды."
    )


@router.message(Command("help"))
async def help_bot(message: types.Message):
    await message.answer(
        "📚 **СПРАВКА**\n\n"
        "Я помогу тебе выбрать роль в сообществе BuildSpace!\n\n"
        "Используй /getroles чтобы выбрать или изменить свои роли."
    )