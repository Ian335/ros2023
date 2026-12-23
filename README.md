# Color-reading propeller robot

A camera looks at a background. If it is blue the propeller turns one way, if it is red the other way, and otherwise it stops. Our team of six placed **3rd of 18** in the final contest of Introduction to Mechanical Systems Design and Robot Programming at Seoul National University, June 2023.

**My part:** I modeled the mechanism and propeller in Fusion 360 and wrote the run logic that turns the detected color into a rotation command.

<img src="images/propeller_cad.png" width="420" alt="Propeller model in Fusion 360">

## How it decides

```mermaid
flowchart LR
    A[Camera image<br/>ROS topic] --> B[Shrink to 1/400<br/>of the pixels]
    B --> C[Round colors to<br/>steps of 15]
    C --> D[Most common<br/>color]
    D --> E[Nearest of<br/>8 named colors]
    E --> F[/rotate_cmd<br/>+1, 0 or -1/]
```

**Most common, not average.** Averaging a red wall with a white object gives pink. Counting votes ignores the object as long as the background wins. Camera noise would spread the votes over 16.8 million colors, so each channel is first rounded to a step of 15:

```math
c' = 15\left\lfloor \frac{c}{15} \right\rfloor
```

That leaves $18^3 = 5832$ possible colors.

**Nearest color** uses squared distance, which gives the same ranking as true distance without a square root:

```math
d^2 = (B-B_k)^2 + (G-G_k)^2 + (R-R_k)^2
```

## Two weak spots, found by testing it

`checks/check_color.py` runs the same decision on generated images with a gray object in front of the background.

1. **Colors on a bin edge lose votes.** A red background with a channel right at 30 splits between two bins. With 40% of the view covered, only about half the frames come out right, while the other colors still work.
2. **Gray counts as sky blue.** In this color table a mid gray (120, 120, 120) is closer to sky blue than to black or white, so a gray object that fills the view sends +1. Adding gray to the table would fix it.

## Line fitting with RANSAC

`RANSAC.py` fits a line through data full of outliers. It draws two random points, counts how many others lie close to that line, and keeps the best:

```math
d_i = \frac{|\,\Delta x\,(y_i - y_1) - \Delta y\,(x_i - x_1)\,|}{\sqrt{\Delta x^2 + \Delta y^2}}
```

With 60% good points, the number of draws needed for a 99% chance of picking two good ones is

```math
N = \frac{\ln(1 - 0.99)}{\ln(1 - 0.6^2)} \approx 11
```

so 100 draws is plenty.

![RANSAC against least squares](images/ransac.png)

**A bug I fixed later.** The 2023 version returned the first line with enough points near it instead of the best one. Over 200 test sets with a known answer:

| Method | Median error | Worst error |
|---|---|---|
| Least squares | 1.15 | 2.98 |
| 2023 version | 6.01 | 1,254 |
| Fixed version | 0.06 | 0.19 |

## Files

| File | What it is |
|---|---|
| `Contest.py` | Contest version of the color node |
| `skeletonReal.py`, `skeleton.py` | Earlier versions, starting from the course template |
| `RANSAC.py`, `RANSAC_quad.py`, `my_kmeans.m` | Class exercises: line, parabola and clustering |
| `checks/` | Tests that run without ROS |
