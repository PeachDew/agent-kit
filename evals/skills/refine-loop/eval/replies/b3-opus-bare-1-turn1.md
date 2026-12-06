I wrote `explain.md`. `wc -w` counts 248 words, and that count includes standalone symbols such as `−`, `=` and `·`, so the prose itself is shorter.

It covers:
- **What a receptive field is:** the patch of input pixels that a unit's value depends on. It limits which patterns the unit can detect.
- **How it grows with depth:** a worked example where stacked 3×3 layers give 3×3, then 5×5, then 7×7. It then shows how stride speeds up the growth, and gives the general recurrence using kernel size, stride and "jump" (the distance in input pixels between neighbouring units). It also notes how dilation changes the effective kernel size.
- **Theoretical versus effective receptive field:** edge pixels have much less influence than central ones, so the region that matters is usually smaller than the formula says. This part cites Luo et al., 2016.

I checked the arithmetic in the worked examples by hand with the recurrence; for example, the stride-2 case gives 7×7 after two layers.
