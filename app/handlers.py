import os
from aiogram import Bot
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery

import app.keyboards as kb

from .ai import photo_recognition, text_recognition
from .database.core import (
    get_or_check_user,
    add_user,
    get_leaders,
    insert_completed_task,
    check_completed_task,
    check_username,
)
from .texts import (
    WELCOME_TEXT,
    MAIN_MENU_TEXT,
    COMPLETE_REGISTRATION,
    TASK_COMPLETE,
    generate_daily_tasks_text,
    generate_leaders_text,
)

from app.middlewares.UserMiddleWare import UserMiddleware

router = Router()
router.message.middleware(UserMiddleware())
router.callback_query.middleware(UserMiddleware())
group_id = -1003141374403

class Register(StatesGroup):
    username = State()
    avatar_choice = State()
    waiting_for_avatar = State()
    weight = State()
    height = State()
    age = State()
    gender = State()
    goal = State()


class PhotoStates(StatesGroup):
    waiting_for_photo = State()


class TaskStates(StatesGroup):
    waiting_for_photo = State()
    waiting_for_text = State()


@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        WELCOME_TEXT.format(full_name=message.from_user.full_name),
        reply_markup=kb.start_button,
    )


@router.callback_query(F.data == "check_registration")
async def check_registration(callback: CallbackQuery, state: FSMContext):
    user_result = await get_or_check_user(telegram_id=callback.from_user.id)
    if user_result.get("flag") == True:
        await state.update_data(user=user_result.get("user"))
        await callback.message.edit_text(
            MAIN_MENU_TEXT.format(full_name=callback.from_user.full_name),
            reply_markup=kb.main_menu_buttons,
        )
    else:
        await callback.message.edit_text(
            """
    Пройдите регистрацию пожалуйста
""",
            reply_markup=kb.start_registration_button,
        )


@router.callback_query(F.data == "start_register")
async def start_registration(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.username)
    await callback.message.answer("Придумайте себе никнейм 😊")
    

@router.message(Register.username)
async def get_username(message: Message, state: FSMContext):
    try:
        username = str(message.text)
        if len(username) < 8:
            await message.answer("Придумайте прозвище длиною более 8 символов 😊")
            return
        if await check_username(user_name=message.text) == True:
            await message.answer("Такой нинейм уже занят, придумайте другой пожалуйста 😊")
            return
        
        await state.update_data(username=message.text)
        await state.set_state(Register.avatar_choice)
        await message.answer("Хотите поставить аватарку? 😊", reply_markup=kb.avatar_choice)
    except ValueError:
        await message.answer("Пожалуйста введите своё прозвище текстом 😊")

@router.callback_query(F.data == "avatar_no")
async def skip_avatar(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.weight)
    await callback.message.answer("Введите свой вес")

@router.callback_query(F.data == "avatar_yes")
async def get_user_avatar(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Register.waiting_for_avatar)
    await callback.message.answer("Пришлите мне свою аватарку")


@router.message(Register.waiting_for_avatar)
async def get_user_avatar(message: Message, state: FSMContext, bot: Bot):
    if not message.photo:
        await message.answer("Пришлите пожалуйста фото")
        return
    file_id = message.photo[-1].file_id
    file = await bot.get_file(file_id)
    _, ext = os.path.splitext(file.file_path)
    file_path = f"avatars/{message.from_user.id}{ext}"
    os.makedirs("avatars", exist_ok=True)
    await bot.download_file(file.file_path, file_path)
    await state.update_data(avatar_path=file_path)

    await state.set_state(Register.weight)
    await message.answer("Введите свой вес")



@router.message(Register.weight)
async def get_weight(message: Message, state: FSMContext):
    try:
        weight = float(message.text)
        if weight <= 0 or weight > 150:
            await message.answer("Пожалуйста введи вес корректно 😉")
            return
        await state.update_data(weight=message.text)
        await state.set_state(Register.height)
        await message.answer("Введите рост")

    except ValueError:
        await message.answer("Пожалуйста введи вес в цифрами например 70 или 85.3 😉")


@router.message(Register.height)
async def get_height(message: Message, state: FSMContext):
    try:
        height = int(message.text)
        if height <= 0 or height > 300:
            await message.answer("Пожалуйста введите рост корректно (см.) 😉")
            return
        await state.update_data(height=message.text)
        await state.set_state(Register.age)
        await message.answer("Введите возраст")

    except ValueError:
        await message.answer("Пожалуйста введите рост в сантиметрах циферками 😉")
        return


@router.message(Register.age)
async def get_age(message: Message, state: FSMContext):
    try:
        age = int(message.text)
        if age <= 0 or age > 100:
            await message.answer("Пожалуйста введите возраст корректно 😉")
            return
        await state.update_data(age=message.text)
        await state.set_state(Register.gender)
        await message.answer("Укажите свой гендер ☺️", reply_markup=kb.gender_buttons)
    except ValueError:
        await message.answer("Пожалуйста введите возраст в годах циферками 😉")
        return


