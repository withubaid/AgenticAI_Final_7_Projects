from agent import run_agent


if __name__ == "__main__":

    request = input("Enter communication request: ")

    result = run_agent(request)

    print("\nResult:")
    print(result)