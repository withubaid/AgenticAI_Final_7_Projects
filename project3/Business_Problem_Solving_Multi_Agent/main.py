from graph import run_multi_agent


if __name__ == "__main__":
    task = input("Enter your problem: ")

    result = run_multi_agent(task)

    print("\nFINAL ANSWER:")
    print(result["final_answer"])