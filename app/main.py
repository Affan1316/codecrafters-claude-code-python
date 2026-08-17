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
    write_tool = {
        "type": "function",
        "function": {
            "name": "Write",
            "description": "Write content to a file",
            "parameters": {
                "type": "object",
                "required": ["file_path", "content"],
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "The path of the file to write to",
                    },
                    "content": {
                        "type": "string",
                        "description": "The content to write to the file",
                    },
                },
            },
        },
    }
    def write_to_file(file_path: str, content: str) -> None:
        try:
            # 'w' mode creates the file if missing, or overwrites it if it exists
            with open(file_path, "w", encoding="utf-8") as file:
                file.write(content)
            print("File written successfully.")
        except IOError as e:
            print(f"An error occurred: {e}")
    list_of_tools = [read_tool, write_tool]

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    messages = [
        {
            "role": "system",
            "content": """You are a helpful assistant with access to both Read and Write tools.
You MUST use the Read tool to read files and the Write tool to write to files.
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
            if (tool_name_needed_to_be_called == "Read"):
                try:
                    with open(tool_arguments_needed_to_be_passed_file_path, "r") as f:
                        file_contents = f.read()
                except FileNotFoundError:
                    print("File not found.")
                except IOError as e:
                    print(f"An error occurred while reading the file: {e}")
            else:
                tool_arguments_needed_to_be_passed_content = (
                                            tool_arguments_needed_to_be_passed["content"]
                                        )
                write_to_file(tool_arguments_needed_to_be_passed_file_path,tool_arguments_needed_to_be_passed_content)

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
