import argparse
import numpy as np
import pandas as pd
import astropy.constants as const
import math

parsec_to_ly = 3.261598 

def main():
    parser = argparse.ArgumentParser(
        prog = "PlAnalyzer",
        description = "Analyzes input expoplanet data",
    )

    parser.add_argument(
        "-i", "--input",
        type = str,
        required = True,
        help = "Input file path"
    )

    args = parser.parse_args()
    df = pd.read_csv(args.input)
    df = df.sort_values(by="mass", ascending=False)
    topMass = df.head(10)
    topRadius = df.sort_values(by="radius", ascending=False).head(10)

    # print(df.describe())
    # print("Top 10 Planets by Mass(rel. to Jupiter):")
    # print(topMass)
    # print("Top 10 Planets by Radius(rel. to Earth):")
    # print(topRadius)
    # temp_sun = 5778 # in Kelvin
    # print(f"Calculated Area of the sun: {get_sphere_area(const.R_sun.value)}")
    # print(f"Calculated Luminosity of the sun: {get_luminosity(const.R_sun.value, SUN_TEMPERATURE)}")
    # print(f"Constant Luminosity of the sun: {const.L_sun}")
    # sun_to_sun_luminosity_ratio = get_luminosity_relative(1, SUN_TEMPERATURE)
    # print(f"Calculated Luminosity of the sun relative to the sun: {sun_to_sun_luminosity_ratio}")
    # print(f"Inner edge of the habitable zone of the sun: {get_inner_habitable_zone_edge(sun_to_sun_luminosity_ratio)} AU")
    # print(f"Outer edge of the habitable zone of the sun: {get_outer_habitable_zone_edge(sun_to_sun_luminosity_ratio)} AU")

    df.select(["name", "hoststar_radius", "hoststar_temperature", "semimajoraxis", "system_distance", "temperature"]).apply(is_habitable_planet, axis=1)

def get_sphere_area(radius):
    return 4 * np.pi * (radius ** 2)

def get_luminosity(radius, temp):
    return const.sigma_sb * get_sphere_area(radius) * (temp ** 4) 

SUN_TEMPERATURE = 5778

def get_luminosity_relative(radius,temp):
    return radius ** 2 * (temp/ SUN_TEMPERATURE) ** 4

def get_inner_habitable_zone_edge(luminosity_ratio, inner_flux=1.1):
    return np.sqrt(luminosity_ratio / inner_flux)

def get_outer_habitable_zone_edge(luminosity_ratio, outer_flux=0.53):
    return np.sqrt(luminosity_ratio / outer_flux)

def is_habitable_planet(data):
    name = data["name"]
    star_radius = data["hoststar_radius"]
    star_temp = data["hoststar_temperature"]
    distance = data["system_distance"]
    semimajoraxis = data["semimajoraxis"]
    planet_temp = data["temperature"]
    if (math.isnan(star_radius) or math.isnan(star_temp) or math.isnan(semimajoraxis)):
        # print(f"Skipping {data['name']} due to missing data")
        return False
    luminosity_ratio = get_luminosity_relative(star_radius, star_temp)
    inner_edge = get_inner_habitable_zone_edge(luminosity_ratio)
    outer_edge = get_outer_habitable_zone_edge(luminosity_ratio)
    is_habitable = inner_edge <= semimajoraxis <= outer_edge
    if is_habitable:
        print(f"data: {name}, distance: {distance * parsec_to_ly:.3f} LY, planet_temp: {planet_temp - 273.15:.2f}°C, star_radius: {star_radius} m, star_temp: {star_temp} K, semimajoraxis: {semimajoraxis:.4f} AU, star_luminosity: {luminosity_ratio:.4f}, inner_edge: {inner_edge:.4f} AU, outer_edge: {outer_edge:.4f} AU, habitable: {is_habitable}")



if __name__ == "__main__":
    main()
