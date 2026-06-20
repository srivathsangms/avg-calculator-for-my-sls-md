import os
import argparse
import sys
import yaml
from calculator import calculate_averages
from plotter import generate_plots

def load_yaml(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def save_yaml(data, path):
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, default_flow_style=False)

def run_interactive(config_path):
    print("=" * 60)
    print("    SLS MD Average Calculator & Plotter - Interactive Wizard")
    print("=" * 60)
    
    # Load config defaults
    if os.path.exists(config_path):
        try:
            config = load_yaml(config_path)
        except Exception:
            config = {}
    else:
        config = {}
        
    current_input_dir = config.get("input_directory", r"C:\Users\sriva\Desktop\samples\7030")
    print(f"Current Input Directory: {current_input_dir}")
    new_input_dir = input("Enter new input directory path (leave blank to keep current): ").strip()
    if new_input_dir:
        config["input_directory"] = new_input_dir
        try:
            save_yaml(config, config_path)
            print(f"Updated configuration file '{config_path}' with new input directory.")
        except Exception as e:
            print(f"Could not save changes to config file: {e}")
            
    print("\nSelect task to execute:")
    print("1) Calculate Averages & Generate consolidated datasets (CSV/Excel)")
    print("2) Generate Plots from existing consolidated datasets")
    print("3) Run Both (Calculation and Plotting)")
    print("4) Exit")
    
    choice = input("Enter choice (1-4): ").strip()
    if choice == "1":
        print("\n--> Starting data calculation...")
        calculate_averages(config_path)
    elif choice == "2":
        print("\n--> Starting plotting pipeline...")
        generate_plots(config_path=config_path)
    elif choice == "3":
        print("\n--> Starting data calculation & plotting pipeline...")
        df = calculate_averages(config_path)
        generate_plots(df=df, config_path=config_path)
    else:
        print("Exiting.")
        sys.exit(0)

def main():
    parser = argparse.ArgumentParser(
        description="Consolidate SLS MD simulation data averages and generate publication-quality plots."
    )
    parser.add_argument(
        "--config", 
        default="config.yaml", 
        help="Path to the config.yaml file (default: config.yaml)"
    )
    parser.add_argument(
        "--input-dir", 
        help="Override the input directory specified in the config.yaml"
    )
    parser.add_argument(
        "--calc-only", 
        action="store_true", 
        help="Calculate averages and create CSV/Excel files only (no plotting)"
    )
    parser.add_argument(
        "--plot-only", 
        action="store_true", 
        help="Generate plots from existing consolidated files only (no calculation)"
    )
    parser.add_argument(
        "--interactive", "-i", 
        action="store_true", 
        help="Run in interactive wizard mode"
    )
    
    args = parser.parse_args()
    
    # Check for interactive mode
    if args.interactive or len(sys.argv) == 1:
        run_interactive(args.config)
        return
        
    # Override configuration if --input-dir is passed
    if args.input_dir:
        if os.path.exists(args.config):
            try:
                config = load_yaml(args.config)
                config["input_directory"] = args.input_dir
                save_yaml(config, args.config)
                print(f"Overrode input directory in config to: {args.input_dir}")
            except Exception as e:
                print(f"WARNING: Could not update configuration file with overridden path: {e}")
        else:
            print(f"ERROR: Config file '{args.config}' not found. Cannot override input directory.")
            sys.exit(1)
            
    if args.calc_only:
        calculate_averages(args.config)
    elif args.plot_only:
        generate_plots(config_path=args.config)
    else:
        # Run both
        df = calculate_averages(args.config)
        generate_plots(df=df, config_path=args.config)

if __name__ == "__main__":
    main()
