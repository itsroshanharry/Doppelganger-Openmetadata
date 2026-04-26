import pandas as pd
from typing import Dict, Optional
from sdv.metadata import Metadata
from sdv.single_table import GaussianCopulaSynthesizer


class SynthesisAgent:
    """
    Uses the SDV GaussianCopulaSynthesizer to learn real data distributions
    and generate a statistically equivalent but privacy-safe synthetic dataset.
    """

    def __init__(self, pii_columns: Optional[Dict[str, str]] = None):
        """
        Args:
            pii_columns: dict mapping column_name -> sdtype for PII anonymization.
                         e.g. {"email": "email", "phone": "phone_number", "full_name": "name"}
        """
        self.pii_columns = pii_columns or {}

    def synthesize(self, real_df: pd.DataFrame, num_rows: int = 1000) -> pd.DataFrame:
        """
        Fit a GaussianCopula model on real_df and sample num_rows of synthetic data.
        """
        if real_df.empty:
            raise ValueError("Cannot synthesize from empty dataset")

        metadata = Metadata.detect_from_dataframe(real_df)

        for col_name, sdtype in self.pii_columns.items():
            if col_name in real_df.columns:
                metadata.update_column(
                    column_name=col_name,
                    sdtype=sdtype,
                    pii=True,
                )

        synthesizer = GaussianCopulaSynthesizer(
            metadata,
            enforce_min_max_values=True,
            enforce_rounding=True,
            default_distribution="norm",
        )

        synthesizer.fit(real_df)
        synthetic_df = synthesizer.sample(num_rows=num_rows)

        return synthetic_df

    def evaluate(self, real_df: pd.DataFrame, synthetic_df: pd.DataFrame) -> float:
        """Returns an overall quality score (0.0 to 1.0)."""
        from sdv.evaluation.single_table import evaluate_quality
        metadata = Metadata.detect_from_dataframe(real_df)
        report = evaluate_quality(real_df, synthetic_df, metadata)
        return report.get_score()
