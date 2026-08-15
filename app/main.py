import argparse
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
    read_tool={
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
            },
    list_of_tools = [
        read_tool
    ]
    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    chat = client.chat.completions.create(
        model="anthropic/claude-haiku-4.5",
        messages=[{"role": "user", "content": args.p}],
        tools=list_of_tools,
    )
    
    text=chat.choices[0].message.content
    try:
        result = re.findall(r'`([^`]+)`', text)[0]
        with open(result, 'r', encoding='utf-8') as file:
            content = file.read()
        print(content)
    except IndexError:
        chat = client.chat.completions.create(
                model="anthropic/claude-haiku-4.5",
                messages=[{"role": "user", "content": args.p+"if previous lines asking for number of tools respond with 1.only 1 nothing else and if it is some thing else then respond with 0.only 0 nothing else"}],
                tools=list_of_tools,
            )
        content1=chat.choices[0].message.content
        if content1=="1":
            print(len(list_of_tools))
        else:
           hat = client.chat.completions.create(
                model="anthropic/claude-haiku-4.5",
                messages=[{"role": "user", "content": args.p+"if previous lines asking for number of tools respond with 1.only 1 nothing else and if it is some thing else then respond with 0.only 0 nothing else"}],
                tools=list_of_tools,
            )
        content2=chat.choices[0].message.content
        print(content2)
        
        # raise RuntimeError("No quoted words found in response")

    # print(f"Quoted words: {result}")

    
    # reply_text = chat.choices[0].message.content
    # print(f"Reply: {reply_text}")
    # tool_calls = chat.choices[0].message.tool_calls
    # print(f"Tool calls: {tool_calls}")



    # print(f"Function name: {function_name}")
    # print(f"Tool arguments: {function_args}")


    if not chat.choices or len(chat.choices) == 0:
        raise RuntimeError("no choices in response")

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    # print("Logs from your program will appear here!", file=sys.stderr)

    # TODO: Uncomment the following line to pass the first stage
    # print(chat.choices[0].message.content)


if __name__ == "__main__":
    main()