@router.callback_query(Register.gender, F.data.startswith("gender_"))
async def get_gender(callback: CallbackQuery, state: FSMContext):
    gender_value = callback.data.removeprefix("gender_")
    await state.update_data(gender=gender_value)
    await state.set_state(Register.goal)
    await callback.message.answer(
        "Выберите цель марафона 😎", reply_markup=kb.goal_buttons###
    )
  

@router.callback_query(Register.goal, F.data.startswith("goal_"))
async def get_goal(callback: CallbackQuery, state: FSMContext):
    goal_value = callback.data.removeprefix("goal_")
    await state.update_data(goal=goal_value)

    data = await state.get_data()
    data["telegram_id"] = callback.from_user.id
    
    await add_user(data)
    await callback.answer("Марафон начался!")
    await callback.message.answer(
        COMPLETE_REGISTRATION, reply_markup=kb.main_menu_buttons
    )
    await state.clear()


@router.callback_query(F.data == "back_to_main_menu")
async def info(callback: CallbackQuery):
    await callback.message.edit_text(
        MAIN_MENU_TEXT.format(full_name=callback.message.from_user.full_name),
        reply_markup=kb.main_menu_buttons,
    )


@router.callback_query(F.data == "user_raiting")
async def get_raiting(callback: CallbackQuery, bot: Bot):
    leaders_data = await get_leaders()
    leaders = []
    for leader in leaders_data:
        leaders.append(f"{leader.get('username')} - {leader.get('points')}")

    await callback.message.edit_text(
        generate_leaders_text(leaders), reply_markup=kb.main_menu_buttons
    )


@router.callback_query(F.data == "user_quests")
async def user_quest(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        generate_daily_tasks_text(callback.bot.tasks),
        reply_markup=await kb.generate_task_buttons(callback.bot.tasks),
    )


@router.callback_query(F.data.startswith("task_"))
async def processing_tasks(callback: CallbackQuery, state: FSMContext, user: dict):
    tasks = callback.bot.tasks
    task_id = int(callback.data.removeprefix("task_"))
    task = tasks[task_id]

    check_task_status = await check_completed_task(task_id=task_id, user_id=user['id'])
    if check_task_status:
        await callback.message.answer(TASK_COMPLETE, reply_markup=kb.main_menu_buttons)
        await state.clear()
        return

    await state.update_data(
        task_id=task_id,
        task_name=task.get("name"),
        task_description=task.get("description"),
        task_points=task.get("points"),
        task_bot_answer=task.get("bot_answer"),
        user=user
    )

    bot_answer = task.get("bot_answer")
    if task.get("type") == "text":
        await state.set_state(TaskStates.waiting_for_text)
    if task.get("type") == "photo":
        await state.set_state(TaskStates.waiting_for_photo)
    await callback.message.answer(bot_answer)


@router.message(TaskStates.waiting_for_photo)
async def photo_task(message: Message, bot: Bot, state: FSMContext):
    if not message.photo:
        await message.answer("Пожалуйста, пришлите фото 😊")
        return

    await message.answer("Обработка фото началась...⏳")

    file_id = message.photo[-1].file_id
    file = await bot.get_file(file_id)
    file_url = f"https://api.telegram.org/file/bot{bot.token}/{file.file_path}"

    data = await state.get_data()

    user = data.get("user")
    task_description = data.get("task_description")
    task_name = data.get("task_name")
    task_id = data.get("task_id")
    task_points = data.get("task_points")
    user_id = user.get("id")

    result = await photo_recognition(
        file_url=file_url,
        task_name=task_name,
        task_description=task_description,
        goal=user.get("goal"),
        age=user.get("age"),
        weight=user.get("weight"),
    )
    
    if result == "False":
        await message.answer("Фото не соответствует заданию, попробуйте ещё раз 😊")
        return

    await insert_completed_task(u_id=user_id, t_id=task_id, adding_points=task_points)
    await message.answer(result, reply_markup=kb.main_menu_buttons)
    await state.clear()
    return


@router.message(TaskStates.waiting_for_text)
async def text_task(message: Message, bot: Bot, state: FSMContext):
    if not message.text:
        await message.answer("Пожалуйста напишите текстом 😊")
        return
    await message.answer("Обработка вашего ответа началась...⏳")
    
    data = await state.get_data()
    user = data.get("user")
    task_description = data.get("task_description")
    task_name = data.get("task_name")
    task_id = data.get("task_id")
    task_points = data.get("task_points")
    user_id = user.get("id")

    result = await text_recognition(task_name=task_name, task_description=task_description, user_text=message.text)

    if result == "False":
        await message.answer("Текст не соответствует заданию, попробуйте ввести что-то другое ☺️")
        return
    await insert_completed_task(u_id=user_id, t_id=task_id, adding_points=task_points)
    await message.answer(result, reply_markup=kb.main_menu_buttons)
    await state.clear()
    return


@router.callback_query(F.data == 'user_helpers')
async def add_user_to_group(callback: CallbackQuery, state: FSMContext, bot: Bot):
    try:
        result = await bot.create_chat_invite_link(
            chat_id=group_id,
            member_limit=1,
            name='Приглашение от бота'
        )
        await callback.message.answer(f"✅ Ваша ссылка на приглашение {result.invite_link}")
        await bot.send_message(group_id, "Добро пожаловать !")
    
    except Exception as ex:
        print(ex)