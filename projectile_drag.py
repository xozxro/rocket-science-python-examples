"""Projectile motion with quadratic air drag, stepped with fourth-order Runge-Kutta (RK4)."""
import math

G = 9.80665  # m/s^2
RHO = 1.225  # sea-level air density, kg/m^3


def drag_force(density, airspeed, cd, area):
    """D = q * Cd * A, where q = 1/2 * density * airspeed^2. Newtons."""
    return 0.5 * density * airspeed**2 * cd * area


def derivative(state, k):
    """Rate of change of (x, y, vx, vy). Drag is k * speed^2 per kg, opposite the velocity."""
    _, _, vx, vy = state
    speed = math.hypot(vx, vy)
    return (vx, vy, -k * speed * vx, -G - k * speed * vy)


def rk4_step(state, k, dt):
    def ahead(slope, h):
        return tuple(s + h * d for s, d in zip(state, slope))

    a = derivative(state, k)
    b = derivative(ahead(a, dt / 2), k)
    c = derivative(ahead(b, dt / 2), k)
    d = derivative(ahead(c, dt), k)
    return tuple(s + dt / 6 * (p + 2 * q + 2 * r + t) for s, p, q, r, t in zip(state, a, b, c, d))


def fly(speed, angle_deg, k, dt=0.01):
    """Launch from flat ground. Returns (range m, highest point m, flight time s)."""
    angle = math.radians(angle_deg)
    state = (0.0, 0.0, speed * math.cos(angle), speed * math.sin(angle))
    time = apex = 0.0
    while True:
        after = rk4_step(state, k, dt)
        apex = max(apex, after[1])
        if after[1] < 0:
            part = state[1] / (state[1] - after[1])  # share of the last step spent above ground
            return state[0] + part * (after[0] - state[0]), apex, time + part * dt
        state, time = after, time + dt


def main():
    airspeed = math.hypot(30, 40)  # 40 m/s climb through a 30 m/s crosswind
    print(f"airspeed {airspeed:.0f} m/s, drag {drag_force(1.0, airspeed, 0.40, 4.0):.0f} N")

    # A baseball-sized ball: mass, diameter and drag coefficient are example values.
    mass, diameter, cd = 0.145, 0.074, 0.35
    k = drag_force(RHO, 1.0, cd, math.pi * diameter**2 / 4) / mass
    print(f"k = {k:.6f} per metre, launch 40 m/s at 45 degrees")
    for label, value in (("no air", 0.0), ("with drag", k)):
        distance, apex, time = fly(40.0, 45, value)
        print(f"{label:9s}  range {distance:6.1f} m  highest {apex:5.1f} m  time {time:4.2f} s")


if __name__ == "__main__":
    main()
