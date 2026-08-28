from agent import run_agent


if __name__ == "__main__":
    goal = input("Enter your goal: ")

    result = run_agent(goal)

    print("\nResult:")
    print(result)