"""Excel document processor."""

import pandas as pd
from typing import List, Tuple
from pathlib import Path
from app.processors.base import BaseProcessor
from app.core import log_info, log_error, log_warning


class ExcelProcessor(BaseProcessor):
    """
    Processes Excel files (.xlsx, .xls) to extract structured data.
    
    Handles multiple sheets and converts data to readable text format.
    """
    
    @property
    def supported_extensions(self) -> List[str]:
        return ['xlsx', 'xls']
    
    async def process(self, file_path: str) -> List[Tuple[int, str]]:
        """
        Process Excel file and return formatted content per sheet.
        
        Args:
            file_path: Path to Excel file
            
        Returns:
            List of (sheet_index, formatted_content) tuples
            Each sheet is treated as a "page"
        """
        try:
            log_info(
                "Processing Excel file",
                file=Path(file_path).name
            )
            
            # Validate file
            is_valid, error_msg = await self.validate_file(file_path)
            if not is_valid:
                log_error("Excel validation failed", error=error_msg)
                raise ValueError(error_msg)
            
            # Read Excel file with all sheets
            excel_file = pd.ExcelFile(file_path)
            sheet_names = excel_file.sheet_names
            
            log_info(
                "Excel file loaded",
                file=Path(file_path).name,
                total_sheets=len(sheet_names),
                sheets=sheet_names
            )
            
            pages = []
            
            for idx, sheet_name in enumerate(sheet_names):
                try:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    rows, cols = df.shape
                    
                    log_info(
                        "Processing sheet",
                        sheet=sheet_name,
                        index=idx + 1,
                        rows=rows,
                        columns=cols
                    )
                    
                    # Format content for this sheet
                    content_parts = []
                    
                    # Sheet header
                    content_parts.append(f"EXCEL FILE: {Path(file_path).name}")
                    content_parts.append(f"Sheet: {sheet_name} (Sheet {idx + 1} of {len(sheet_names)})")
                    content_parts.append(f"Rows: {rows}, Columns: {cols}")
                    
                    # Column information
                    column_names = list(df.columns)
                    content_parts.append(f"\nColumn Headers:\n{', '.join(map(str, column_names))}")
                    
                    # Data types
                    content_parts.append(f"\nColumn Data Types:\n{df.dtypes.to_string()}")
                    
                    # Summary statistics for numeric columns
                    if len(df.select_dtypes(include=['number']).columns) > 0:
                        content_parts.append(f"\nNumeric Column Statistics:\n{df.describe().to_string()}")
                    
                    # Sample data
                    sample_size = min(10, rows)
                    if rows > 0:
                        content_parts.append(f"\nSample Data (first {sample_size} rows):\n{df.head(sample_size).to_string()}")
                    
                    # Value information for categorical columns
                    categorical_cols = df.select_dtypes(include=['object']).columns
                    if len(categorical_cols) > 0:
                        content_parts.append("\nCategorical Column Information:")
                        for col in categorical_cols[:5]:  # Limit to first 5
                            unique_count = df[col].nunique()
                            content_parts.append(f"\n{col}: {unique_count} unique values")
                            if unique_count <= 10:
                                content_parts.append(f"  Values: {', '.join(map(str, df[col].unique()[:10]))}")
                    
                    formatted_content = "\n".join(content_parts)
                    
                    # Add as page (sheet number as page number)
                    pages.append((idx + 1, formatted_content))
                    
                except Exception as e:
                    log_error(
                        "Error processing sheet",
                        sheet=sheet_name,
                        error=str(e)
                    )
                    pages.append((idx + 1, f"[Error processing sheet '{sheet_name}': {str(e)}]"))
            
            log_info(
                "Excel processing complete",
                file=Path(file_path).name,
                sheets_processed=len(pages)
            )
            
            return pages
            
        except Exception as e:
            log_error(
                "Excel processing failed",
                file=Path(file_path).name,
                error=str(e)
            )
            raise
    
    @staticmethod
    def get_summary(file_path: str) -> dict:
        """
        Get summary information for Excel file.
        
        Returns:
            Dictionary with file summary
        """
        try:
            excel_file = pd.ExcelFile(file_path)
            sheet_names = excel_file.sheet_names
            
            summary = {
                'total_sheets': len(sheet_names),
                'sheet_names': sheet_names,
                'sheets': {}
            }
            
            # Get info for each sheet
            for sheet_name in sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                summary['sheets'][sheet_name] = {
                    'rows': len(df),
                    'columns': len(df.columns),
                    'column_names': list(df.columns)
                }
            
            return summary
            
        except Exception as e:
            log_error("Failed to get Excel summary", error=str(e))
            return {}
