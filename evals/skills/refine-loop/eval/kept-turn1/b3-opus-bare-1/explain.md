# Receptive field of a convolutional network

A unit in a convolutional layer computes its value from a limited patch of input pixels, called its receptive field. A unit can only detect patterns that fit inside that patch: to recognize a face, its receptive field must cover a face.

## How it grows with depth

One 3×3 convolution gives a 3×3 receptive field. Stack a second 3×3 layer: each layer-2 unit sees a 3×3 block of layer-1 units, and their patches overlap, so together they cover 5×5 input pixels. A third layer reaches 7×7. With stride 1, each layer adds k − 1 pixels, where k is the kernel size.

Stride and pooling speed this up. If layer 1 has stride 2, adjacent layer-1 units sit 2 input pixels apart, so a 3×3 kernel at layer 2 adds 2 × (3 − 1) = 4 pixels instead of 2, giving 7×7 after two layers.

In general, with r₀ = 1 and jump j₀ = 1 (the input-pixel distance between adjacent units):

- r_l = r_{l−1} + (k_l − 1) · j_{l−1}
- j_l = j_{l−1} · s_l, where s_l is the stride

A dilated kernel with dilation d acts like a kernel of size d(k − 1) + 1.

## Theoretical versus effective

This is the theoretical receptive field. Central pixels reach the unit through many more paths than edge pixels, so influence falls off roughly like a Gaussian. The effective receptive field, where influence is substantial, is often much smaller (Luo et al., 2016).
