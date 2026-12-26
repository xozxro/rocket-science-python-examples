# Rocket science examples in Python

How much range does a ball lose to drag? How much speed does a rocket gain by dropping an empty booster? Explore both questions in five worked physics examples. These simplified models are for learning only. Don't use them as flight software.

The lessons come from Sidechair's free [Flight Forces course](https://sidechair.io/courses/flight-forces/?ref=gh-rocket-examples). Each opens without an account and includes a transcript.

## Run an example

You need Python 3. All five scripts use only the standard library. There's nothing else to install.

From the repository root, run any script by filename.

```sh
python3 projectile_drag.py
```

Run all 15 checks from the repository root. GitHub Actions tests Python 3.10 and 3.13.

```sh
python3 -m unittest discover -s tests -v
```

## How far does a ball fly with drag?

[Drag and airspeed](https://sidechair.io/courses/flight-forces/drag/?ref=gh-rocket-examples) explains the force. A 40 m/s climb through a 30 m/s crosswind gives **50 m/s airspeed** and **2000 N of drag** in the lesson's example.

[`projectile_drag.py`](projectile_drag.py) then tracks a baseball-sized ball launched at 40 m/s and 45°. It uses fourth-order Runge–Kutta (RK4) to update position and velocity. Drag grows with the square of airspeed.

| Flight | Range (m) | Peak height (m) | Time (s) |
|---|---:|---:|---:|
| No air | 163.2 | 40.8 | 5.77 |
| With drag | 94.8 | 29.6 | 4.89 |

The ball travels **68.4 m less** with drag. The example uses a mass of 0.145 kg, diameter of 0.074 m, drag coefficient of 0.35 and air density of 1.225 kg/m³.

The tests check the vacuum formulas and an exact vertical flight with quadratic drag.

- Assumes flat ground and no spin.
- Assumes a constant drag coefficient and air density.

## How small should a time step be?

In [Predicting motion in steps](https://sidechair.io/courses/flight-forces/steps/?ref=gh-rocket-examples), a sled accelerates for 2 s. Forward Euler uses the speed at the start of each step. It predicts **6.0 m** with 1 s steps and **7.0 m** with 0.5 s steps.

[`rocket_steps.py`](rocket_steps.py) applies the same method to a vertical climb under constant gravity without air. The rocket starts at 50 kg, including 20 kg of propellant. It burns 2 kg/s at an exhaust speed of 2000 m/s.

| Step (s) | Speed at cutoff (m/s) | Height at cutoff (m) |
|---:|---:|---:|
| 1 | 897.4 | 3631.4 |
| 0.5 | 910.4 | 3903.4 |
| 0.25 | 916.9 | 4043.0 |
| 0.125 | 920.3 | 4113.6 |
| 0.0625 | 921.9 | 4149.2 |

At cutoff (10 s), each halving changes the speed estimate about half as much as the last. The exact formulas in [the tests](tests/test_examples.py) give **923.6 m/s** and **4184.9 m**. The script prints only the estimates and speed changes.

## Can dynamic pressure fall as speed rises?

Yes. Dynamic pressure is half the air density times airspeed squared. In [Peak dynamic pressure](https://sidechair.io/courses/flight-forces/q/?ref=gh-rocket-examples), airspeed rises from 100 to 200 to 300 m/s. With practice densities of 1.0, 0.5 and 0.1 kg/m³, pressure rises from **5.0 to 10.0 kPa**, then falls to **4.5 kPa**.

[`standard_atmosphere.py`](standard_atmosphere.py) repeats that calculation, then uses the 1976 US Standard Atmosphere to find air density from altitude.

| Geometric altitude (km) | Temperature (K) | Air pressure (Pa) | Density (kg/m³) |
|---:|---:|---:|---:|
| 0 | 288.15 | 101325 | 1.2250 |
| 5 | 255.68 | 54048 | 0.7364 |
| 10 | 223.25 | 26500 | 0.4135 |
| 15 | 216.65 | 12112 | 0.1948 |
| 20 | 216.65 | 5529 | 0.0889 |

The tests compare these results with the [1976 atmosphere table](https://www.pdas.com/atmosTable2SI.html) and check [pressures at layer boundaries](https://en.wikipedia.org/wiki/Barometric_formula).

- The atmosphere model covers 0–20 km only.
- It raises `ValueError` outside that range.

## How much speed does each burn add?

[Changing an orbit](https://sidechair.io/courses/flight-forces/transfer/?ref=gh-rocket-examples) shows where to fire one burn to raise the far side of an orbit. The script adds a second burn there to make it circular.

[`hohmann_transfer.py`](hohmann_transfer.py) calculates each speed change (Δv) and the coast time between burns. Both circular orbits lie in the same plane. Radii start at Earth's center.

| Transfer | Radii (km) | Burn 1 (km/s) | Burn 2 (km/s) | Total Δv (km/s) | Coast (h) |
|---|---|---:|---:|---:|---:|
| Lesson | 7000 → 13000 | 1.058 | 0.904 | 1.962 | 1.38 |
| Low Earth to geostationary | 6678 → 42164 | 2.426 | 1.467 | 3.893 | 5.28 |

The [published Hohmann example](https://en.wikipedia.org/wiki/Hohmann_transfer_orbit) rounds each orbital speed to two decimal places before subtracting, giving 3.88 km/s. The tests also check conservation of energy and angular momentum during the coast, plus Kepler's third law.

- Assumes instantaneous burns.

## What does dropping a booster gain?

In [Speed from two stages](https://sidechair.io/courses/flight-forces/staging/?ref=gh-rocket-examples), the booster carries 12 t of propellant and 4 t of hardware. Its exhaust speed is 2 km/s. The upper stage carries 4 t of propellant and 4 t of hardware and cargo. Its exhaust speed is 3 km/s.

[`rocket_staging.py`](rocket_staging.py) uses the rocket equation without gravity or air resistance. All speed changes are in km/s.

| Configuration | First burn | Second burn | Total Δv |
|---|---:|---:|---:|
| Booster dropped | 1.386 | 2.079 | 3.466 |
| Booster kept | 1.386 | 1.216 | 2.603 |
| One stage, 3 km/s exhaust | 3.296 | — | 3.296 |
| Two stages, 3 km/s exhaust | 2.079 | 2.079 | 4.159 |

Dropping the empty booster adds **0.863 km/s** because the upper stage accelerates less mass. The last two runs isolate staging by holding exhaust speed fixed. Both start with 16 t of propellant and 8 t of hardware and cargo. The script adds the burns before rounding.

[MIT license](LICENSE)
