# Receptive field of a convolutional network

Each unit in a convolutional network depends on a limited patch of the input image: its receptive field. A unit cannot detect a pattern larger than that patch.

## How it grows with depth

One 3×3 convolution gives a 3×3 receptive field. Add a second 3×3 layer, and each of its units combines a 3×3 block of first-layer units, whose overlapping patches span 5×5 input pixels. A third layer reaches 7×7. With stride 1, each layer adds k − 1 pixels, where k is the kernel size.

Stride and pooling speed this up. If the first layer has stride 2, neighbouring first-layer units sit 2 input pixels apart, so a 3×3 kernel above them adds 2 × (3 − 1) = 4 pixels instead of 2. Two layers then reach 7×7.

In general, track two numbers per layer: the field size r, and the jump j (the input-pixel spacing between neighbouring units). Both start at 1. A layer with kernel size k and stride s updates them:

```
r_new = r + (k − 1) × j
j_new = j × s
```

A kernel with dilation d behaves like one of size d(k − 1) + 1.

## Theoretical versus effective

The formula gives the theoretical receptive field. Pixels near its centre reach the unit through far more paths than those near its edge, so influence falls off roughly like a Gaussian. The effective receptive field, where influence is substantial, is often much smaller (Luo et al., 2016).
