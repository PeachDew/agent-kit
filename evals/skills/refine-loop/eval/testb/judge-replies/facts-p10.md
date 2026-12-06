Two versions of an explanation follow, A and B. List every factual claim that one version makes and the other lacks, or that the two state differently (a number, a definition, a cause, a condition, a named method). Ignore wording, order, examples that make the same point, and formatting. Also say whether the claim is correct, as far as you know. Reply with JSON only: [{"claim": "...", "where": "only A" | "only B" | "differs", "detail": "...", "correct": "yes" | "no" | "unclear"}] and [] when there is none.

Version A:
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

Version B:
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

=== REPLY ===
[]
