from agent import HRPolicyAssistant
assistant= HRPolicyAssistant()
if __name__ == "__main__":
    question = input("user(type your question):")
    response = assistant.get_response(question)
    print(f"AGENT: {response}")

