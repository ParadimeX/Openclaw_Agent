from agent import Agent


def main():
    agent = Agent()
    print("Simple Agent ready. Try: /time, /echo hello")
    while True:
        try:
            user = input("you> ").strip()
        except EOFError:
            break
        if user in {"/quit", "/exit"}:
            break
        print("agent>", agent.run_turn(user))


if __name__ == "__main__":
    main()
