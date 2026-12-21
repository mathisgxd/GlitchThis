import asyncio
from telebot.async_telebot import AsyncTeleBot
from telebot.types import Message, BotCommand, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, Chat, User
from functools import wraps
import json

from .dataHandler import create_data_session, Levels, Command
from .mediaHandler import File
from .paths import DATA_PATH, TOKEN_PATH

with open(TOKEN_PATH) as file:
    TOKEN = file.read().strip()

bot = AsyncTeleBot(TOKEN)
data = create_data_session(DATA_PATH)

async def check_auth(chat: Chat, user: User, level: int | Levels | None, owner_only: bool = False) -> bool:
    '''Confronts chat level and user level with the required level'''

    # Temporary(?)
    if level is None:
        return True
    
    # If chat is registered:
    if (chat_data := data.get_chat(chat.id)):
        ...
    # Else (if chat is not registered yet):
    else:
        # Register chat
        print(f"Requester CHAT is not registered. Registering now")
        chat_data = data.create_chat(tg_id=chat.id, level=Levels.UNAUTHORIZED)#Levels.UNAUTHORIZED)

    # If user is registered:
    if (user_data := data.get_user(user.id)):
        ...
    # Else (if user is not registered yet):
    else:
        # Register user
        print(f"Requester USER is not registered. Registering now")
        if not data.users:
            print(f"Setting first USER as an owner")
            user_data = data.create_user(tg_id=user.id, level=Levels.ADVANCED, is_owner=True)
        else:
            user_data = data.create_user(tg_id=user.id, level=Levels.UNAUTHORIZED)#Levels.UNAUTHORIZED)

    print(f"Required level: {Levels(level).name}, Chat level: {Levels(chat_data.level).name}, User level: {Levels(user_data.level).name}")

    """ if True: #level:
        # If the chat level is lower than the required level:
        if chat_data.level < level:
            print(f"ERROR: Requested func requires level {level}, but requester CHAT level is {chat_data.level}")
            return False

        # If the user level is lower than the required level:
        if user_data.level < level:
            print(f"ERROR: Requested func requires level {level}, but requester USER level is {user_data.level}")
            return False """

    if (max_level := max(user_data.level, chat_data.level)) < level:
        print(f"ERROR: Requested func requires {Levels(level).name} chat (or user) level (or higher)")

        if max_level == Levels.UNAUTHORIZED:
            await bot.send_message(chat.id, "This chat is UNAUTHORIZED", reply_markup=InlineKeyboardMarkup([[FuncInlineKeyboardButton("Request auth", send_chat_auth_request)]]))
        else:
            await bot.send_message(chat.id, f"This command requires {Levels(level).name} (or higher) chat (or user) level")
        return False

    if owner_only and not user_data.is_owner:
        print(f"ERROR: Requested func requires the requester USER to be an owner")
        return False

    return True


""" def auth_handler(level_or_command: int | Levels | Command = Levels.BASIC, is_available: bool = True, owner_only: bool = False):#, *args, **kwargs):
    '''Use on top of bot.message_handler for auth handling
    
    :param level_or_command: Used for minimum required chat and user level'''
    def decorator(func):
        #@bot.message_handler(*args, **kwargs)
        @wraps(func)
        async def wrapper(message_or_call: Message | CallbackQuery, *args, **kwargs):
            level = level_or_command.level if type(level_or_command) == Command else level_or_command
            if (level_or_command.is_available if type(level_or_command) == Command else is_available):
                # Command not available
                return
            
            is_message = type(message_or_call) == Message
            if not await check_auth(message_or_call.chat if is_message else message_or_call.message.chat, message_or_call.from_user, level, owner_only):
                return
            
            result = await func(message_or_call, *args, **kwargs)
            return result
        return wrapper
    return decorator """

def auth_handler(command: Command, owner_only: bool = False):#, *args, **kwargs):
    def decorator(func):
        #@bot.message_handler(*args, **kwargs)
        @wraps(func)
        async def wrapper(message_or_call: Message | CallbackQuery, *args, **kwargs):
            if not command.is_available:
                print(f"Command '{command.name}' not available.")
                return
            
            is_message = type(message_or_call) == Message
            if not await check_auth(message_or_call.chat if is_message else message_or_call.message.chat, message_or_call.from_user, command.level, owner_only):
                return
            
            result = await func(message_or_call, *args, **kwargs)
            return result
        return wrapper
    return decorator

""" def command_handler(name: str, level: int | Levels, description: str | None = None, *args, **kwargs):#, *args, **kwargs):
    '''
    :param name: The name of the command
    :param description: The description of the command
    :param level: Minimum required chat and user level'''
    def decorator(func):
        @bot.message_handler(commands=[name], *args, **kwargs)
        @wraps(func)
        async def wrapper(message_or_call: Message | CallbackQuery, *args, **kwargs):
            if not (command := data.get_command(name)):
                command = data.create_command(name, level, description)

            if not check_auth(message_or_call.chat if type(message_or_call) == Message else message_or_call.message.chat, message_or_call.from_user, command.level):
                return
            
            result = await func(*args, **kwargs)
            return result
        return wrapper
    return decorator """

