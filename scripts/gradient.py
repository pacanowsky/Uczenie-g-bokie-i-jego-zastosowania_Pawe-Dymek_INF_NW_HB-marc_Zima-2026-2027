"""Przykład rachunkowy bez trenowania sieci. Python 3."""

from math import exp, isclose, log

x, y, w, b, lr = 2.0, 1.0, 0.3, -0.1, 0.1


def score(weight):
    return 1 / (1 + exp(-(weight * x + b)))


def loss(weight):
    p = score(weight)
    return -y * log(p) - (1 - y) * log(1 - p)


p = score(w)
grad = (p - y) * x
h = 1e-5
num = (loss(w + h) - loss(w - h)) / (2 * h)
assert isclose(grad, num, abs_tol=1e-8)
print(f"z = {w * x + b:.5f}, p = {p:.5f}, BCE = {loss(w):.5f}")
print(f"dL/dw = {grad:.5f}, sprawdzenie numeryczne = {num:.5f}")
next_w = w - lr * grad
print(f"Po zmianie tylko w: w = {next_w:.5f}, BCE = {loss(next_w):.5f}")
assert loss(next_w) < loss(w)
