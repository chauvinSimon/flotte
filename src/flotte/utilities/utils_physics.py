"""
𝐹_𝑏  = 𝜌_water⋅𝑔⋅𝑉_displaced
𝑉_displaced  = 𝑉_body + 𝑉_neoprene
Body volume is computed from body mass and body density (affected by fat %)
"""
from flotte.utilities.utils_config import load_config

config = load_config()

fat_density = config["densities"]["fat"]
lean_density = config["densities"]["lean"]
neoprene_density = config["densities"]["neoprene"]
body_covered_by_neoprene_percentage = config["body_covered_by_neoprene_percentage"]


def compute_water_density(temperature_celsius):
    """
    the density of water varies slightly with temperature, reaching its maximum density at approximately 4°C
    """
    # The formula used by Omni Calculator is: ρ(T) = ρ₀ + (a₁ × T) - (a₂ × T²) + (a₃ × T³) - (a₄ × T⁴) + (a₅ × T⁵).
    # Where:
    # ρ(T) is the density of water at temperature T (in kg/m³).
    # T is the temperature in degrees Celsius (°C).
    t = temperature_celsius
    ro_0 = 999.83311  # kg/m³.
    a_1 = 0.0752 # kg/(m³·°C).
    a_2 = 0.0089 # kg/(m³·°C²).
    a_3 = 7.36413 * 1e-5  # kg/(m³·°C³).
    a_4 = 4.74639 * 1e-7  # kg/(m³·°C⁴).
    a_5 = 1.34888 * 1e-9  # kg/(m³·°C⁵).
    ro = ro_0 + (a_1 * t) - (a_2 * t**2) + (a_3 * t**3) - (a_4 * t**4) + (a_5 * t**5)
    return ro


def compute_body_density(body_fat_percentage):
    """
    weighted harmonic mean:
    1 / d = [x / d1] + [(1 - x) / d2]
    """
    fat_fraction = body_fat_percentage / 100
    return 1 / (fat_fraction / fat_density + (1 - fat_fraction) / lean_density)


def compute_body_surface_area(mass_kg, height_cm):
    """
    Du Bois formula
    http://www-users.med.cornell.edu/~spon/picu/calc/bsacalc.htm
    """
    height_m = height_cm / 100
    body_surface_area_m2 = (mass_kg ** 0.425 * height_m ** 0.725) * 0.20247
    return body_surface_area_m2


def compute_neoprene_volume(body_surface_area_m2, thickness_mm):
    thickness_m = thickness_mm / 1000
    wetsuit_surface_area_m2 = body_surface_area_m2 * body_covered_by_neoprene_percentage / 100
    return wetsuit_surface_area_m2 * thickness_m


def compute_body_volume(mass_kg, body_density):
    return mass_kg / body_density


def compute_buoyant_force(water_density, body_volume, neoprene_volume, g=9.81):
    """
    Not considering the compression of the wetsuit
    """
    total_displaced_volume = body_volume + neoprene_volume
    archimedes_force = water_density * g * total_displaced_volume

    neoprene_mass = neoprene_volume * neoprene_density
    neoprene_gravity_force = neoprene_mass * g

    return archimedes_force - neoprene_gravity_force


def compute_pull_boy_force(water_density_kg_m3, pull_boy_volume_cm3 = config["pull_boy_volume_cm3"]):
    pull_boy_volume_m3 = pull_boy_volume_cm3 / 1_000_000
    # ignoring gravity since pull boy is very light
    return water_density_kg_m3 * 9.81 * pull_boy_volume_m3


def compute_lung_air_force(water_density_kg_m3, air_volume_liters = config["air_volume_liters"]):
    air_volume_m3 = air_volume_liters / 1_000
    return water_density_kg_m3 * 9.81 * air_volume_m3


def compute_seawater_density(
        empty_bottle_weight_g,
        fresh_water_bottle_weight_g,
        seawater_bottle_weight_g,
):
    """
    Experimental data (June 2025) with same bottle and same protocol:
    Rimini (digital scale):
    - 1046g: purified tap water
    - 1072g: see water
    - 25g: empty bottle

    Brest (non-digital scale):
    - 1045g: tap water
    - 1070g+: see water
    - 25g: empty bottle

    the seawater density can be estimated:
    - assuming fresh water density of 999kg/m3
    - fresh_kg = 1045 - 25
    - volume_of_bottle =  fresh_kg / 999
    - seawater_density = 1070 - 25 / volume_of_bottle
    """
    fresh_water_density_kg_per_m3 = compute_water_density(temperature_celsius=20)
    fresh_water_kg = (fresh_water_bottle_weight_g - empty_bottle_weight_g) / 1000
    seawater_kg = (seawater_bottle_weight_g - empty_bottle_weight_g) / 1000
    volume_of_bottle_m3 = fresh_water_kg / fresh_water_density_kg_per_m3
    seawater_density = seawater_kg / volume_of_bottle_m3
    return seawater_density


if __name__ == '__main__':
    print(compute_body_surface_area(mass_kg=68, height_cm=188))

    for name, args in {
        "rimini": {
            "empty_bottle_weight_g": 25,
            "fresh_water_bottle_weight_g": 1046,
            "seawater_bottle_weight_g": 1072,
        },
        "brest": {
            "empty_bottle_weight_g": 25,
            "fresh_water_bottle_weight_g": 1045,
            "seawater_bottle_weight_g": 1070,
        }
    }.items():
        print(f"seawater density for {name}: {compute_seawater_density(**args)}")