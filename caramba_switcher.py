import time
import subprocess
import signal
from pynput import keyboard
from pynput.keyboard import Key, Controller

# ---------------- signal  ---------------

def handle_exit(signum, frame):
    print(f"Received signal {signum}, exiting...")
    listener.stop()  # зупиняємо listener

signal.signal(signal.SIGINT, handle_exit)
signal.signal(signal.SIGTERM, handle_exit)

# ---------------- config ----------------

REQUIRED_SHIFTS = 3
TIME_WINDOW = 0.5  # seconds

# ----------------------------------------

kbd = Controller()

shift_count = 0
ctrl_pressed = False
last_shift_time = 0.0


def read_selection(selection: str) -> str:
    try:
        return subprocess.run(
            ["xclip", "-selection", selection, "-o"],
            capture_output=True,
            text=True,
            timeout=0.2
        ).stdout
    except Exception:
        return ""


def get_text() -> str:
    text = read_selection("primary")
    if text.strip():
        return text
    return read_selection("clipboard")


def set_clipboard(text: str):
    subprocess.run(
        ["xclip", "-selection", "clipboard"],
        input=text,
        text=True
    )

caramba_dict = {
        'q':'й',
        'w':'ц',
        'e':'у',
        'r':'к',
        't':'е',
        'y':'н',
        'u':'г',
        'i':'ш',
        'o':'щ',
        'p':'з',
        '[':'х',
        ']':'ї',
        '{':'Х',
        '}':'Ї',
        'a':'ф',
        's':'і',
        'd':'в',
        'f':'а',
        'g':'п',
        'h':'р',
        'j':'о',
        'k':'л',
        'l':'д',
        ';':'ж',
        "'":'є',
        'z':'я',
        'x':'ч',
        'c':'с',
        'v':'м',
        'b':'и',
        'n':'т',
        'm':'ь',
        ',':'б',
        '.':'ю',
        '@':'"',
        '"':'Є'
}
full_dict = {**caramba_dict, **{k.upper(): v.upper() for k, v in caramba_dict.items() if k.isalpha()}}

def transform(text: str) -> str:
    if len(text) > 300:
        return text
    return "".join(full_dict.get(char, char) for char in text)

def paste():
    kbd.press(Key.ctrl)
    kbd.press('v')
    kbd.release('v')
    kbd.release(Key.ctrl)


def reset_state():
    global shift_count, ctrl_pressed
    shift_count = 0
    ctrl_pressed = False


def on_press(key):
    global shift_count, ctrl_pressed, last_shift_time

    now = time.monotonic()

    # таймаут
    if now - last_shift_time > TIME_WINDOW:
        shift_count = 0

    if key is Key.ctrl_l:
        ctrl_pressed = True
        return

    if key is Key.shift_l and ctrl_pressed:
        shift_count += 1
        last_shift_time = now

        if shift_count >= REQUIRED_SHIFTS:
            text = get_text()
            if text.strip():
                new_text = transform(text)
                set_clipboard(new_text)
                paste()

            reset_state()


def on_release(key):
    global ctrl_pressed

    if key is Key.ctrl_l:
        ctrl_pressed = False

with keyboard.Listener(
    on_press=on_press,
    on_release=on_release
) as listener:
    listener.join()

