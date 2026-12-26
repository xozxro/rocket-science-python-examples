"""US Standard Atmosphere 1976 from sea level to 20 km."""
import math

G0 = 9.80665  # m/s^2
GAS_CONSTANT = 8.31432  # J/(mol K), the value the 1976 standard uses
MOLAR_MASS = 0.0289644  # kg/mol
EARTH_RADIUS = 6356766.0  # m, used to convert altitude
SEA_T, SEA_P = 288.15, 101325.0
LAPSE = -0.0065  # K/m up to 11 km
TROPOPAUSE = 11000.0  # m, geopotential
CEILING = 20000.0  # m, top of the isothermal layer modelled here


def check_altitude(metres):
    if not 0 <= metres <= CEILING:
        raise ValueError(f"altitude {metres} m is outside the modelled 0 to {CEILING:.0f} m")


def layer(h):
    """(temperature K, pressure Pa, density kg/m^3) at geopotential altitude h, 0 to 20000 m."""
    check_altitude(h)
    t = SEA_T + LAPSE * min(h, TROPOPAUSE)
    p = SEA_P * (t / SEA_T) ** (-G0 * MOLAR_MASS / (GAS_CONSTANT * LAPSE))
    if h > TROPOPAUSE:  # constant temperature, so pressure falls exponentially
        p *= math.exp(-G0 * MOLAR_MASS * (h - TROPOPAUSE) / (GAS_CONSTANT * t))
    return t, p, p * MOLAR_MASS / (GAS_CONSTANT * t)


def atmosphere(z):
    """The same three values at geometric altitude z (metres above sea level)."""
    check_altitude(z)
    return layer(EARTH_RADIUS * z / (EARTH_RADIUS + z))


def dynamic_pressure(density, airspeed):
    """q = 1/2 * density * airspeed^2, in pascals."""
    return 0.5 * density * airspeed**2


def main():
    print("practice climb:")
    for density, airspeed in ((1.0, 100), (0.5, 200), (0.1, 300)):
        print(f"  density {density} kg/m^3, {airspeed} m/s: q = {dynamic_pressure(density, airspeed) / 1000:.1f} kPa")

    print("altitude km   T K   pressure Pa   density kg/m^3")
    for km in (0, 5, 10, 15, 20):
        t, p, rho = atmosphere(km * 1000)
        print(f"{km:11d} {t:6.2f} {p:12.0f} {rho:16.4f}")


if __name__ == "__main__":
    main()
