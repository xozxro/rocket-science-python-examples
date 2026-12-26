"""A small rocket, predicted one short time step at a time (forward Euler)."""

G = 9.80665  # m/s^2
START_MASS = 50.0  # kg
PROPELLANT = 20.0  # kg
FLOW = 2.0  # kg of propellant per second
EXHAUST = 2000.0  # exhaust speed, m/s


def euler_sled(dt, end=2.0, speed=2.0, acceleration=2.0):
    """Position (m) of a sled with constant acceleration."""
    position = 0.0
    for _ in range(round(end / dt)):
        position, speed = position + speed * dt, speed + acceleration * dt
    return position


def euler_climb(dt):
    """(height m, speed m/s) at engine cutoff. Straight up, constant gravity, no air."""
    height = speed = 0.0
    for i in range(round(PROPELLANT / FLOW / dt)):
        mass = START_MASS - FLOW * i * dt
        acceleration = FLOW * EXHAUST / mass - G
        # Both updates use the values from the start of the step.
        height, speed = height + speed * dt, speed + acceleration * dt
    return height, speed


def main():
    for dt in (1.0, 0.5):
        print(f"sled, step {dt} s: {euler_sled(dt):.1f} m after 2 s")

    print("rocket at cutoff (10 s):")
    previous = None
    for dt in (1.0, 0.5, 0.25, 0.125, 0.0625):
        height, speed = euler_climb(dt)
        change = "" if previous is None else f"  speed changed by {speed - previous:+.2f}"
        print(f"step {dt:6} s  height {height:7.1f} m  speed {speed:6.1f} m/s{change}")
        previous = speed


if __name__ == "__main__":
    main()
