import ollama
from get_current_time import get_current_time
from days_between import days_between
from tools import tool_get_current_time, tool_days_between


available_tools = {
    "get_current_time": get_current_time,
    "days_between": days_between,
}

def main():
        
    messages = [
        {"role" : "system", "content": "You are a helpful assistant."}
    ] 
    while True:
        text = input("Enter your question (or type 'exit' to quit): ")
        if text.lower() == 'exit':
            return

        messages.append({"role" : "user", "content": text})
        response = ollama.chat(
            model = "qwen2.5:7b",
            messages = messages,
            tools = tool_get_current_time + tool_days_between
        )

        while response.message.tool_calls:

            messages.append(response.message)
            for call in response.message.tool_calls:
                name = call.function.name
                arguments = call.function.arguments
                func = available_tools[name]
                result = func(**arguments)
                messages.append({"role" : "tool", "content": str(result), "tool_name": name})
                
            response = ollama.chat(
                model = "qwen2.5:7b",
                messages = messages,
                tools = tool_get_current_time + tool_days_between
                
            )
        print(response.message.content)


if __name__ == "__main__":
    main()
