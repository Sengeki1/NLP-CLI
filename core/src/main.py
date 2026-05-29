"""
ROBO-CLI — A stylish terminal interface with ASCII robot, loading animations,
Train mode and Session (chat) mode.

Usage:
    python robot_cli.py
"""

from settings import *
from nlp import train, session

# ── ANSI color helpers ────────────────────────────────────────────────────────

class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    BLINK   = "\033[5m"

    # Foreground
    BLACK   = "\033[30m"
    RED     = "\033[31m"
    GREEN   = "\033[32m"
    YELLOW  = "\033[33m"
    BLUE    = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN    = "\033[36m"
    WHITE   = "\033[37m"

    # Bright foreground
    BRED    = "\033[91m"
    BGREEN  = "\033[92m"
    BYELLOW = "\033[93m"
    BBLUE   = "\033[94m"
    BMAGENTA= "\033[95m"
    BCYAN   = "\033[96m"
    BWHITE  = "\033[97m"

    # Background
    BG_BLACK  = "\033[40m"
    BG_CYAN   = "\033[46m"
    BG_BLUE   = "\033[44m"

def c(color: str, text: str) -> str:
    return f"{color}{text}{C.RESET}"

# ── ASCII Robot ───────────────────────────────────────────────────────────────

ROBOT_LINES = [
    (C.BBLUE,    "        ╔══════════════╗        "),
    (C.BBLUE,    "        ║  ◉  R·BOT  ◉ ║        "),
    (C.BBLUE,    "        ╚══════╤═══════╝        "),
    (C.CYAN,     "      ╔════════╧════════╗      "),
    (C.CYAN,     "      ║  ╔══╗  ▄▄  ╔══╗ ║      "),
    (C.BWHITE,   "      ║  ║██║ ████ ║██║ ║      "),
    (C.CYAN,     "      ║  ╚══╝  ▀▀  ╚══╝ ║      "),
    (C.CYAN,     "      ║   ┌──────────┐   ║      "),
    (C.BGREEN,   "      ║   │▓░░░░░░░▓│   ║      "),
    (C.CYAN,     "      ║   └──────────┘   ║      "),
    (C.CYAN,     "      ╚══════════════════╝      "),
    (C.BBLUE,    "    ╔═╗  ╔════════════╗  ╔═╗    "),
    (C.BBLUE,    "    ║ ╠══╣ ▒▒▒▒▒▒▒▒▒▒ ╠══╣ ║    "),
    (C.BBLUE,    "    ║ ║  ╚════════════╝  ║ ║    "),
    (C.BBLUE,    "    ╚═╝                  ╚═╝    "),
    (C.CYAN,     "          ╔════════╗            "),
    (C.CYAN,     "        ╔═╩══════════╩═╗        "),
    (C.BCYAN,    "        ║  ░░░░░░░░░░  ║        "),
    (C.CYAN,     "        ╚═════════════╝        "),
    (C.BBLUE,    "         ╔══╗      ╔══╗         "),
    (C.BBLUE,    "         ║▓▓║      ║▓▓║         "),
    (C.BBLUE,    "         ╚══╝      ╚══╝         "),
]

def print_robot():
    print()
    for color, line in ROBOT_LINES:
        print(f"  {color}{line}{C.RESET}")
    print()

# ── Banner ────────────────────────────────────────────────────────────────────

def print_banner():
    print_robot()
    title = "N L P · B O T   C L I"
    sub   = "[ Natural Language Processing Terminal v2.0 ]"
    print(c(C.BOLD + C.BCYAN,  f"  {'':>5}{title:^30}"))
    print(c(C.DIM  + C.BWHITE, f"  {'':>5}{sub:^30}"))
    print()
    print(c(C.DIM, "  " + "─" * 38))
    print()

# ── Spinner / Loader ──────────────────────────────────────────────────────────

_SPINNER_FRAMES = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
_PULSE_FRAMES   = ["▏","▎","▍","▌","▋","▊","▉","█","▉","▊","▋","▌","▍","▎","▏"]

