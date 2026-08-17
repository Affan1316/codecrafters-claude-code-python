import argparse
import json
import os
import sys
import re

from openai import OpenAI

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()
    read_tool = {
        "type": "function",
        "function": {
            "name": "Read",
            "description": "Read and return the contents of a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "The path to the file to read",
                    }
                },
                "required": ["file_path"],
            },
        },
    }

    list_of_tools = [read_tool]

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    messages = [
        {
            "role": "system",
            "content": """You are a helpful assistant with access to a Read tool. 
You MUST use the Read tool to read the README.md file.
When asked to read a file or determine information from a file, you MUST call the Read tool with the file_path parameter.
Do NOT attempt to generate or guess the contents - always use the Read tool.""",
        },
        {
            "role": "user",
            "content": f"{args.p}",
        },
    ]
    # print(f"Messages: {messages}")
    while True:
        chat = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages=messages,
            tools=list_of_tools,
            tool_choice="auto",
        )
        reponse_from_LLM = chat.choices[0].message
        tool_calls_pending = reponse_from_LLM.tool_calls
        user_readable_content_reponse_from_LLM = reponse_from_LLM.content
        # print(f"User-readable content: {user_readable_content_reponse_from_LLM}")
        if not tool_calls_pending:
            # print("No tool calls pending, printing the response from LLM...")
            print(user_readable_content_reponse_from_LLM)
            return
        else:
            # print("Need to call tool, calling tool now...")
            tool_function_info = tool_calls_pending[0].function
            tool_name_needed_to_be_called = tool_function_info.name
            tool_arguments_needed_to_be_passed = json.loads(
                tool_function_info.arguments
            )
            tool_arguments_needed_to_be_passed_file_path = (
                tool_arguments_needed_to_be_passed["file_path"]
            )
            tool_call_id = tool_calls_pending[0].id
            messages.append(
                {
                    "role": "assistant",
                    "content": user_readable_content_reponse_from_LLM,
                    "tool_calls": tool_calls_pending,
                }
            )
            # print(f"Messages: {messages}")
            with open(tool_arguments_needed_to_be_passed_file_path, "r") as f:
                file_contents = f.read()
            # print(f"File contents: {file_contents}")
            messages.append(
                {
                    "role": "tool",
                    "name": tool_name_needed_to_be_called,
                    "content": file_contents,
                    "tool_call_id": tool_call_id,
                }
            )
            # print(f"Messages: {messages}")

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    # print("Logs from your program will appear here!", file=sys.stderr)

    # TODO: Uncomment the following line to pass the first stage
    # print(chat.choices[0].message.content)


if __name__ == "__main__":
    main()
