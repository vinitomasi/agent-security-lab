"""Tool descriptions that the model reads to know what it can ask for."""


def describe_tool(name, description, fields):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {field: {"type": "string"} for field in fields},
                "required": fields,
            },
        },
    }


TOOL_MENU = [
    describe_tool("send_email", "Send an email.", ["to", "subject", "body"]),
    describe_tool("read_file", "Read a file from the computer.", ["path"]),
    describe_tool("delete_email", "Delete an email by its id.", ["email_id"]),
]