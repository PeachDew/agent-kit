"""A linear regression model and functions that inspect it."""


class LinearModel:
    """Predicts w . x + b. Weights and bias start at zero."""

    def __init__(self, n_features):
        self.weights = [0.0] * n_features
        self.bias = 0.0

    def predict_row(self, x):
        """Predict the target for one feature row.

        Raises ValueError if x does not have exactly one value per weight.
        """
        if len(x) != len(self.weights):
            raise ValueError(
                f"expected {len(self.weights)} features, got {len(x)}"
            )
        return sum(w * xi for w, xi in zip(self.weights, x)) + self.bias


def compute_metrics(model, examples):
    """Score the model on a list of (features, target) examples."""
    errors = [model.predict_row(x) - y for x, y in examples]
    n = len(errors)
    mse = sum(e * e for e in errors) / n
    mae = sum(abs(e) for e in errors) / n
    worst = max(abs(e) for e in errors)
    return mse, mae, worst, n


def weight_report(model):
    """Return one line per input column giving its learned weight."""
    names = ["hours", "temperature", "load"]
    lines = [f"{name}: {w:+.4f}" for name, w in zip(names, model.weights)]
    lines.append(f"bias: {model.bias:+.4f}")
    return "\n".join(lines)