FUNC_MAPPINGS = {}

def command_handler(name: str, description: str | None = None, level: int | Levels = Levels.BASIC, owner_only: bool = False, show: bool = True, is_available: bool = True, supports_message_args: bool = True, *args, **kwargs):#, *args, **kwargs):
    '''
    Uses auth_handler and bot.message_handler

    :param name: The name of the command
    :param description: The description of the command
    :param level: Minimum required chat and user level
    :param show: Show in the bot command list
    '''
    global FUNC_MAPPINGS
    def decorator(func):
        if not (command := data.get_command(name)):
            print(f"ERROR: Command is not registered. Registering now")
            command = data.create_command(name, level, description, show, is_available)

        if not command.is_available:
            return

        #@auth_handler(command.level)
        @bot.message_handler(commands=[name])#, *args, **kwargs)
        @auth_handler(command, owner_only)
        @wraps(func)
        async def wrapper(message_or_call: Message | CallbackQuery, *args, **kwargs):
            message_args = [arg.strip() for arg in " ".join(message_or_call.text.split()[1:]).split(",")] if supports_message_args and (type(message_or_call) == Message) and (message_or_call.content_type == "text") and len(message_or_call.text.split()) > 1 else []
            #print(message_args)
            print(f"Command '{command.name}' ({Levels(command.level).name}) executed\nMessage args: {message_args}\nArgs: {args}")
            """ if args or kwargs:
                result = await func(message_or_call, *args, **kwargs)
            else:
                result = await func(message_or_call, *message_args) """
            result = await func(message_or_call, *args, *message_args, **kwargs)
            return result
        if not name in FUNC_MAPPINGS.keys():
            wrapper.command_name = name
            FUNC_MAPPINGS[name] = wrapper
        return wrapper
    return decorator


#callback_functions = {}

def FuncInlineKeyboardButton(text: str, func_or_command_name, *args ) -> InlineKeyboardButton:#, **kwargs) -> InlineKeyboardButton:
    command_name = func_or_command_name if type(func_or_command_name) == str else func_or_command_name.command_name#[key for key, val in FUNC_MAPPINGS.items() if val.__name__ == func_or_command_name.__name__][0]

    callback_data = json.dumps({
        "cmd": command_name,
        "args": args,
        #"kwargs": kwargs
    })

    return InlineKeyboardButton(text, callback_data=callback_data)

@bot.callback_query_handler(func=lambda call: True)
async def callback_query(call):
    data = json.loads(call.data)

    func = FUNC_MAPPINGS[data["cmd"]]
    await func(
        call,
        *data["args"],
        #**data["kwargs"]
    )

    await bot.answer_callback_query(call.id)

async def reply_to(message_or_call: Message | CallbackQuery | None, *args, edit: bool = True, **kwargs):
    '''Reply func both compatible with message and call'''
    print(type(message_or_call))
    if type(message_or_call) == Message:
        return await bot.reply_to(message_or_call, *args, **kwargs)
    else:
        #await bot.answer_callback_query(message_or_call.id)
        if edit:
            try:
                return await bot.edit_message_text(chat_id=message_or_call.message.chat.id, message_id=message_or_call.message.id, *args, **kwargs)
            except:
                pass
        else:
            return await bot.reply_to(message_or_call.message, *args, **kwargs)

# File and media handling
async def default_file_handler(message: Message, file: File):
    if file.medium.media_type == "photo":
        await bot.reply_to(message, "Photo saved!")
    elif file.medium.media_type == "voice":
        await bot.reply_to(message, "Voice saved!")
    elif file.medium.media_type == "audio":
        await bot.reply_to(message, "Audio saved!")
    elif file.medium.media_type == "video":
        await bot.reply_to(message, "Video saved!")

_file_handler = default_file_handler

def set_file_handler(file_handler):
    global _file_handler
    _file_handler = file_handler

@bot.message_handler(content_types=['audio', 'photo', 'voice', 'video'])
async def media_handler(message: Message):
    print(message)

    if message.content_type == "photo":
        file_data = message.photo[-1]
        file_name = file_data.file_unique_id + ".jpg"

    elif message.content_type == "voice":
        file_data = message.voice
        file_name = file_data.file_unique_id + ".ogg"

    elif message.content_type == "audio":
        file_data = message.audio
        file_name = file_data.file_unique_id + ".ogg"

    elif message.content_type == "video":
        file_data = message.video
        file_name = file_data.file_unique_id + ".mp4"

    if message.caption and (medium_with_same_name := data.get_medium(message.caption, message.content_type)):
        medium_with_same_name.set_name(None)
        
    if not (medium := data.get_medium_by_file_name(file_name)):
        medium = data.create_medium(message.content_type, file_name, message.caption)
    elif message.caption:
        medium.set_name(message.caption)

    file = File(medium)

    if not file.exists():
        file_info = await bot.get_file(file_data.file_id)
        file_bytes = await bot.download_file(file_info.file_path)

        with open(file.path, "wb") as f:
            f.write(file_bytes)

    await _file_handler(message, file)

