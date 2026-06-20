# SLS MD Average Calculator & Plotter

A robust, highly-configurable Python command-line utility designed to process Selective Laser Sintering Molecular Dynamics (SLS MD) simulation outputs. It extracts structural and thermodynamic property averages across multiple stages and temperatures, consolidating them into an analysis-ready dataset and producing publication-quality visualizations.

## Features

- **Consolidated Outputs**: Combines multiple Excel sheets (such as Start, Middle, End) across temperature levels and processing stages into single unified CSV and Excel datasets.
- **Dynamic Configuration**: Fully configurable target columns, stages processing order, sheet-to-position mappings, and plotting styles via `config.yaml`.
- **Publication-Ready Graphics**: Automatically generates 13 distinct high-DPI (600 DPI) scientific plots tailored to academic research standards.
- **Dual Execution Modes**: Offers a friendly step-by-step Interactive Wizard and a direct CLI parameter flags interface for scripting or automation.

## Project Structure

```text
avg-calculator-for-my-sls-md/
├── calculator.py       # Core data extraction and aggregation logic
├── plotter.py          # Seaborn/Matplotlib visualization pipeline
├── main.py             # CLI parser and Interactive wizard entrypoint
├── config.yaml         # Project configuration details
├── requirements.txt    # Package dependencies
└── README.md           # Documentation
```

## Installation

1. Clone this repository (if not already done).
2. Install the required libraries using pip:

```bash
pip install -r requirements.txt
```

## Configuration (`config.yaml`)

You can edit `config.yaml` to match your local folders and specific spreadsheet names:

- `input_directory`: Path to the top-level samples folder containing temperature subfolders (e.g. `C100`, `C150`).
- `output_csv` & `output_excel`: Paths where consolidated datasets will be saved.
- `stages`: List of stage excel files (e.g., `equili`, `bed`, `laser`, `hold`, `cooling`) mapped to their execution sequence index.
- `positions`: Maps sheet names (e.g. `S`, `M`, `E`) to logical labels (e.g., `Start`, `Middle`, `End`) and sorting sequence.
- `columns`: Key-value map of spreadsheet columns (e.g. `coordination`) to output dataset column names (e.g. `CoordAvg`).
- `plots`: Configures DPI, style themes, font family, and output directory for the graphics.

## Usage

### 1. Interactive Mode
Run the wizard to change paths and run calculations interactively:
```bash
python main.py
```

### 2. Run Complete Pipeline (Calculation + Plotting)
```bash
python main.py --config config.yaml
```

### 3. Calculate Averages Only
```bash
python main.py --calc-only
```

### 4. Plot Existing Consolidated Data Only
```bash
python main.py --plot-only
```

### 5. Override Input Directory
You can override the input directory dynamically via command-line flags without manual config edits:
```bash
python main.py --input-dir "C:\Path\To\Samples"
```

## Generated Visualizations

The tool produces 13 publication-quality plots:
1. **01_coordination_vs_temperature**: Coordination number vs temperature during hold-stage end position.
2. **02_cavity_vs_temperature**: Cavity radius vs temperature during hold-stage end position.
3. **03_displacement_vs_temperature**: Atomic displacement magnitude vs temperature during hold-stage end position.
4. **04_stagewise_coordination**: Line plot overlay of coordination across all simulation stages.
5. **05_stagewise_cavity**: Line plot overlay of cavity radius across all simulation stages.
6. **06_stagewise_displacement**: Line plot overlay of displacement across all simulation stages.
7. **07_coordination_boxplot**: Boxplot distribution of coordination numbers.
8. **08_cavity_boxplot**: Boxplot distribution of cavity radius.
9. **09_displacement_boxplot**: Boxplot distribution of displacement.
10. **10_correlation_heatmap**: Multi-property correlation matrix.
11. **11_coordination_vs_cavity**: Scatter correlation diagram with color-coded temperatures.
12. **12_coordination_vs_displacement**: Scatter correlation showing structure-displacement relationships.
13. **13_cavity_vs_displacement**: Scatter correlation showing cavity size vs displacement.
