import os
import re
import yaml
import pandas as pd
from pathlib import Path

def load_config(config_path="config.yaml"):
    """Loads configuration details from a YAML file."""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def extract_temperature(folder_name):
    """Robustly extracts temperature digits from a folder name (e.g. C100 -> 100, 150C -> 150)."""
    match = re.search(r"\d+", folder_name)
    if match:
        return int(match.group())
    raise ValueError(f"Could not parse temperature from folder name: {folder_name}")

def calculate_averages(config_path="config.yaml"):
    """
    Core function that iterates through temperature directories,
    processes Excel files matching configured stages,
    reads position sheets, computes averages, and saves results.
    """
    config = load_config(config_path)
    
    input_dir = Path(config["input_directory"])
    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory does not exist: {input_dir}")
        
    stages_config = config.get("stages", {})
    positions_config = config.get("positions", {})
    columns_config = config.get("columns", {})
    
    rows = []
    sheet_map = {sheet: pos_info["label"] for sheet, pos_info in positions_config.items()}
    
    # Iterate through temperature folders
    for temp_folder in sorted(input_dir.iterdir()):
        if not temp_folder.is_dir():
            continue
            
        try:
            temp_val = extract_temperature(temp_folder.name)
        except ValueError:
            print(f"Skipping folder (not a valid temperature name): {temp_folder.name}")
            continue
            
        print(f"\nProcessing Temperature Folder: {temp_folder.name} (Value: {temp_val}°C)")
        
        # Traverse files in temperature folder
        for excel_file in temp_folder.glob("*.xlsx"):
            # Skip Excel lock/temporary files
            if excel_file.name.startswith("~$"):
                continue
                
            stage_name = excel_file.stem.lower()
            if stage_name not in stages_config:
                print(f"Skipping file '{excel_file.name}' (not listed in configured stages)")
                continue
                
            print(f"  Reading File: {excel_file.name}")
            
            try:
                xls = pd.ExcelFile(excel_file)
                
                # Check for sheet matches
                for sheet in positions_config.keys():
                    if sheet not in xls.sheet_names:
                        print(f"    WARNING: Sheet '{sheet}' not found in {excel_file.name}")
                        continue
                        
                    df = pd.read_excel(excel_file, sheet_name=sheet)
                    
                    # Convert column names to lowercase and strip whitespace
                    df.columns = [str(c).strip().lower() for c in df.columns]
                    
                    # Compute averages dynamically based on column mappings
                    row = {
                        "Temp": temp_val,
                        "Stage": stage_name,
                        "Position": sheet_map[sheet]
                    }
                    
                    for raw_col, output_name in columns_config.items():
                        raw_col_lower = raw_col.strip().lower()
                        if raw_col_lower in df.columns:
                            row[output_name] = df[raw_col_lower].mean()
                        else:
                            row[output_name] = None
                            print(f"    WARNING: Column '{raw_col}' not found in sheet '{sheet}' of {excel_file.name}")
                            
                    rows.append(row)
                    
            except Exception as e:
                print(f"  ERROR processing file '{excel_file.name}': {e}")
                
    if not rows:
        print("\nNo rows could be extracted. Please check your config parameters and data.")
        return pd.DataFrame()
        
    dataset = pd.DataFrame(rows)
    
    # Sort dataset by Stage and Position Order as specified in configuration
    stage_order = {stage: order for stage, order in stages_config.items()}
    position_order = {pos_info["label"]: pos_info["order"] for pos_info in positions_config.values()}
    
    dataset["StageOrder"] = dataset["Stage"].map(stage_order)
    dataset["PositionOrder"] = dataset["Position"].map(position_order)
    
    # Sort values
    dataset = dataset.sort_values(by=["Temp", "StageOrder", "PositionOrder"])
    
    # Drop sorting helper columns
    dataset = dataset.drop(columns=["StageOrder", "PositionOrder"])
    
    # Save files
    out_csv = config.get("output_csv", "final_dataset.csv")
    out_excel = config.get("output_excel", "final_dataset.xlsx")
    
    dataset.to_csv(out_csv, index=False)
    dataset.to_excel(out_excel, index=False)
    
    print(f"\n====================================")
    print(f"DATASET CREATED SUCCESSFULLY")
    print(f"Total Rows: {len(dataset)}")
    print(f"Saved CSV to: {out_csv}")
    print(f"Saved Excel to: {out_excel}")
    print(f"====================================\n")
    
    return dataset

if __name__ == "__main__":
    calculate_averages()
