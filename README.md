# SpectralDataViewer

A Python tool for parsing, analyzing, and visualizing spectral glass data files.

## Features
- Parses spectral data files with metadata and tabular wavelength data
- Stores data in a pandas DataFrame
- Visualizes reflectance and transmittance with seaborn/matplotlib
- Highlights UV, Visible, Near-IR, and IR bands on plots
- Saves plots and summary statistics to files

## Requirements
- Python 3.8+
- pandas
- numpy
- matplotlib
- seaborn

All dependencies are installed automatically in the provided virtual environment.

## Usage

### 1. Prepare your spectral data file
The file should contain metadata in curly braces `{}` followed by tabular data:

```
{ Product Name: ExampleGlass }
{ Manufacturer: ExampleCorp }
...more metadata...
300    0    0.0471    0.2388
305    0    0.0469    0.2468
...more data...
```

Columns: Wavelength (nm), Reflectance Front, Transmittance, Reflectance Back

### 2. Run the program

Open a terminal in the project directory and run:

```
python main.py path/to/your/datafile.txt
```

Optional arguments:
- `--output-dir DIR` : Save output files to a specific directory

Example:
```
python main.py "J:/path/to/your/file.txt" --output-dir results
```

### 3. Output
- `{filename}_combined.png` : Combined plot of all measurements
- `{filename}_comparison.png` : Separate subplots for each measurement
- `{filename}_statistics.csv` : Summary statistics by wavelength band

## Troubleshooting
- If you see errors about `tkinter` or `init.tcl`, the program is set to use a non-interactive backend and will only save plots to files.
- If you need to install dependencies manually, run:
  ```
  pip install pandas numpy matplotlib seaborn
  ```

## License
MIT

## Author
mgardner
