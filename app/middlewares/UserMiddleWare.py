from typing import Any, Dict, Callable, Awaitable, Union

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery

from app.database.core import get_or_check_user
from app.texts import UNREGISTER_TEXT
import app.keyboards as kb

class UserMiddleware(BaseMiddleware):
    def __init__(self):
        self.registration_states = ['Register:username', 'Register:weight', 'Register:height', 
                                  'Register:age', 'Register:gender', 'Register:goal']
        super().__init__()

    async def __call__(
        self,
        handler: Callable[[Union[Message, CallbackQuery], Dict[str, Any]], Awaitable[Any]],
        event: Union[Message, CallbackQuery],
        data: Dict[str, Any],
    ) -> Any:

        state = data.get('state')
        current_state = await state.get_state() if state else None
        

        if (isinstance(event, Message) and event.text and event.text.startswith("/start")) or \
           (isinstance(event, CallbackQuery) and event.data in ["start_register", "check_registration"]) or \
           (current_state and current_state.startswith('Register')):
            return await handler(event, data)
        

        user_result = await get_or_check_user(telegram_id=event.from_user.id)

        if not user_result.get("flag"):
            await self.handle_unregistered_user(event)
            return
        
        data["user"] = user_result.get("user")
        return await handler(event, data)

    async def handle_unregistered_user(self, event: Union[Message, CallbackQuery]):
        if isinstance(event, Message):
            await event.answer(UNREGISTER_TEXT, reply_markup=kb.start_registration_button)
        elif isinstance(event, CallbackQuery):
            await event.message.edit_text(UNREGISTER_TEXT, reply_markup=kb.start_registration_button)
            await event.answer()
