"""Quick smoke test for the Agent scaffold.

Run:
  python demo_test.py

Expected:
  - prints a few agent interactions
  - exits with code 0
"""

from agent import Agent


def main() -> None:
    a = Agent()

    cases = [
        ("hello", "ok: hello"),
        ("/echo hi", "echo:"),
        ("/time", "time:"),
        ("another", "ok: another"),
    ]

    for user, must_contain in cases:
        out = a.run_turn(user)
        print(f"you> {user}")
        print(f"agent> {out}")
        print("-")
        assert must_contain in out, (user, out)

    # basic sanity on memory
    assert len(a.memory) >= 2 * len(cases)
    print("\nSMOKE_TEST_OK")


if __name__ == "__main__":
    main()