class Loader:
    """
    Context-manager spinner.

    with Loader("Training model"):
        time.sleep(3)
    """

    def __init__(self, message: str = "Processing", style: str = "spinner"):
        self.message = message
        self.style   = style
        self._stop   = threading.Event()
        self._thread = None

    def _spin(self):
        frames = _SPINNER_FRAMES if self.style == "spinner" else _PULSE_FRAMES
        for frame in itertools.cycle(frames):
            if self._stop.is_set():
                break
            sys.stdout.write(
                f"\r  {c(C.BGREEN, frame)}  "
                f"{c(C.BYELLOW, self.message)}"
                f"{c(C.DIM, '...')}   "
            )
            sys.stdout.flush()
            time.sleep(0.08)

    def __enter__(self):
        self._stop.clear()
        self._thread = threading.Thread(target=self._spin, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *_):
        self._stop.set()
        self._thread.join()
        sys.stdout.write(
            f"\r  {c(C.BGREEN, '✔')}  "
            f"{c(C.BWHITE, self.message)}"
            f"{c(C.BGREEN, ' — done')}        \n"
        )
        sys.stdout.flush()


def progress_bar(message: str, duration: float = 2.0, width: int = 28):
    """Animated progress bar that fills over `duration` seconds."""
    steps = width
    print()
    for i in range(steps + 1):
        filled  = "█" * i
        empty   = "░" * (steps - i)
        pct     = int(i / steps * 100)
        bar     = f"{c(C.BGREEN, filled)}{c(C.DIM, empty)}"
        sys.stdout.write(
            f"\r  {c(C.BYELLOW, message)}  [{bar}{c(C.BWHITE, f'] {pct:>3}%')}  "
        )
        sys.stdout.flush()
        time.sleep(duration / steps)
    print()
    print()

# ── Menu ──────────────────────────────────────────────────────────────────────

def print_menu():
    print(c(C.BOLD + C.BCYAN, "  ┌─ MAIN MENU " + "─" * 24 + "┐"))
    print(c(C.BWHITE,         "  │                                     │"))
    print(
        "  │  " +
        c(C.BGREEN,  "  [1]") +
        c(C.BWHITE,  "  Train      ") +
        c(C.DIM,     "— run training routine      ") +
        c(C.BCYAN,   "│")
    )
    print(
        "  │  " +
        c(C.BMAGENTA,"  [2]") +
        c(C.BWHITE,  "  Session    ") +
        c(C.DIM,     "— chat with the bot         ") +
        c(C.BCYAN,   "│")
    )
    print(
        "  │  " +
        c(C.BRED,    "  [q]") +
        c(C.BWHITE,  "  Quit                                ") +
        c(C.BCYAN,   "│")
    )
    print(c(C.BWHITE,         "  │                                     │"))
    print(c(C.BOLD + C.BCYAN, "  └" + "─" * 37 + "┘"))
    print()

# ── TRAIN mode ────────────────────────────────────────────────────────────────

def default_train_fn():
    """
    Placeholder training routine. Replace this with your real logic.
    Receives no arguments and should do its work synchronously.
    """
    steps = [
        ("Initializing layers",          0.6),
        ("Loading dataset",              0.8),
        ("Preprocessing samples",        0.7),
        ("Computing embeddings",         0.9),
        ("Updating weights",             0.7),
        ("Validating confidence",        0.5),
        ("Saving checkpoint",            0.4),
    ]
    for label, dur in steps:
        with Loader(label):
            time.sleep(dur)

    train()

    progress_bar("Finalizing training", duration=1.5)


def run_train(train_fn: Callable = default_train_fn):
    print()
    print(c(C.BOLD + C.BGREEN, "  ══ TRAIN MODE ══"))
    print(c(C.DIM, "  Starting training pipeline...\n"))
    train_fn()
    print(c(C.BGREEN + C.BOLD, "  ✔  Training complete!"))
    print()

# ── SESSION mode ─────────────────────────────────────────────────────────────

def default_bot_fn(user_input: str) -> str:
    """
    Placeholder bot logic. Replace with your real inference call.
    Receives the user's message and returns the bot's reply string.
    Simulate a small delay to show the loader in action.
    """
    time.sleep(random.uniform(0.4, 1.2))
    return (
        f"[Bot echo] You said: '{user_input}'. "
        "(Replace default_bot_fn with your real model call.)"
    )


def print_session_hint():
    print(c(C.DIM, "  Type your message and press Enter."))
    print(c(C.DIM, "  Commands: ") + c(C.BRED, ":q") + c(C.DIM, " quit  |  ") +
          c(C.BRED, ":a") + c(C.DIM, " audio  |  ") + 
          c(C.RED, ":m") + c(C.CYAN, " mute  |  ") +
          c(C.BYELLOW, ":c") + c(C.DIM, " clear screen\n"))


def run_session(bot_fn: Callable[[str], str] = default_bot_fn):
    print()
    print(c(C.BOLD + C.BMAGENTA, "  ══ SESSION MODE ══"))
    print_session_hint()

