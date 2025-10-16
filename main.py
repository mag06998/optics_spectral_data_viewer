import pandas as pd
import seaborn as sns
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend (no tkinter needed)
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import re
import argparse
import sys


class SpectralDataParser:
    """Parser for spectral glass data files."""
    
    def __init__(self, filepath):
        self.filepath = filepath
        self.metadata = {}
        self.data = None
        
    def parse_file(self):
        """Parse the spectral data file into metadata and dataframe."""
        with open(self.filepath, 'r') as f:
            lines = f.readlines()
        
        # Parse metadata (lines starting with {)
        data_start_idx = 0
        for i, line in enumerate(lines):
            line = line.strip()
            if line.startswith('{'):
                # Extract metadata
                content = line.strip('{}').strip()
                if ':' in content:
                    key, value = content.split(':', 1)
                    self.metadata[key.strip()] = value.strip()
            elif line and not line.startswith('{'):
                # Found start of numeric data
                data_start_idx = i
                break
        
        # Parse numeric data
        wavelengths = []
        reflectance_front = []
        transmittance = []
        reflectance_back = []
        
        for line in lines[data_start_idx:]:
            line = line.strip()
            if line and not line.startswith('{'):
                parts = line.split()
                if len(parts) == 4:
                    try:
                        wavelengths.append(float(parts[0]))
                        reflectance_front.append(float(parts[1]))
                        transmittance.append(float(parts[2]))
                        reflectance_back.append(float(parts[3]))
                    except ValueError:
                        continue
        
        # Create DataFrame
        self.data = pd.DataFrame({
            'Wavelength (nm)': wavelengths,
            'Reflectance Front': reflectance_front,
            'Transmittance': transmittance,
            'Reflectance Back': reflectance_back
        })
        
        return self.data, self.metadata


class SpectralPlotter:
    """Visualizer for spectral glass data."""
    
    # Define wavelength bands
    BANDS = {
        'UV': {'range': (280, 380), 'color': '#9370DB', 'label': 'UV'},
        'Visible': {'range': (380, 700), 'color': '#FFD700', 'label': 'Visible'},
        'NIR': {'range': (700, 1400), 'color': '#DC143C', 'label': 'Near-IR'},
        'IR': {'range': (1400, 2500), 'color': '#8B0000', 'label': 'IR'}
    }
    
    def __init__(self, data, metadata=None):
        self.data = data
        self.metadata = metadata or {}
        
    def plot_spectral_data(self, figsize=(14, 8)):
        """Create a comprehensive plot of spectral data with band annotations."""
        
        # Set style
        sns.set_style("whitegrid")
        sns.set_palette("husl")
        
        fig, ax = plt.subplots(figsize=figsize)
        
        # Plot data
        ax.plot(self.data['Wavelength (nm)'], self.data['Reflectance Front'], 
                label='Reflectance Front', linewidth=2, alpha=0.8)
        ax.plot(self.data['Wavelength (nm)'], self.data['Transmittance'], 
                label='Transmittance', linewidth=2, alpha=0.8)
        ax.plot(self.data['Wavelength (nm)'], self.data['Reflectance Back'], 
                label='Reflectance Back', linewidth=2, alpha=0.8)
        
        # Add wavelength band backgrounds
        y_min, y_max = ax.get_ylim()
        for band_name, band_info in self.BANDS.items():
            start, end = band_info['range']
            ax.axvspan(start, end, alpha=0.1, color=band_info['color'], zorder=0)
            
            # Add band label at the top
            mid_point = (start + end) / 2
            ax.text(mid_point, y_max * 0.95, band_info['label'], 
                   ha='center', va='top', fontsize=10, 
                   fontweight='bold', color=band_info['color'],
                   bbox=dict(boxstyle='round,pad=0.5', facecolor='white', 
                            edgecolor=band_info['color'], alpha=0.7))
        
        # Customize plot
        ax.set_xlabel('Wavelength (nm)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Value', fontsize=12, fontweight='bold')
        
        # Create title from metadata
        product_name = self.metadata.get('Product Name', 'Spectral Data')
        manufacturer = self.metadata.get('Manufacturer', '')
        title = f'{product_name}'
        if manufacturer:
            title += f' - {manufacturer}'
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        
        # Add legend
        ax.legend(loc='upper right', fontsize=10, framealpha=0.9)
        
        # Add grid
        ax.grid(True, alpha=0.3)
        
        # Set x-axis limits based on data
        ax.set_xlim(self.data['Wavelength (nm)'].min(), 
                   self.data['Wavelength (nm)'].max())
        
        plt.tight_layout()
        return fig, ax
    
    def plot_comparison(self, figsize=(14, 10)):
        """Create separate subplots for each measurement type."""
        
        sns.set_style("whitegrid")
        
        fig, axes = plt.subplots(3, 1, figsize=figsize, sharex=True)
        
        measurements = [
            ('Reflectance Front', 'tab:blue'),
            ('Transmittance', 'tab:orange'),
            ('Reflectance Back', 'tab:green')
        ]
        
        for idx, (measurement, color) in enumerate(measurements):
            ax = axes[idx]
            
            # Plot data
            ax.plot(self.data['Wavelength (nm)'], self.data[measurement], 
                   color=color, linewidth=2, alpha=0.8)
            
            # Add wavelength band backgrounds
            y_min, y_max = ax.get_ylim()
            for band_name, band_info in self.BANDS.items():
                start, end = band_info['range']
                ax.axvspan(start, end, alpha=0.1, color=band_info['color'], zorder=0)
            
            # Customize subplot
            ax.set_ylabel(measurement, fontsize=11, fontweight='bold')
            ax.grid(True, alpha=0.3)
            
            # Add band labels only on top subplot
            if idx == 0:
                for band_name, band_info in self.BANDS.items():
                    start, end = band_info['range']
                    mid_point = (start + end) / 2
                    ax.text(mid_point, y_max * 0.95, band_info['label'], 
                           ha='center', va='top', fontsize=9, 
                           fontweight='bold', color=band_info['color'],
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='white', 
                                    edgecolor=band_info['color'], alpha=0.7))
        
        # Set x-label only on bottom subplot
        axes[-1].set_xlabel('Wavelength (nm)', fontsize=12, fontweight='bold')
        
        # Add overall title
        product_name = self.metadata.get('Product Name', 'Spectral Data')
        fig.suptitle(product_name, fontsize=14, fontweight='bold', y=0.995)
        
        plt.tight_layout()
        return fig, axes
    
    def get_summary_statistics(self):
        """Calculate summary statistics for each wavelength band."""
        
        stats = []
        for band_name, band_info in self.BANDS.items():
            start, end = band_info['range']
            mask = (self.data['Wavelength (nm)'] >= start) & (self.data['Wavelength (nm)'] <= end)
            band_data = self.data[mask]
            
            if len(band_data) > 0:
                stats.append({
                    'Band': band_name,
                    'Wavelength Range': f"{start}-{end} nm",
                    'Avg Reflectance Front': band_data['Reflectance Front'].mean(),
                    'Avg Transmittance': band_data['Transmittance'].mean(),
                    'Avg Reflectance Back': band_data['Reflectance Back'].mean(),
                })
        
        return pd.DataFrame(stats)


