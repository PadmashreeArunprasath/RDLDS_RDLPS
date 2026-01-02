import subprocess
import threading
import time


# Run keylogger.py in background
subprocess.Popen(["python", "C:/Users/tauru/Downloads/DLDS_DLPS/keylogger/keylog.py"])

def repeat_function():
    print(f"Function called at {time.strftime('%H:%M:%S')}")
    # Open the file in read mode
    with open("C:/Users/tauru/Downloads/DLDS_DLPS/keylogger/keylog.txt", "r") as file:
        content = file.read()

    # Print the contents
    print("Keylog Contents:\n")
    print(content)
    threading.Timer(10.0, repeat_function).start()

# Start the repeating function
repeat_function()

# Keep the main thread alive
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Stopped by user.")

