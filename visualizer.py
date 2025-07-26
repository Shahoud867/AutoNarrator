import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import os
from typing import List, Dict

try:
    plt.style.use('seaborn-v0_8')
except:
    plt.style.use('default')
sns.set_palette("husl")

def generate_charts(df: pd.DataFrame, output_dir: str = "plots") -> List[str]:
    """Generate appropriate charts based on data types"""
    os.makedirs(output_dir, exist_ok=True)
    chart_files = []
    
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
    categorical_cols = df.select_dtypes(include=['object']).columns
    
    # Numeric distributions
    if len(numeric_cols) > 0:
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        axes = axes.flatten()
        
        for i, col in enumerate(numeric_cols[:4]):
            df[col].hist(bins=20, ax=axes[i], alpha=0.7)
            axes[i].set_title(f'{col} Distribution')
            axes[i].set_xlabel(col)
            axes[i].set_ylabel('Frequency')
        
        for j in range(i+1, 4):
            axes[j].axis('off')
            
        plt.tight_layout()
        hist_file = os.path.join(output_dir, 'numeric_distributions.png')
        plt.savefig(hist_file, dpi=150, bbox_inches='tight')
        plt.close()
        chart_files.append(hist_file)
    
    # Categorical bar plots
    if len(categorical_cols) > 0:
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        axes = axes.flatten()
        
        for i, col in enumerate(categorical_cols[:4]):
            top_values = df[col].value_counts().head(10)
            top_values.plot(kind='bar', ax=axes[i])
            axes[i].set_title(f'{col} Top Values')
            axes[i].tick_params(axis='x', rotation=45)
        
        for j in range(i+1, 4):
            axes[j].axis('off')
            
        plt.tight_layout()
        bar_file = os.path.join(output_dir, 'categorical_distributions.png')
        plt.savefig(bar_file, dpi=150, bbox_inches='tight')
        plt.close()
        chart_files.append(bar_file)
    
    # Correlation heatmap
    if len(numeric_cols) > 1:
        plt.figure(figsize=(10, 8))
        correlation_matrix = df[numeric_cols].corr()
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
        plt.title('Correlation Matrix')
        corr_file = os.path.join(output_dir, 'correlation_matrix.png')
        plt.savefig(corr_file, dpi=150, bbox_inches='tight')
        plt.close()
        chart_files.append(corr_file)
    
    return chart_files