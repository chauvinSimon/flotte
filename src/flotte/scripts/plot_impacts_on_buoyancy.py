import numpy as np
from matplotlib import gridspec

from flotte.utilities.utils_config import load_config
from flotte.utilities.utils_path import media_dir
from flotte.utilities.utils_plot import *
from flotte.utilities.utils_physics import (
    compute_body_density,
    compute_body_volume,
    compute_neoprene_volume,
    compute_buoyant_force,
    compute_body_surface_area, compute_water_density, compute_pull_boy_force, compute_lung_air_force,
)

font_size = 12


def plot_buoyant_force_comparisons():
    config = load_config()

    # Reference parameters
    env_ref = config["env_references"]
    env_ref_water_temperature = env_ref["water_temperature"]
    env_ref_neoprene_thickness = env_ref["neoprene_thickness"]

    to_plot = config["to_plot"]
    n_subplots = len(to_plot)
    # Create a gridspec with 2 rows: one for the plots, one for the table
    fig = plt.figure(figsize=(3 * n_subplots + 1, 16))
    gs = gridspec.GridSpec(2, n_subplots, height_ratios=[1, 10])  # [table, plots]

    # Create subplots for the bottom row
    # Create the first axis
    axes = [fig.add_subplot(gs[1, 0])]
    # Create the remaining axes, sharing y-axis with the first one
    for i in range(1, n_subplots):
        axes.append(fig.add_subplot(gs[1, i], sharey=axes[0]))

    # ### plot each subplot

    for i_body_ref, body_ref in enumerate(config["body_references"]):
        body_mass_kg = body_ref["body_mass_kg"]
        body_height_cm = body_ref["body_height_cm"]
        body_surface_area_m2 = compute_body_surface_area(body_mass_kg, body_height_cm)

        ref_body_fat_percentage = body_ref["body_fat_percentage"]
        ref_body_density = compute_body_density(ref_body_fat_percentage)
        ref_body_volume = compute_body_volume(body_mass_kg, ref_body_density)
        ref_neoprene_volume = compute_neoprene_volume(body_surface_area_m2, env_ref_neoprene_thickness)
        ref_water_density = compute_water_density(temperature_celsius=env_ref_water_temperature)
        ref_buoyant_force = compute_buoyant_force(
            ref_water_density, ref_body_volume, ref_neoprene_volume
        )

        if n_subplots == 1:
            axes = [axes]

        for i_ax, (ax, var) in enumerate(zip(axes, to_plot)):
            variable = var["variable"]
            var_range = var["range"]

            values = []
            forces = []

            for val in range(var_range[0], var_range[1] + 1):
                # Use reference by default
                body_fat = ref_body_fat_percentage
                water_density = compute_water_density(temperature_celsius=env_ref_water_temperature)
                thickness = env_ref_neoprene_thickness

                if variable == "body_fat_percentage":
                    body_fat = val
                elif variable == "water_temperature":
                    water_density = compute_water_density(temperature_celsius=val)
                elif variable == "water_density":
                    water_density = val
                elif variable == "neoprene_thickness":
                    thickness = val
                else:
                    raise ValueError(f"Unknown {variable = }")

                body_density = compute_body_density(body_fat)
                body_volume = compute_body_volume(body_mass_kg, body_density)
                neoprene_volume = compute_neoprene_volume(body_surface_area_m2, thickness)
                force = compute_buoyant_force(water_density, body_volume, neoprene_volume)

                values.append(val)
                forces.append(force)

            ax.set_xticks(range(var_range[0], var_range[1] + 1, var["unit_step"]))

            # rotate x axis labels
            for item in ax.get_xticklabels():
                item.set_rotation(45)

            # add marker on crossing with reference
            if variable == "body_fat_percentage":
                ref_val = ref_body_fat_percentage
            elif variable == "water_temperature":
                ref_val = env_ref_water_temperature
            elif variable == "water_density":
                ref_val = compute_water_density(temperature_celsius=env_ref_water_temperature)
            elif variable == "neoprene_thickness":
                ref_val = env_ref_neoprene_thickness
            else:
                raise ValueError(f"Unknown {variable = }")

            references = {
                "ref": [ref_val, "red"],
            }

            if "references" in var:
                references.update(var["references"])

            # sort references by value
            references = {k: v for k, v in sorted(references.items(), key=lambda _item: _item[1][0])}

            for ref_name, (ref_val, colour) in references.items():
                # ref_letter = "".join([s[0] for s in variable.split("_")])

                # Interpolate force value for the exact reference
                force = np.interp(ref_val, values, forces)
                # improvement_percent = (force - ref_buoyant_force) / ref_buoyant_force

                ax.scatter(
                    [ref_val],
                    [force],
                    color=colour,
                    marker="+",
                    s=500,
                    # label=f"{ref_name}"
                    #       f"\n  ({ref_letter}={ref_val}):"
                    #       f"\n     BuoyF={force:.0f} N"
                    #       f"\n     Saved={improvement_percent:.1%}",
                    zorder=100,
                )
                if ref_name != "ref":
                    improvement_percent = (force - ref_buoyant_force) / ref_buoyant_force
                    ax.annotate(
                        f"{improvement_percent:.1%}",
                        xy=(ref_val, force),  # Point to annotate
                        xytext=(2, -4),  # Offset:
                        textcoords='offset points',  # Interpret offset in points
                        fontsize=10,
                        ha="left",
                        va="top",
                        color=colour,
                        zorder=100,
                    )

            sub_plot_name = variable.replace("_", " ").title()
            x_label = sub_plot_name + "\n(" + var["units"] + ")"
            ax.set_xlabel(x_label, fontsize=font_size)

            ax.plot(values, forces, color=body_ref["colour"], label=f"Body #{i_body_ref + 1}", linewidth=3.5)
            ax.axhline(
                ref_buoyant_force,
                color=body_ref["colour"],
                linestyle="-", # "--",
                # label=f"Ref_{i_body_ref + 1}"
            )

            # add force of body mass
            body_weight = body_mass_kg * 9.81
            ax.axhline(
                body_weight,
                color=body_ref["colour"],
                linestyle="-.",
            )
            if variable != "neoprene_thickness":
                ax.text(
                    0.5,
                    body_weight,
                    s=f"BodyWeight={body_weight:.0f} N",
                    color=body_ref["colour"],
                    ha="center",
                    va="center",
                    fontsize=10,
                    bbox={"facecolor": "w", "edgecolor": "none", "alpha": 0.9},
                    transform=ax.get_yaxis_transform(),
                )

            # add pull boy
            pull_boy_force = compute_pull_boy_force(
                water_density_kg_m3=compute_water_density(temperature_celsius=env_ref_water_temperature)
            )
            force = pull_boy_force + ref_buoyant_force
            percent_improvement = (force - ref_buoyant_force) / ref_buoyant_force

            ax.axhline(
                force,
                color=body_ref["colour"],
                linestyle=":",
            )
            if variable == "neoprene_thickness":
                ax.text(
                    0.5,
                    force,
                    s=f"PullBoy={force:.0f} N ({percent_improvement:+.1%})",
                    color=body_ref["colour"],
                    ha="center",
                    va="center",
                    style='italic',
                    fontsize=10,
                    bbox={"facecolor": "w", "edgecolor": "none", "alpha": 0.9},
                    transform=ax.get_yaxis_transform(),
                )

            # add inhaled air
            inhaled_air_force = compute_lung_air_force(
                water_density_kg_m3=compute_water_density(temperature_celsius=env_ref_water_temperature)
            )
            force = inhaled_air_force + ref_buoyant_force
            percent_improvement = (force - ref_buoyant_force) / ref_buoyant_force

            ax.axhline(
                force,
                color=body_ref["colour"],
                linestyle=":",  # (0, (5, 10)),
            )
            if variable == "neoprene_thickness":
                ax.text(
                    0.5,
                    force,
                    s=f"InhaledAir={force:.0f} N ({percent_improvement:+.1%})",
                    color=body_ref["colour"],
                    ha="center",
                    va="center",
                    style='italic',
                    fontsize=10,
                    bbox={"facecolor": "w", "edgecolor": "none", "alpha": 0.9},
                    transform=ax.get_yaxis_transform(),
                )

            if variable == "neoprene_thickness":
                # add text with reference value
                ax.text(
                    0.5,
                    ref_buoyant_force,
                    f"RefBuoyF={ref_buoyant_force:.0f} N",
                    ha="center",
                    va="center",
                    fontsize=13,
                    bbox={"facecolor": "w", "edgecolor": "none", "alpha": 0.99},
                    color=body_ref["colour"],
                    transform=ax.get_yaxis_transform(),
                )

            ax.legend(
                fontsize=10,  # todo: legend currently make plots thinner. How to fix?
                loc="upper center",
            )

    # ### plot vertical line at the reference value

    # todo: one could collect all references in one dict and remove duplicates
    for i_body_ref, body_ref in enumerate(config["body_references"]):
        ref_body_fat_percentage = body_ref["body_fat_percentage"]

        for i_ax, (ax, var) in enumerate(zip(axes, to_plot)):
            variable = var["variable"]

            if variable == "body_fat_percentage":
                ref_val = ref_body_fat_percentage
            elif variable == "water_temperature":
                ref_val = env_ref_water_temperature
            elif variable == "water_density":
                ref_val = compute_water_density(temperature_celsius=env_ref_water_temperature)
            elif variable == "neoprene_thickness":
                ref_val = env_ref_neoprene_thickness
            else:
                raise ValueError(f"Unknown {variable = }")

            references = {
                "ref": [ref_val, "red"],
            }

            if i_body_ref == 0:
                if "references" in var:
                    references.update(var["references"])

            # sort references by value
            references = {k: v for k, v in sorted(references.items(), key=lambda _item: _item[1][0])}

            for ref_name, (ref_val, colour) in references.items():
                ax.axvline(ref_val, color=colour, linestyle="-", linewidth=1)
                ax.text(
                    ref_val,
                    config["y_axvline_N"]["ref"] if ref_name == "ref" else config["y_axvline_N"]["non_ref"],
                    f"{ref_name}",
                    ha="center",
                    va="bottom",
                    bbox={"facecolor": "w", "edgecolor": "none", "alpha": 0.99},
                    fontsize=15 if ref_name == "Dead Sea" else 9,
                    color=colour,
                    rotation=90,
                )

    # ### set y-axis and title

    for i_ax, ax in enumerate(axes):
        ax.grid(True)
        if i_ax == 0:
            # Set 10N interval between y ticks
            y_min, y_max = ax.get_ylim()
            y_ticks = np.arange(np.ceil(y_min / 10) * 10, np.floor(y_max / 10) * 10 + 1, 10)
            ax.set_yticks(y_ticks)
            ax.set_yticklabels([f"{y:.0f}" for y in y_ticks])
        else:
            # Keep ticks, but hide labels
            ax.tick_params(labelleft=False)

    sub_title = "Impacts on Buoyant Force".upper()
    ref_temperature = 20
    sub_title += f"\n$(RefBuoyF\\ uses:\\ [freshwater]\\ [water\\_temperature = {ref_temperature:.0f}^\\circ\\mathrm{{C}}]\\ [neoprene\\_thickness = {env_ref['neoprene_thickness']}mm])$"
    sub_title += "\n$(see\\ all\\ assumptions\\ in\\ description)$"
    fig.suptitle(sub_title, fontsize=font_size * 1.2)

    axes[0].set_ylabel(
        "BUOYANT FORCE (N)"
        # "\n(from Archimedes' principle)"
        # "\n(assumption: body is fully submerged)"
        ,
        fontsize=font_size
    )

    # ### Create table data for all body references + set second y-axis with improvements %

    table_data = []
    for i_body_ref, body_ref in enumerate(config["body_references"]):
        body_mass_kg = body_ref["body_mass_kg"]
        body_height_cm = body_ref["body_height_cm"]
        body_surface_area_m2 = compute_body_surface_area(body_mass_kg, body_height_cm)

        ref_body_density = compute_body_density(body_ref["body_fat_percentage"])
        ref_body_volume = compute_body_volume(body_mass_kg, ref_body_density)
        ref_neoprene_volume = compute_neoprene_volume(body_surface_area_m2, env_ref["neoprene_thickness"])
        ref_water_density = compute_water_density(temperature_celsius=env_ref["water_temperature"])
        ref_buoyant_force = compute_buoyant_force(
            ref_water_density, ref_body_volume, ref_neoprene_volume
        )

        body_weight = body_mass_kg * 9.81
        net_force = ref_buoyant_force - body_weight
        buoyancy_ratio = ref_buoyant_force / body_weight

        table_data.append([
            body_ref.get("name", f"#{i_body_ref + 1}"),
            f"{body_mass_kg:.0f}kg",
            f"{body_height_cm:.0f}cm",
            f"{body_ref['body_fat_percentage']:.0f}%",
            f"{ref_buoyant_force:.0f}N",
            f"{body_weight:.0f}N",
            f"{net_force:+.0f}N",  # Add sign
            f"{buoyancy_ratio:.1%}",  # In percent
        ])

        # Add secondary y-axis showing "improvement (percentage)" relative to reference - RIGHTMOST ONLY
        ax2 = axes[-1].twinx()
        ax2.spines['right'].set_position(('outward', 0 + 30 * i_body_ref))
        # Get the y-limits from the primary axis
        y_min, y_max = axes[0].get_ylim()
        # Calculate p range based on force range
        p_min = 100 * (y_min - ref_buoyant_force) / ref_buoyant_force
        p_max = 100 * (y_max - ref_buoyant_force) / ref_buoyant_force
        # Create integer p ticks that span the range
        p_min_int = int(np.floor(p_min))
        p_max_int = int(np.ceil(p_max))
        p_ticks = list(range(p_min_int, p_max_int + 1, 1))
        # Convert percentage values back to force values for positioning
        force_ticks = [ref_buoyant_force * (1 + p/100) for p in p_ticks]

        # Set the ticks and labels
        ax2.set_yticks(force_ticks)

        ax2.set_yticklabels([f"{p}%" if (-2 < p < config['max_improvement']) else "" for p in p_ticks])
        ax2.set_ylim(y_min, y_max)  # Match the primary axis limits
        if i_body_ref == 1:
            # ax2.set_ylabel("% Increase In Buoyant Force", fontsize=font_size, color="black")
            fig.text(
                0.98,  # X-position (far right)
                0.2,  # Y-position (lower vertical placement)  # todo: adjust
                "% Increase in Buoyant Force".upper(),
                fontsize=font_size,
                color="black",
                rotation=90,
                va="bottom",
                ha="center"
            )

        ax2.tick_params(axis='y', labelcolor=f"{body_ref['colour']}")

        # set font size for all subplots
        for ax in axes:
            for item in ax.get_xticklabels() + ax.get_yticklabels() + ax2.get_yticklabels():
                item.set_fontsize(font_size)

    # Table will span all columns in bottom row
    ax_table = fig.add_subplot(gs[0, :])
    ax_table.axis('off')  # hide axes around table

    table = ax_table.table(
        cellText=table_data,
        colLabels=["Body", "Mass", "Height", "Body Fat", "Buoyant Force", "Body Weight", "Net Force ↕", "Buoyancy %"],
        cellLoc='center',
        loc='center'
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.5)

    body_colours = [body_ref["colour"] for i_body_ref, body_ref in enumerate(config["body_references"])]

    # Style the table
    for i in range(len(table_data) + 1):  # +1 for header
        for j in range(len(table_data[0])):
            cell = table[(i, j)]
            if i == 0:
                cell.set_facecolor('white')
                cell.set_text_props(weight='bold', color='k')
            else:
                cell.set_facecolor(body_colours[i-1])

    # ### Plotting and saving figure

    add_watermark(fig=fig)
    plt.tight_layout()
    plt.savefig(media_dir / config["fig_save_name"], dpi=300)
    # plt.show()  # todo: UserWarning: FigureCanvasAgg is non-interactive, and thus cannot be shown


if __name__ == '__main__':
    plot_buoyant_force_comparisons()

