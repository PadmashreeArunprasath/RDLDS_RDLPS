from flask import Flask, request, jsonify
from flask_cors import CORS
from keras._tf_keras.keras.preprocessing.sequence import pad_sequences
from keras._tf_keras.keras.models import load_model
import subprocess
import threading
import time
import pickle
import os

app = Flask(__name__)
CORS(app)


initializer = 0

with open('C:/Users/tauru/Downloads/DLDS_DLPS/keylogger/keylog.txt','w') as file:
    pass

model = load_model("C:/Users/tauru/Downloads/DLDS_DLPS/application/dist/client_trained_model01.h5")
with open("C:/Users/tauru/Downloads/DLDS_DLPS/application/dist/tokenizer01.pkl", "rb") as f:
    tokenizer = pickle.load(f)

prediction_status = {"prediction": None}  # global shared state

def predict_text(text):
    sequence = tokenizer.texts_to_sequences([text])
    padded = pad_sequences(sequence, maxlen=100)
    prediction = model.predict(padded)[0][0]
    if prediction >= 0.9:
        print(f'Sensitive data is detected : {text}')
        with open('C:/Users/tauru/Downloads/DLDS_DLPS/keylogger/keylog.txt','w') as file:
            pass     
    return "Sensitive" if prediction >= 0.9 else "Not Sensitive"

def monitor_keylog():

    while True:
        try:
            with open("C:/Users/tauru/Downloads/DLDS_DLPS/keylogger/keylog.txt", "r") as f:
                content = f.read()
        except FileNotFoundError:
            content = ""

        if content.strip():
            prediction = predict_text(content)
            print(f"[INFO] Prediction result: {prediction}")

            if prediction == "Sensitive":
                prediction_status["prediction"] = "Sensitive"
                with open("C:/Users/tauru/Downloads/DLDS_DLPS/keylogger/keylog.txt", "w") as f:
                    f.write(" ")
                break

        time.sleep(3)

@app.route('/notify', methods=['POST'])
def notify():
    data = request.get_json()
    url = data.get("url", "")
    if "chatgpt" in url or "chat.openai.com" in url:
        prediction_status["prediction"] = None
        print("[INFO] Keylogger started. Monitoring...")
        subprocess.Popen(["python", "C:/Users/tauru/Downloads/DLDS_DLPS/keylogger/recursive.py"])
        thread = threading.Thread(target=monitor_keylog)
        thread.start()
        return jsonify({"status": "Monitoring started"})
    return jsonify({"status": "Invalid URL"}), 400

@app.route('/status', methods=['GET'])
def status():
    if prediction_status["prediction"]:
        return jsonify({"prediction": prediction_status["prediction"]})
    else:
        return jsonify({"prediction": "Not Sensitive"})

if __name__ == '__main__':
    app.run(debug=True)
