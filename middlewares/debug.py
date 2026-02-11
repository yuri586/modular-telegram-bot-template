
#pprint(event.model_dump(), width=120)

from aiogram import BaseMiddleware
from aiogram.types import Update


class DebugUpdateMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: Update, data):

        def header():
            print("\n" + "=" * 50)
            print(f"UPDATE ID: {event.update_id}")

        def footer():
            print("=" * 50)

        # 1) Сообщения (включая редактированные и посты)
        msg = event.message or event.edited_message or event.channel_post or event.edited_channel_post
        if msg:
            header()
            print(f"CHAT: {msg.chat.type} | chat_id={msg.chat.id}")

            sender_chat = getattr(msg, "sender_chat", None)

            if msg.from_user:
                u = msg.from_user
                print(f"FROM: user_id={u.id} @{u.username} | is_bot={u.is_bot}")
            elif sender_chat is not None:
                print(f"FROM: sender_chat_id={sender_chat.id} | title={sender_chat.title!r}")
            else:
                print("FROM: <none>")


            content = msg.text if msg.text is not None else msg.caption
            print(f"CONTENT: {content!r}")

            # кратко про тип контента
            kind = []
            if msg.photo: kind.append("photo")
            if msg.video: kind.append("video")
            if msg.document: kind.append("document")
            if msg.voice: kind.append("voice")
            if msg.sticker: kind.append("sticker")
            if kind:
                print(f"KIND: {', '.join(kind)}")

            footer()
            return await handler(event, data)

        # 2) Инлайн-кнопки
        cq = event.callback_query
        if cq:
            header()
            print(f"CALLBACK FROM: user_id={cq.from_user.id} @{cq.from_user.username}")
            print(f"DATA: {cq.data!r}")
            footer()
            return await handler(event, data)

        # 3) Остальное — хотя бы тип апдейта
        # чтобы видеть, что прилетает, даже если не обработал
        header()
        print(f"UPDATE KEYS: {[k for k, v in event.model_dump(exclude_none=True).items() if v is not None]}")
        footer()

        return await handler(event, data)


   
    