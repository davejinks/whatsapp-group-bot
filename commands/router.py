COMMAND_HANDLERS = {}


def command(name):
    def decorator(func):
        COMMAND_HANDLERS[name] = func
        return func
    return decorator



def parse_command(text: str):
    text = text.strip()
    if not text.startswith("/"):
        return None, []


    parts = text[1:].split()
    if not parts:
        return None, []

    cmd_name = parts[0].lower()
    args = parts[1:]
    return cmd_name, args

def route_command(text: str, member, db) -> str | None:
    cmd_name, args = parse_command(text)

    if cmd_name is None:
        return None

    handler = COMMAND_HANDLERS.get(cmd_name)
    if handler is None:
        return f"Unknown command: /{cmd_name}. Try /help to see available commands."

    return handler(args, member, db)

@command("ping")
def handle_ping(args, member, db):
    return f"🏓 Pong, {member.name}! Router is working."