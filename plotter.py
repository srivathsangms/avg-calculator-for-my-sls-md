import os
import yaml
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def load_config(config_path="config.yaml"):
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def generate_plots(df=None, config_path="config.yaml"):
    """
    Generates 13 publication-quality plots based on the final dataset
    and settings defined in config.yaml.
    """
    config = load_config(config_path)
    
    # Load dataset if not passed in directly
    if df is None:
        excel_path = config.get("output_excel", "final_dataset.xlsx")
        if not os.path.exists(excel_path):
            csv_path = config.get("output_csv", "final_dataset.csv")
            if os.path.exists(csv_path):
                df = pd.read_csv(csv_path)
            else:
                raise FileNotFoundError(f"Neither CSV nor Excel output file could be found to plot. Run calculation first.")
        else:
            df = pd.read_excel(excel_path)
            
    plot_config = config.get("plots", {})
    dpi = plot_config.get("dpi", 600)
    style = plot_config.get("style", "whitegrid")
    output_dir = plot_config.get("output_dir", "plots")
    font_family = plot_config.get("font_family", "DejaVu Sans")
    font_size = plot_config.get("font_size", 11)
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Set aesthetics
    sns.set_style(style)
    plt.rcParams.update({
        'font.size': font_size,
        'axes.labelsize': font_size,
        'axes.titlesize': font_size + 2,
        'xtick.labelsize': font_size - 1,
        'ytick.labelsize': font_size - 1,
        'font.family': font_family
    })
    
    # Identify configured column mappings to match database
    col_mapping = config.get("columns", {})
    coord_col = col_mapping.get("coordination", "CoordAvg")
    cav_col = col_mapping.get("cavity radius", "CavAvg")
    disp_col = col_mapping.get("displacement magnitude", "DispAvg")
    vol_col = col_mapping.get("atomic volume", "VolAvg")
    
    # Filter for HOLD - END stage data if present
    hold_end = df[
        (df["Stage"].str.lower() == "hold") & 
        (df["Position"].str.lower() == "end")
    ].sort_values("Temp")
    
    has_hold_end = not hold_end.empty
    if not has_hold_end:
        print("WARNING: 'hold' stage and 'End' position not found in dataset. Skipping hold-end specific line plots.")
        
    print(f"\nGenerating publication-quality plots in: {output_dir}")
    
    # Helper plotting routine
    def save_fig(name):
        path = os.path.join(output_dir, name)
        plt.tight_layout()
        plt.savefig(path, dpi=dpi)
        plt.close()
        print(f"  [OK] Saved plot: {name}")

    # 1. Coordination Number vs Temperature (Hold-End)
    if has_hold_end and coord_col in hold_end.columns:
        plt.figure(figsize=(7, 4.5))
        plt.plot(hold_end["Temp"], hold_end[coord_col], marker='o', color='#1f77b4', linewidth=2)
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Coordination Number (-)")
        plt.title("Coordination Number vs Temperature (Hold-End)")
        plt.grid(True, linestyle="--", alpha=0.6)
        save_fig("01_coordination_vs_temperature.png")

    # 2. Cavity Radius vs Temperature (Hold-End)
    if has_hold_end and cav_col in hold_end.columns:
        plt.figure(figsize=(7, 4.5))
        plt.plot(hold_end["Temp"], hold_end[cav_col], marker='o', color='#2ca02c', linewidth=2)
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Cavity Radius (Å)")
        plt.title("Cavity Radius vs Temperature (Hold-End)")
        plt.grid(True, linestyle="--", alpha=0.6)
        save_fig("02_cavity_vs_temperature.png")

    # 3. Displacement Magnitude vs Temperature (Hold-End)
    if has_hold_end and disp_col in hold_end.columns:
        plt.figure(figsize=(7, 4.5))
        plt.plot(hold_end["Temp"], hold_end[disp_col], marker='o', color='#d62728', linewidth=2)
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Displacement Magnitude (Å)")
        plt.title("Displacement Magnitude vs Temperature (Hold-End)")
        plt.grid(True, linestyle="--", alpha=0.6)
        save_fig("03_displacement_vs_temperature.png")

    # 4. Stage-wise Coordination
    if coord_col in df.columns:
        plt.figure(figsize=(8.5, 5))
        sns.lineplot(data=df, x="Temp", y=coord_col, hue="Stage", marker="o", palette="tab10")
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Coordination Number (-)")
        plt.title("Stage-wise Coordination Number")
        plt.legend(title="Stage", bbox_to_anchor=(1.02, 1), loc='upper left')
        save_fig("04_stagewise_coordination.png")

    # 5. Stage-wise Cavity
    if cav_col in df.columns:
        plt.figure(figsize=(8.5, 5))
        sns.lineplot(data=df, x="Temp", y=cav_col, hue="Stage", marker="o", palette="tab10")
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Cavity Radius (Å)")
        plt.title("Stage-wise Cavity Radius")
        plt.legend(title="Stage", bbox_to_anchor=(1.02, 1), loc='upper left')
        save_fig("05_stagewise_cavity.png")

    # 6. Stage-wise Displacement
    if disp_col in df.columns:
        plt.figure(figsize=(8.5, 5))
        sns.lineplot(data=df, x="Temp", y=disp_col, hue="Stage", marker="o", palette="tab10")
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Displacement Magnitude (Å)")
        plt.title("Stage-wise Displacement Magnitude")
        plt.legend(title="Stage", bbox_to_anchor=(1.02, 1), loc='upper left')
        save_fig("06_stagewise_displacement.png")

    # 7. Coordination Distribution Boxplot
    if coord_col in df.columns:
        plt.figure(figsize=(7, 4.5))
        sns.boxplot(data=df, x="Temp", y=coord_col, hue="Temp", palette="Blues", legend=False)
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Coordination Number (-)")
        plt.title("Coordination Number Distribution")
        save_fig("07_coordination_boxplot.png")

    # 8. Cavity Distribution Boxplot
    if cav_col in df.columns:
        plt.figure(figsize=(7, 4.5))
        sns.boxplot(data=df, x="Temp", y=cav_col, hue="Temp", palette="Greens", legend=False)
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Cavity Radius (Å)")
        plt.title("Cavity Radius Distribution")
        save_fig("08_cavity_boxplot.png")

    # 9. Displacement Distribution Boxplot
    if disp_col in df.columns:
        plt.figure(figsize=(7, 4.5))
        sns.boxplot(data=df, x="Temp", y=disp_col, hue="Temp", palette="Reds", legend=False)
        plt.xlabel("Temperature (°C)")
        plt.ylabel("Displacement Magnitude (Å)")
        plt.title("Displacement Distribution")
        save_fig("09_displacement_boxplot.png")

    # 10. Correlation Matrix Heatmap
    corr_cols = [c for c in ["Temp", coord_col, vol_col, cav_col, disp_col] if c in df.columns]
    if len(corr_cols) > 1:
        plt.figure(figsize=(7, 5))
        corr = df[corr_cols].corr()
        sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f", square=True, cbar_kws={"shrink": .8})
        plt.title("Correlation Matrix")
        save_fig("10_correlation_heatmap.png")

    # 11. Coordination vs Cavity Scatter
    if coord_col in df.columns and cav_col in df.columns:
        plt.figure(figsize=(7, 4.5))
        sns.scatterplot(data=df, x=coord_col, y=cav_col, hue="Temp", palette="viridis", s=80, alpha=0.8)
        plt.xlabel("Coordination Number (-)")
        plt.ylabel("Cavity Radius (Å)")
        plt.title("Coordination Number vs Cavity Radius")
        plt.legend(title="Temp (°C)", bbox_to_anchor=(1.02, 1), loc='upper left')
        save_fig("11_coordination_vs_cavity.png")

    # 12. Coordination vs Displacement Scatter
    if coord_col in df.columns and disp_col in df.columns:
        plt.figure(figsize=(7, 4.5))
        sns.scatterplot(data=df, x=coord_col, y=disp_col, hue="Temp", palette="viridis", s=80, alpha=0.8)
        plt.xlabel("Coordination Number (-)")
        plt.ylabel("Displacement Magnitude (Å)")
        plt.title("Coordination Number vs Displacement")
        plt.legend(title="Temp (°C)", bbox_to_anchor=(1.02, 1), loc='upper left')
        save_fig("12_coordination_vs_displacement.png")

    # 13. Cavity vs Displacement Scatter
    if cav_col in df.columns and disp_col in df.columns:
        plt.figure(figsize=(7, 4.5))
        sns.scatterplot(data=df, x=cav_col, y=disp_col, hue="Temp", palette="viridis", s=80, alpha=0.8)
        plt.xlabel("Cavity Radius (Å)")
        plt.ylabel("Displacement Magnitude (Å)")
        plt.title("Cavity Radius vs Displacement")
        plt.legend(title="Temp (°C)", bbox_to_anchor=(1.02, 1), loc='upper left')
        save_fig("13_cavity_vs_displacement.png")

    print(f"\nAll publication quality plots generated successfully in '{output_dir}'!\n")

if __name__ == "__main__":
    generate_plots()