# Text handling
""" async def default_message_handler(message: Message):
    pass

_message_handler = default_message_handler

def set_message_handler(message_handler):
    global _message_handler
    _message_handler = message_handler """

@bot.message_handler(content_types=['text'], func=lambda message: message.reply_to_message is not None)
async def text_handler(message: Message):
    #await _message_handler(message)

    if message.reply_to_message:
        match media_type := message.reply_to_message.content_type:
            case "photo":
                medium = data.get_medium_by_file_name(message.reply_to_message.photo[-1].file_unique_id + ".jpg", "photo")
            case "audio":
                medium = data.get_medium_by_file_name(message.reply_to_message.audio.file_unique_id + ".ogg", "audio")
            case "voice":
                medium = data.get_medium_by_file_name(message.reply_to_message.voice.file_unique_id + ".ogg", "voice")
            case "voice":
                medium = data.get_medium_by_file_name(message.reply_to_message.video.file_unique_id + ".mp4", "video")
            case _:
                return

        if not medium:
            medium = await media_handler(message.reply_to_message)

        if medium_same_name := data.get_medium((medium_name := message.text), media_type):
            medium_same_name.set_name(None)

        medium.set_name(medium_name)
        await reply_to(message, f"Medium name set to '{medium_name}'")

""" @command_handler("auth_this_chat", show=False, owner_only=True)
async def auth_this_chat(message: Message, level: str | int | Levels = Levels.BASIC):
    level = level if type(level) == int else (int(level) if level.isdigit() else Levels[level.upper()].value) if (type(level) == str) else level.value
    chat_data = data.get_chat(message.chat.id)
    chat_data.set_level(level)
    await reply_to(message, f"Chat level set to {Levels(level).name}") """

get_level = lambda level: Levels(level) if type(level) == int else (Levels(int(level)) if level.isdigit() else Levels[level.upper()]) if (type(level) == str) else level

@command_handler("set_chat_level", show=False, owner_only=True)
async def set_chat_level(message_or_call: Message | CallbackQuery, level: str | int | Levels, chat_id: str | int | None = None):
    level = get_level(level)

    chat = await bot.get_chat(chat_id) if chat_id else (message_or_call.chat if type(message_or_call) == Message else message_or_call.message.chat)
    chat_data = data.get_chat(chat.id)

    chat_data.set_level(level)
    await reply_to(message_or_call, f"Chat '{chat.title or chat.first_name}' level set to {Levels(level).name}")

@command_handler("accept_chat_auth_request", show=False, owner_only=True, level=Levels.UNAUTHORIZED)
async def accept_chat_auth_request(call: CallbackQuery, level: str | int | Levels, chat_id: str | int):
    level = get_level(level)

    await set_chat_level(call, level, chat_id)

    chat = await bot.get_chat(chat_id)
    await bot.send_message(chat.id, f"Your auth request has been {"accepted!" if level > Levels.UNAUTHORIZED else "denied."}\nThis chat level is now {level.name}")


@command_handler("send_chat_auth_request", show=False, level=Levels.UNAUTHORIZED)
async def send_chat_auth_request(message_or_call: Message | CallbackQuery):
    requester_chat = message_or_call.chat if type(message_or_call) == Message else message_or_call.message.chat

    for owner_data in (user_data for user_data in data.users if user_data.is_owner):
        reply_markup = InlineKeyboardMarkup([[FuncInlineKeyboardButton(level.name, accept_chat_auth_request, level.value, requester_chat.id)] for level in Levels])
        await bot.send_message(owner_data.tg_id, f"Chat '{requester_chat.first_name}' requested authorization.\nChoose its level below:", reply_markup=reply_markup)

    await reply_to(message_or_call, "An auth request has been sent to the owner(s) of the bot.\nI'll warn you when it gets reviewed")

get_chat_name = lambda tg_chat: tg_chat.title or tg_chat.first_name #f"'{(tg_chat.title or tg_chat.first_name)}'"
get_user_name = lambda tg_user: f"@{tg_user.username}" if tg_user.username else tg_user.first_name or tg_user.title #get_chat_name(tg_user)


