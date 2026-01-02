from keras._tf_keras.keras.preprocessing.sequence import pad_sequences
from keras._tf_keras.keras.models import load_model
import pickle
import os

MODEL_PATH = "C:/Users/tauru/Downloads/DLDS_DLPS/application/dist/client_trained_model01.h5"
TOKENIZER_PATH = "C:/Users/tauru/Downloads/DLDS_DLPS/application/dist/tokenizer01.pkl"
MAX_LEN = 100

# Load trained model and tokenizer
model = load_model(MODEL_PATH)

with open(TOKENIZER_PATH, "rb") as f:
    tokenizer = pickle.load(f)

def predict_text(text: str) -> str:
    sequence = tokenizer.texts_to_sequences([text])
    padded = pad_sequences(sequence, maxlen=MAX_LEN)
    prediction = model.predict(padded)[0][0]
    return f"{'Sensitive' if prediction > 0.7  else 'Not Sensitive'} ({prediction:.4f})"

# Example test
if __name__ == "__main__":
    print(predict_text("haihaihow are youmy name i"))