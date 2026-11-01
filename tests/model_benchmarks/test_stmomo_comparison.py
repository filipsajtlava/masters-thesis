import json
from pathlib import Path

import numpy as np
import pytest

from mortality_forecasting.models import LeeCarterModel, RenshawHabermanModel
from mortality_forecasting.forecasting import RandomWalkWithDrift
from mortality_forecasting import config
from tests.fit_model import load_and_fit_model


OUTPUTS_DIR = Path(__file__).parent / "outputs"

@pytest.mark.parametrize(
    "country_code",
    ["GBRTENW", "SYNTHETIC"]
)
def test_lc_estimation(country_code: str) -> None:
    param_file_dir = OUTPUTS_DIR / f"{country_code}_est_params_lc_SVD.json"
    with param_file_dir.open("r", encoding="utf-8") as f:
        stmomo_reference = json.load(f)
    model = load_and_fit_model(country_code, LeeCarterModel(method="SVD"))

    for param in ["ax", "bx", "kt"]:
        np.testing.assert_allclose(
            np.squeeze(model.parameters_[param]),
            stmomo_reference["parameters"][param],
            rtol=1e-3,
            atol=1e-4
        )

@pytest.mark.parametrize(
    "country_code, initialization",
    [
        ("GBRTENW", "naive"),
        ("GBRTENW", "SVD"),
        ("SYNTHETIC", "naive"),
        ("SYNTHETIC", "SVD")
    ]
)
def test_glm_estimation(
        country_code: str,
        initialization: str
    ) -> None:
    param_file_dir = OUTPUTS_DIR / f"{country_code}_est_params_lc_poisson.json"
    with param_file_dir.open("r", encoding="utf-8") as f:
        stmomo_reference = json.load(f)
    model = load_and_fit_model(country_code, LeeCarterModel(
        method="poisson", num_initialization=initialization
    ))

    for param in ["ax", "bx", "kt"]:
        np.testing.assert_allclose(
            np.squeeze(model.parameters_[param]), 
            stmomo_reference["parameters"][param], 
            rtol=1e-3, 
            atol=1e-4
        )

@pytest.mark.parametrize(
    "dataset_prefix, method",
    [
        ("GBRTENW", "SVD"),
        ("GBRTENW", "poisson"),
        ("SYNTHETIC", "SVD"),     
        ("SYNTHETIC", "poisson")
    ]
)
def test_rwd_forecast(dataset_prefix: str, method: str) -> None:
    param_file_dir = OUTPUTS_DIR / f"{dataset_prefix}_est_params_lc_{method}.json"
    with param_file_dir.open("r", encoding="utf-8") as f:
        stmomo_parameters = json.load(f)
    model = load_and_fit_model(dataset_prefix, LeeCarterModel(method=method))

    steps = len(stmomo_parameters["forecasts"]["kt"]["point"])
    forecasted_data = model.forecast(RandomWalkWithDrift(simulations=100000), steps=steps, alpha=0.05)

    for bound in ["lower", "point", "upper"]:
        np.testing.assert_allclose(
            np.squeeze(forecasted_data.parameters_["kt"].sel({config.BOUND_DIM: bound})),
            stmomo_parameters["forecasts"]["kt"][bound],
            rtol=1e-2,
            atol=0.5
        )