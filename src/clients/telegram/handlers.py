from telethon import events


async def incoming(event: events.NewMessage.Event):
    sender = await event.get_sender()
    print(sender.username, event.message.text)
