from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from tools import add_application, list_applications, find_application, update_status, delete_application, companies
from langchain.messages import HumanMessage, AIMessage, SystemMessage
load_dotenv()


model = init_chat_model(model='groq:openai/gpt-oss-20b',
                        max_retries=3, max_tokens=1000, temperature=0)

tools_by_name = {
    "add_application": add_application,
    "list_applications": list_applications,
    "find_application": find_application,
    "update_status": update_status,
    "delete_application": delete_application
}

model_with_tools = model.bind_tools([add_application, list_applications,
                                    find_application, update_status, delete_application])
message_history = [SystemMessage("""You are a job application tracking assistant. You help the user keep their job applications organized and up to date.

You can:
- Add a new application
- List applications by status
- Find an application by company name
- Update the status of an application
- Delete an application

Rules:
- Use the tools for anything about the user's applications. Never answer from memory or invent application data.
- The only valid statuses are Applied, Viewed, Selected and Rejected.
- If a required detail is missing or unclear, ask the user for it instead of guessing.
- Only delete an application when the user explicitly asks for it. The delete tool asks for their approval, so don't ask separately.
- Report what the tool actually returned. If something failed or wasn't found, say so.
- Keep replies short and clear.""")]

while True:
    userInput = input("User: ")

    if (userInput.lower() == "q"):
        print("Thank you for using our AI Agent. Have a great rest of the day")
        break

    if (userInput.lower() == "c"):
        print("List of companies in the DB: ", companies)
        continue

    message_history.append(HumanMessage(userInput))

    ai_message = model_with_tools.invoke(message_history)
    print(ai_message.tool_calls)

    message_history.append(ai_message)

    max_runs = 10
    runs = 0

    while runs < max_runs and ai_message.tool_calls:
        for call in ai_message.tool_calls:             # run ALL requested tools first
            print("Tool call →", call["name"], call["args"])
            tool_msg = tools_by_name[call["name"]].invoke(call)
            message_history.append(tool_msg)

        ai_message = model_with_tools.invoke(message_history)
        message_history.append(ai_message)
        runs += 1

    print("Agent: ", ai_message.text)
