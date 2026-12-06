# Receptive field of a convolutional network

The **receptive field** of a unit is the region of the input that can affect its value: the input pixels connected to it through the convolution and pooling layers below.

## How it grows

A 3×3 convolution gives each unit a 3×3 receptive field. Stack a second one (stride 1): each of its units reads a 3×3 patch of first-layer outputs, and neighboring patches shift by one pixel, so together they cover 5×5 input pixels.

Strides and pooling change this: after downsampling, one output step spans several input pixels, so later kernels reach further. Track two numbers per layer: the receptive field size *r* and the *jump* *j*, the input-pixel distance between neighbors. For kernel size *k* and stride *s*, starting from r = 1 and j = 1:

- r ← r + (k − 1) · j (using the previous j)
- j ← j · s

Example: 3×3 conv (stride 1), 2×2 pool (stride 2), 3×3 conv (stride 1).

1. conv: r = 1 + 2·1 = 3, j = 1
2. pool: r = 3 + 1·1 = 4, j = 2
3. conv: r = 4 + 2·2 = 8, j = 2

## Why it matters

A unit can only use context inside its receptive field, so tasks like segmentation need a field covering the relevant structure. The *effective* receptive field, measured by gradient influence, is smaller than the theoretical one: roughly Gaussian, concentrated at the center (Luo et al., 2016).