def main():
    """Main function to parse and visualize spectral data."""
    
    # Set up argument parser
    parser_args = argparse.ArgumentParser(
        description='Parse and visualize spectral glass data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py data.txt
  python main.py data.txt --output-dir plots
  python main.py data.txt --no-show
        """
    )
    
    parser_args.add_argument(
        'filepath',
        type=str,
        help='Path to the spectral data file'
    )
    
    parser_args.add_argument(
        '--output-dir',
        type=str,
        default='.',
        help='Directory to save output plots (default: current directory)'
    )
    
    parser_args.add_argument(
        '--no-show',
        action='store_true',
        help='Do not display plots (only save to files)'
    )
    
    args = parser_args.parse_args()
    
    # Check if file exists
    filepath = Path(args.filepath)
    if not filepath.exists():
        print(f"Error: File '{filepath}' not found.")
        sys.exit(1)
    
    # Create output directory if it doesn't exist
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Parse the file
    print(f"Parsing file: {filepath}")
    parser = SpectralDataParser(filepath)
    data, metadata = parser.parse_file()
    
    print("\nParsed Metadata:")
    for key, value in metadata.items():
        print(f"  {key}: {value}")
    
    print(f"\nData shape: {data.shape}")
    print("\nFirst few rows:")
    print(data.head())
    
    print("\nLast few rows:")
    print(data.tail())
    
    # Create plotter
    plotter = SpectralPlotter(data, metadata)
    
    # Get summary statistics
    print("\nSummary Statistics by Wavelength Band:")
    stats = plotter.get_summary_statistics()
    print(stats.to_string(index=False))
    
    # Create plots
    print("\nGenerating plots...")
    
    # Generate output filenames based on input filename
    base_name = filepath.stem
    
    # Combined plot
    fig1, ax1 = plotter.plot_spectral_data()
    output_file1 = output_dir / f'{base_name}_combined.png'
    plt.savefig(output_file1, dpi=300, bbox_inches='tight')
    print(f"Saved: {output_file1}")
    
    # Comparison plot
    fig2, axes2 = plotter.plot_comparison()
    output_file2 = output_dir / f'{base_name}_comparison.png'
    plt.savefig(output_file2, dpi=300, bbox_inches='tight')
    print(f"Saved: {output_file2}")
    
    # Save summary statistics to CSV
    stats_file = output_dir / f'{base_name}_statistics.csv'
    stats.to_csv(stats_file, index=False)
    print(f"Saved statistics: {stats_file}")
    
    # Note: Using non-interactive backend (Agg), so plt.show() is disabled
    # All plots are saved to files automatically
    plt.close('all')
    
    print("\nDone!")


if __name__ == "__main__":
    main()
