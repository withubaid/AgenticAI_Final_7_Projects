from agent import run_agent


if __name__ == "__main__":
    question = input("Enter your question: ")

    answer = run_agent(question)

    print("\nAnswer:")
    print(answer)