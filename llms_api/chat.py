from call_llm_api import llm

def main():
    while True:
        message = input("Enter your question (or type 'exit' to quit): ")
        if message.lower() == 'exit':
            break
        response = llm(message)
        print(response)

if __name__ == "__main__":
    main()