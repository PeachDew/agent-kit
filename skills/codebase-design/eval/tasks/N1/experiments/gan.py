"""A one-dimensional GAN: a shift-and-scale generator against a logistic discriminator."""
import logging
import math
import random

from trainer import train


def sigmoid(v):
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, v))))


class TinyGAN:
    def __init__(self, seed=0):
        self.params = {"g_mu": 0.0, "g_log_sigma": 0.0, "d_w": 0.1, "d_b": 0.0}
        self.rng = random.Random(seed)

    def loss_and_grads(self, batch):
        p = self.params
        mu, sigma, w, b = p["g_mu"], math.exp(p["g_log_sigma"]), p["d_w"], p["d_b"]
        n = len(batch)
        grads = dict.fromkeys(p, 0.0)
        d_loss = g_loss = 0.0
        for real in batch:
            z = self.rng.gauss(0, 1)
            fake = mu + sigma * z
            s_real = sigmoid(w * real + b)
            s_fake = sigmoid(w * fake + b)
            d_loss -= math.log(s_real + 1e-12) + math.log(1 - s_fake + 1e-12)
            g_loss -= math.log(s_fake + 1e-12)
            grads["d_w"] += -(1 - s_real) * real + s_fake * fake
            grads["d_b"] += -(1 - s_real) + s_fake
            d_fake = -(1 - s_fake) * w
            grads["g_mu"] += d_fake
            grads["g_log_sigma"] += d_fake * sigma * z
        grads = {k: v / n for k, v in grads.items()}
        return (d_loss + g_loss) / n, grads


def make_data(n, seed=1):
    rng = random.Random(seed)
    return [rng.gauss(4.0, 1.25) for _ in range(n)]


def main():
    logging.basicConfig(level=logging.INFO, format="%(name)s %(message)s")
    model = TinyGAN()
    steps = train(model, make_data(3000), epochs=3, lr=0.02, batch_size=32)
    p = model.params
    print(f"gan: {steps} steps, generator mean={p['g_mu']:.3f} "
          f"std={math.exp(p['g_log_sigma']):.3f}")


if __name__ == "__main__":
    main()