#     chat_id = -1003757472089
#     input_queue = []
#     reply_queue = []

#     def listen_for_messages():
#         @app_client.on_message(filters.chat(chat_id))
#         def handler(client, message):
#             print(f"\r\033[K 📩: {message.text}")
#             print(c(C.BYELLOW, "  You ▶ ") + C.BWHITE, end="", flush=True)

#             response: list[str] = []
#             def _fetch():
#                 response.append(session(message.text))

#             t = threading.Thread(target=_fetch, daemon=True)
#             with Loader("R·Bot is thinking"):
#                 t.start()
#                 t.join()

#             reply_queue.append(response[0] if response else "…")

#         stop_event.wait()

#     def input_thread():
#         while True:
#             raw = input(c(C.BYELLOW, "  You ▶ ") + C.BWHITE)
#             if raw.strip():
#                 input_queue.append(raw)

#     with app_client: 
#         # start before the loop
#         thread = threading.Thread(target=listen_for_messages, daemon=True)
#         thread.start()

#         thread_input = threading.Thread(target=input_thread, daemon=True)
#         thread_input.start()
    audio_toggle = False
    while True:
        try:
            # if reply_queue:
            #     reply = reply_queue.pop(0)
            #     app_client.send_message(chat_id, reply)
            #     continue
            
            # if not input_queue:
            #     time.sleep(0.1)  # avoid CPU spinning
            #     continue

            # raw = input_queue.pop(0)
            raw = input(c(C.BYELLOW, "  You ▶ ") + C.BWHITE)
            if not raw.strip():
                continue

            user_input = raw.strip()

            # ── short commands ────────────────────────────────────────────
            if user_input.lower() in (":q", ":quit", "exit", "quit"):
                print(c(C.BRED, "\n  Closing session...\n"))
                break

            if user_input.lower() in (":c", ":clear"):
                print("\033c", end="")
                print_banner()
                print(c(C.BOLD + C.BMAGENTA, "  ══ SESSION MODE ══"))
                print_session_hint()
                continue

            if user_input.lower() in (":a", ":audio"):
                audio_toggle = True
                continue
            
            if user_input.lower() in (":m", ":mute"):
                audio_toggle = False
                continue

            if not user_input:
                continue

            # ── send user message ─────────────────────────────────────────
            # app_client.send_message(chat_id, user_input)

            # ── call the bot with a spinner ────────────────────────────────
            response: list[str] = []

            def _fetch():
                response.append(session(user_input))

            t = threading.Thread(target=_fetch, daemon=True)
            # with Loader("\n R·Bot is thinking"):
            t.start()
            t.join()

            reply = response[0] if response else "…"
            # app_client.send_message(chat_id, reply)

            print(f"\n  {c(C.BCYAN, 'R·Bot ▶')} {c(C.BWHITE, reply)}\n")

            if (audio_toggle):
                engine = pyttsx3.init()
                engine.setProperty('rate', 150)  # Speed of speech
                engine.setProperty('volume', 1.0) # Volume (0.0 to 1.0)
                engine.say(reply)
                engine.runAndWait()
                engine.stop()
                del engine

        except (EOFError, KeyboardInterrupt):
            print()
            break

# ── Main loop ─────────────────────────────────────────────────────────────────

def main(
    train_fn: Callable = default_train_fn,
    bot_fn:   Callable[[str], str] = default_bot_fn,
):
    """
    Entry point.  Pass your own callables:

        main(
            train_fn = my_training_routine,
            bot_fn   = my_chat_model,
        )
    """
    print("\033c", end="")  # clear terminal
    print_banner()

    while True:
        print_menu()

        try:
            choice = input(c(C.BWHITE, "  Select ▶ ")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            choice = "q"

        if choice in ("1", "train"):
            run_train(train_fn)

        elif choice in ("2", "session"):
            run_session(bot_fn)

        elif choice in ("q", "quit", "exit", ":q"):
            print()
            print(c(C.BCYAN, "  ┌" + "─" * 24 + "┐"))
            print(c(C.BCYAN, "  │") + c(C.BWHITE, "  Goodbye. Stay neural.  ") + c(C.BCYAN, "  │"))
            print(c(C.BCYAN, "  └" + "─" * 24 + "┘\n"))
            sys.exit(0)

        else:
            print(c(C.BRED, f"\n  Unknown command: '{choice}'\n"))


# ── Run ───────────────────────────────────────────────────────────────────────
main()