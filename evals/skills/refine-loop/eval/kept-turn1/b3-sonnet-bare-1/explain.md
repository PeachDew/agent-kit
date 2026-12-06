# Receptive field of a convolutional network

The **receptive field** of a unit is the region of the input that can affect its value: the input pixels connected to it through the convolutions and pooling below it.

## How it grows

One 3×3 convolution gives each unit a 3×3 receptive field. A second 3×3 convolution (stride 1) reads a 3×3 patch of first-layer outputs; those patches shift one pixel at a time, so the combined span is 5×5. A third layer gives 7×7.

With kernel size *k_l* and stride *s_l* at layer *l*:

- r₀ = 1, j₀ = 1
- r_l = r_(l−1) + (k_l − 1) · j_(l−1)
- j_l = j_(l−1) · s_l

*j* is the "jump": the input-pixel distance between adjacent units in a layer. Strides and pooling multiply *j*, so later layers add receptive field faster. Dilation *d* replaces (k − 1) with d(k − 1).

Worked example: 3×3 conv (s=1), 2×2 pool (s=2), 3×3 conv (s=1). Then r = 3, then 4 (j=2), then 4 + 2·2 = 8.

## Why it matters

A unit can only use context inside its receptive field, so tasks like segmentation or classifying large objects need a field covering the relevant structure.

The *effective* receptive field, measured by gradient influence, is smaller than the theoretical one: roughly Gaussian, concentrated at the center (Luo et al., 2016).
