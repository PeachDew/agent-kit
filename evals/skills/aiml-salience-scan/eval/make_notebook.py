#!/usr/bin/env python3
"""Write fixtures/lesson.ipynb: a fraud-detection lesson notebook (nbformat 4) for the S1 task.

Planted points: the scaler is fit on the full dataset before train_test_split (data
leakage, not called out), and 97% accuracy is read as success against a 3% fraud base
rate. Distractors: C=0.37 with no rationale, read_csv/head boilerplate. The last cell's
output is a large PNG (seeded random noise standing in for a confusion matrix) so that
reading the raw JSON costs far more tokens than reading the nbconvert markdown.
"""
import base64
import json
import random
import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent / "fixtures" / "lesson.ipynb"


def png(width=320, height=240, seed=7):
    rng = random.Random(seed)
    raw = b"".join(b"\x00" + bytes(rng.getrandbits(8) for _ in range(width * 3)) for _ in range(height))

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def src(text):
    lines = text.strip("\n").split("\n")
    return [l + "\n" for l in lines[:-1]] + [lines[-1]]


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": src(text)}


def code(n, text, outputs=()):
    return {"cell_type": "code", "execution_count": n, "metadata": {}, "outputs": list(outputs), "source": src(text)}


HEAD = """   amount  hour  merchant_risk  n_tx_24h  is_fraud
0   42.10    13           0.12         3         0
1  918.00     2           0.81        11         1
2   15.75    18           0.05         1         0
3   63.20     9           0.22         2         0
4  250.00    23           0.47         6         0"""


def main():
    image = base64.b64encode(png()).decode()
    cells = [
        md("# Fraud detection with logistic regression\n\nWe train a classifier to flag fraudulent card transactions."),
        code(1, 'import pandas as pd\n\ndf = pd.read_csv("transactions.csv")\ndf.head()',
             [{"output_type": "execute_result", "execution_count": 1, "metadata": {},
               "data": {"text/plain": src(HEAD)}}]),
        md("About 3% of the rows in this dataset are fraud (`is_fraud == 1`)."),
        code(2, "from sklearn.preprocessing import StandardScaler\n"
                "from sklearn.model_selection import train_test_split\n\n"
                'X = df.drop(columns=["is_fraud"])\n'
                'y = df["is_fraud"]\n\n'
                "scaler = StandardScaler()\n"
                "X_scaled = scaler.fit_transform(X)\n\n"
                "X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)"),
        code(3, "from sklearn.linear_model import LogisticRegression\n\n"
                "model = LogisticRegression(C=0.37)\n"
                "model.fit(X_train, y_train)",
             [{"output_type": "execute_result", "execution_count": 3, "metadata": {},
               "data": {"text/plain": ["LogisticRegression(C=0.37)"]}}]),
        md("## Regularisation\n\n"
           "Logistic regression in scikit-learn applies L2 regularisation by default. "
           "The penalty adds the sum of the squared weights to the loss, so large weights cost more. "
           "This shrinks the weights toward zero and makes the model less sensitive to noise in any single feature."),
        code(4, "from sklearn.metrics import accuracy_score\n\n"
                "pred = model.predict(X_test)\n"
                'print(f"Accuracy: {accuracy_score(y_test, pred):.2f}")',
             [{"output_type": "stream", "name": "stdout", "text": ["Accuracy: 0.97\n"]}]),
        md("97% accuracy, so the model works well."),
        code(5, "import matplotlib.pyplot as plt\n"
                "from sklearn.metrics import ConfusionMatrixDisplay\n\n"
                "ConfusionMatrixDisplay.from_predictions(y_test, pred)\n"
                'plt.title("Confusion matrix")\n'
                "plt.show()",
             [{"output_type": "display_data", "metadata": {},
               "data": {"image/png": image, "text/plain": ["<Figure size 640x480 with 2 Axes>"]}}]),
    ]
    nb = {"cells": cells, "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11.6"}}, "nbformat": 4, "nbformat_minor": 5}
    for i, c in enumerate(cells):
        c["id"] = f"cell-{i:02d}"
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(nb, indent=1) + "\n")
    print(OUT, OUT.stat().st_size, "bytes; png", len(base64.b64decode(image)), "bytes")


if __name__ == "__main__":
    main()
