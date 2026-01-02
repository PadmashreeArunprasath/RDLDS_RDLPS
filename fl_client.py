import flwr as fl
import tensorflow as tf
from keras._tf_keras.keras.layers import SimpleRNN, Embedding, Dense, Dropout
from keras._tf_keras.keras.models import Sequential
from sklearn.model_selection import train_test_split
from keras._tf_keras.keras.preprocessing.text import Tokenizer
from keras._tf_keras.keras.preprocessing.sequence import pad_sequences
import pandas as pd
import numpy as np
import pickle
from pathlib import Path

# Hyperparameters
VOCAB_SIZE = 2000
MAX_LEN = 100
EPOCHS = 10
BATCH_SIZE = 32
MODEL_SAVE_PATH = "client_trained_model01.h5"
TOKENIZER_PATH = "tokenizer01.pkl"
CERT_PATH = Path("C:/Users/tauru/Downloads/DLDS_DLPS/application/dist/server.crt")

# Load dataset
df = pd.read_csv("C:/Users/tauru/Downloads/DLDS_DLPS/sensitive_detection_dataset.csv")
texts = df["text"].astype(str).tolist()
labels = df["label"].astype(int).values

# Tokenize
tokenizer = Tokenizer(num_words=VOCAB_SIZE, oov_token="<OOV>")
tokenizer.fit_on_texts(texts)
seqs = tokenizer.texts_to_sequences(texts)
padded = pad_sequences(seqs, maxlen=MAX_LEN)

with open(TOKENIZER_PATH, "wb") as f:
    pickle.dump(tokenizer, f)
    print(f"Tokenizer saved: {TOKENIZER_PATH}")

X_train, X_val, y_train, y_val = train_test_split(padded, labels, test_size=0.2, stratify=labels)

def build_model():
    m = Sequential([
        Embedding(VOCAB_SIZE, 64, input_length=MAX_LEN),
        SimpleRNN(64),
        Dense(64, activation="relu"),
        Dropout(0.5),
        Dense(1, activation="sigmoid"),
    ])
    m.compile(loss="binary_crossentropy", optimizer="adam", metrics=["accuracy"])
    return m

model = build_model()

class Client(fl.client.NumPyClient):
    def get_parameters(self, config):
        return model.get_weights()

    def fit(self, parameters, config):
        model.set_weights(parameters)
        model.fit(X_train, y_train, epochs=EPOCHS, batch_size=BATCH_SIZE,
                  validation_data=(X_val, y_val), verbose=1)
        model.save(MODEL_SAVE_PATH)
        print(f"Model saved: {MODEL_SAVE_PATH}")
        return model.get_weights(), len(X_train), {}

    def evaluate(self, parameters, config):
        model.set_weights(parameters)
        loss, acc = model.evaluate(X_val, y_val, verbose=0)
        return loss, len(X_val), {"accuracy": acc}

if __name__ == "__main__":
    root_cert_bytes = CERT_PATH.read_bytes()
    fl.client.start_client(
        server_address="localhost:8080",
        client=Client().to_client(),
        root_certificates=root_cert_bytes,
        insecure=False,
    )