@command_handler("settings", description="Bot settings", show=False, owner_only=True)
async def settings(message_or_call: Message | CallbackQuery, menu: str = "main", *args):
    print(args)
    match menu:
        case "main":
            text = "⚙️ Settings:"
            reply_markup = InlineKeyboardMarkup([
                [FuncInlineKeyboardButton(f"🤖 Commands ({len(FUNC_MAPPINGS)})", settings, "commands")],
                [FuncInlineKeyboardButton(f"💬 Chats ({len(data.chats)})", settings, "chats")],
                [FuncInlineKeyboardButton(f"👥 Users ({len(data.users)})", settings, "users")]])
        case "chats":
            text = "💬 Chats:"
            buttons = []
            for chat in data.chats:
                tg_chat = await bot.get_chat(chat.tg_id)
                buttons.append([FuncInlineKeyboardButton(get_chat_name(tg_chat), settings, "chat", chat.id)])
            buttons.append([FuncInlineKeyboardButton("< Settings", settings)])
            reply_markup = InlineKeyboardMarkup(buttons)
        case "users":
            text = "👥 Users:"
            buttons = []
            for user in data.users:
                tg_user = await bot.get_chat(user.tg_id)
                buttons.append([FuncInlineKeyboardButton(f"{"👑 " if user.is_owner else ""}{get_user_name(tg_user)}", settings, "user", user.id)])
            buttons.append([FuncInlineKeyboardButton("< Settings", settings)])
            reply_markup = InlineKeyboardMarkup(buttons)
        case "commands":
            text = "🤖 Commands:"
            buttons = [[FuncInlineKeyboardButton(command.name, settings, "command", command.id)] for command in data.commands]# if command.show]
            buttons.append([FuncInlineKeyboardButton("< Settings", settings)])
            reply_markup = InlineKeyboardMarkup(buttons)
        case "chat":
            chat = data.get_chat_by_id(args[0] if args else 0)
            tg_chat = await bot.get_chat(chat.tg_id)

            if len(args) > 1:
                match args[1]:
                    case "delete":
                        ...
                    case _:
                        chat.set_level(int(args[1]) if (type(args[1]) == int) or args[1].isnumeric() else Levels[args[1]])

            text = f"💬 Chat '{get_chat_name(tg_chat)}':"
            buttons = [[FuncInlineKeyboardButton(f"✔ {level.name}" if level == chat.level else level.name, settings, "chat", chat.id, level.value)] for level in Levels]
            buttons.append([FuncInlineKeyboardButton("Delete", settings, "chat", chat.id, "delete")])
            buttons.append([FuncInlineKeyboardButton("< Chats", settings, "chats")])
            reply_markup = InlineKeyboardMarkup(buttons)
        case "user":
            user = data.get_user_by_id(args[0] if args else 0)
            tg_user = await bot.get_chat(user.tg_id)

            if len(args) > 1:
                match args[1]:
                    case "delete":
                        ...
                    case _:
                        user.set_level(int(args[1]) if (type(args[1]) == int) or args[1].isnumeric() else Levels[args[1]])

            text = f"{"👑" if user.is_owner else "👤"} User {get_user_name(tg_user)}:"
            buttons = [[FuncInlineKeyboardButton(f"✔ {level.name}" if level == user.level else level.name, settings, "user", user.id, level.value)] for level in Levels]
            buttons.append([FuncInlineKeyboardButton("Delete", settings, "user", user.id, "delete")])
            buttons.append([FuncInlineKeyboardButton("< Users", settings, "users")])
            reply_markup = InlineKeyboardMarkup(buttons)
        case "command":
            if not args:
                return
            
            command = data.get_command_by_id(args[0]) if type(args[0]) == int else data.get_command(args[0])

            if len(args) > 1:
                match args[1]:
                    case "available":
                        command.set_availablity(not command.is_available)
                    case _:
                        command.set_level(int(args[1]) if (type(args[1]) == int) or args[1].isnumeric() else Levels[args[1]])
                """ match args[1]:
                    case "delete":
                        ...
                    case _:
                        command.set_level(args[2] if type(args[2]) == int else Levels[args[2]]) """

            text = f"🤖 Command /{command.name}:\n{command.description or "(no description)"}"
            buttons = [[FuncInlineKeyboardButton(f"✔ {level.name}" if level == command.level else level.name, settings, "command", command.id, level.value)] for level in Levels]
            buttons.append([FuncInlineKeyboardButton("Available ✔️" if command.is_available else "Unavailable ❌", settings, "command", command.id, "available")])
            buttons.append([FuncInlineKeyboardButton("< Commands", settings, "commands")])
            reply_markup = InlineKeyboardMarkup(buttons)
        


    await reply_to(message_or_call, text, reply_markup=reply_markup)




async def start():
    await bot.set_my_commands([BotCommand(cmd.name, cmd.description) for cmd in data.commands if cmd.show])
    await bot.polling()

def run():
    asyncio.run(start())