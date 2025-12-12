"""CSV document processor."""

import pandas as pd
from typing import List, Tuple
from pathlib import Path
from app.processors.base import BaseProcessor
from app.core import log_info, log_error


class CSVProcessor(BaseProcessor):
    """
    Processes CSV files to extract structured data.
    
    Converts CSV data to a readable text format for agent processing.
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ['csv']
    
    async def process(self, file_path: str) -> List[Tuple[int, str]]:
        """
        Process CSV file and return formatted content.
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            Single-item list with (1, formatted_content)
            CSV is treated as a single "page"
        """
        try:
            log_info(
                "Processing CSV",
                file=Path(file_path).name
            )
            
            # Validate file
            is_valid, error_msg = await self.validate_file(file_path)
            if not is_valid:
                log_error("CSV validation failed", error=error_msg)
                raise ValueError(error_msg)
            
            # Read CSV with pandas
            df = pd.read_csv(file_path)
            
            # Get basic info
            rows, cols = df.shape
            column_names = list(df.columns)
            
            log_info(
                "CSV loaded",
                file=Path(file_path).name,
                rows=rows,
                columns=cols
            )
            
            # Format content for agent processing
            content_parts = []
            
            # Header information
            content_parts.append(f"CSV FILE: {Path(file_path).name}")
            content_parts.append(f"Rows: {rows}, Columns: {cols}")
            content_parts.append(f"\nColumn Headers:\n{', '.join(column_names)}")
            
            # Data types
            content_parts.append(f"\nColumn Data Types:\n{df.dtypes.to_string()}")
            
            # Summary statistics for numeric columns
            if len(df.select_dtypes(include=['number']).columns) > 0:
                content_parts.append(f"\nNumeric Column Statistics:\n{df.describe().to_string()}")
            
            # First few rows as sample
            sample_size = min(10, rows)
            content_parts.append(f"\nSample Data (first {sample_size} rows):\n{df.head(sample_size).to_string()}")
            
            # Value counts for categorical columns (limited)
            categorical_cols = df.select_dtypes(include=['object']).columns
            if len(categorical_cols) > 0:
                content_parts.append("\nCategorical Column Unique Values:")
                for col in categorical_cols[:5]:  # Limit to first 5 categorical columns
                    unique_count = df[col].nunique()
                    content_parts.append(f"\n{col}: {unique_count} unique values")
                    if unique_count <= 10:  # Show values if few enough
                        content_parts.append(f"  Values: {', '.join(map(str, df[col].unique()[:10]))}")
            
            formatted_content = "\n".join(content_parts)
            
            log_info(
                "CSV processing complete",
                file=Path(file_path).name,
                content_length=len(formatted_content)
            )
            
            # Return as single "page" (page number 1)
            return [(1, formatted_content)]
            
        except Exception as e:
            log_error(
                "CSV processing failed",
                file=Path(file_path).name,
                error=str(e)
            )
            raise
    
    @staticmethod
    def get_summary(file_path: str) -> dict:
        """
        Get summary statistics for CSV file.
        
        Returns:
            Dictionary with summary info
        """
        try:
            df = pd.read_csv(file_path)
            
            return {
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': list(df.columns),
                'numeric_columns': list(df.select_dtypes(include=['number']).columns),
                'categorical_columns': list(df.select_dtypes(include=['object']).columns),
                'missing_values': df.isnull().sum().to_dict()
            }
            
        except Exception as e:
            log_error("Failed to get CSV summary", error=str(e))
            return {}
