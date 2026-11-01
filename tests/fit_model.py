from pathlib import Path

from mortality_forecasting.core._base_model import Model
from mortality_forecasting.data_processing._data_loader import MortalityDataset


INPUTS_DIR = Path(__file__).parent / "data"

def load_and_fit_model(country_codes: str | list[str], model: Model) -> Model:
    if isinstance(country_codes, str):
        country_codes = [country_codes]

    files_to_load = {
        country_code: {
            "E": INPUTS_DIR / f"{country_code}_Exposures.csv",
            "D": INPUTS_DIR / f"{country_code}_Deaths.csv",
            "M": INPUTS_DIR / f"{country_code}_Mortalities.csv"
        }
        for country_code in country_codes
    }
    data = MortalityDataset.load_from_files(files_to_load)
    return model.fit(data)