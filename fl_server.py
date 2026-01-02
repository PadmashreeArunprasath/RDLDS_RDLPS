import flwr as fl
import tensorflow as tf
from pathlib import Path

def get_model():
    model = tf.keras.Sequential([
        tf.keras.layers.Embedding(input_dim=2000, output_dim=64),
        tf.keras.layers.SimpleRNN(64),
        tf.keras.layers.Dense(64, activation="relu"),
        tf.keras.layers.Dropout(0.5),
        tf.keras.layers.Dense(1, activation="sigmoid"),
    ])
    model.compile(loss="binary_crossentropy", optimizer="adam", metrics=["accuracy"])
    return model

model = get_model()

strategy = fl.server.strategy.FedAvg(
    min_fit_clients=2,
    min_available_clients=2,
)

# Paths to TLS files
root_cert = Path("C:/Users/tauru/Downloads/DLDS_DLPS/application/dist/server.crt").read_bytes()
server_cert = Path("C:/Users/tauru/Downloads/DLDS_DLPS/application/dist/server.crt").read_bytes()
server_key = Path("C:/Users/tauru/Downloads/DLDS_DLPS/application/dist/server.key").read_bytes()

if __name__ == "__main__":
    hist = fl.server.start_server(
        server_address="localhost:8080",
        config=fl.server.ServerConfig(num_rounds=5),
        strategy=strategy,
        certificates=(root_cert, server_cert, server_key),
    )
    print("Server history:", hist)
