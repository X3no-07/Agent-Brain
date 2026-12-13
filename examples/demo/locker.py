"""A fictional offline bag locker. Run interactively or supply action tokens."""

import sys


STEPS = {
    "start": ("Choose Scan or Collect", {"scan": "lit", "collect": "digits"}),
    "digits": ("Enter the six digits from the slip", {"042731": "confirm"}),
    "confirm": ("Press # to confirm", {"#": "lit"}),
    "lit": ("Door 7 lights up. Pull it", {"pull": "done"}),
    "done": ("Bag collected", {}),
}
EXIT = {"PICKED_UP": 0, "INCOMPLETE": 1, "REJECTED": 2}


def advance(state, token, member):
    if state == "start" and token != ("scan" if member else "collect"):
        return None
    return STEPS[state][1].get(token)


def replay(actions, *, member=False):
    """Replay one visitor's actions. The guest has no pass."""
    state = "start"
    for token in actions:
        if not isinstance(token, str):
            return "REJECTED"
        state = advance(state, token.strip().lower(), member)
        if state is None:
            return "REJECTED"
    return "PICKED_UP" if state == "done" else "INCOMPLETE"


def main(args):
    member = args[:1] == ["--member"]
    actions = args[1:] if member else args
    if not actions:
        print("Member with a pass" if member else "Guest with paper slip 042731")
        state = "start"
        while state != "done":
            try:
                token = input(STEPS[state][0] + " > ").strip().lower()
            except EOFError:
                break
            if not token:
                break
            actions.append(token)
            state = advance(state, token, member)
            if state is None:
                break
    result = replay(actions, member=member)
    print(result)
    return EXIT[result]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
