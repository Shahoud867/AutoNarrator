import pandas as pd
import numpy as np
from typing import Dict, Any

def load_csv(file) -> pd.DataFrame:
    """Load CSV file and return DataFrame"""
    return pd.read_csv(file)

def profile_data(df: pd.DataFrame) -> Dict[str, Any]:
    """Generate comprehensive data profile"""
    profile = {
        'shape': df.shape,
        'columns': list(df.columns),
        'dtypes': df.dtypes.to_dict(),
        'missing_values': df.isnull().sum().to_dict(),
        'numeric_summary': df.describe().to_dict() if len(df.select_dtypes(include=[np.number]).columns) > 0 else {},
        'categorical_summary': {col: df[col].value_counts().head().to_dict() 
                              for col in df.select_dtypes(include=['object']).columns}
    }
    return profile

def detect_column_types(df: pd.DataFrame) -> Dict[str, str]:
    """Detect and categorize column types"""
    types = {}
    for col in df.columns:
        if df[col].dtype in ['int64', 'float64']:
            types[col] = 'numeric'
        elif df[col].dtype == 'object':
            if df[col].nunique() < len(df) * 0.5:
                types[col] = 'categorical'
            else:
                types[col] = 'text'
        else:
            types[col] = 'other'
    return types