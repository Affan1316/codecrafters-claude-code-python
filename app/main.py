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
    read_tool = (
        {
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
    )
    list_of_tools = [read_tool]

    def read(text :str ) -> tuple[str, str] | tuple[int, str]:
            try:
                result = re.findall(r"`([^`]+)`", text)[0]
                with open(result, "r", encoding="utf-8") as file:
                    content = file.read()
                # print(content)
                return (content, "tool")
            except IndexError:
                chat = client.chat.completions.create(
                    model="anthropic/claude-haiku-4.5",
                    messages=[
                        {
                            "role": "user",
                            "content": args.p
                            + "[disclaimer:if you asked about number of tools and dont know the number of tools, please say 'I don't know number of tools' instead of making up an answer.and if asked some thing else and you know the answer the do answer.]",
                        }
                    ],
                    tools=list_of_tools,
                )
                content1 = chat.choices[0].message.content
                if content1 == "I don't know number of tools":
                    # print(len(list_of_tools))
                    return (len(list_of_tools), "not tool")
                else:
                    # print(content1)
                    return (content1, "not tool")
    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    messages = []
    result=""
    messages = [{"role": "user", "content": args.p}]
    while True:
        print("messages:", messages)
        chat = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages=messages,
            tools=list_of_tools,
        )
        response = chat.choices[0].message
        text = response.content
        result, result_type = read(text)
        if result_type == "tool":
            print("result from tool call:", result)
            messages.append({"role": "tool", "tool_call_id":"", "content": result})
        else:
            # print(result)
            exit()    

        # text = chat.choices[0].message.content
        # messages.append({"role": "user", "content": text})
        # response = chat.choices[0]

        # 111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
        # tool_call_list = response.tool_calls
        # if tool_call_list is not None:
        #     print(text)
        #     print("didint exit an continue to next iteration of while loop")
        # else:
        #     print("exit because no tool call found in response")
        #     exit()

        # for tool_call in tool_call_list:
        #     result = read(text)
        #     print("result from tool call:", result)
        #     messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result})
        # print(result)    
# 11111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111
    # if not chat.choices or len(chat.choices) == 0:
    #     raise RuntimeError("no choices in response")

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    # print("Logs from your program will appear here!", file=sys.stderr)

    # TODO: Uncomment the following line to pass the first stage
    # print(chat.choices[0].message.content)


if __name__ == "__main__":
    main()
