# VDI–CEI Mediation: analysis code

This repository contains the analysis scripts and notebook currently supplied for the study. Run commands from the repository root.

## Contents

- `src/machine_learning_analysis.py`: regression models, tuning, and prediction/residual visualizations. Optional TensorFlow/Keras imports are included. **LSTM and CNN training methods are not implemented in this file yet.**
- `src/vif_spearman.py`: VIF multicollinearity checks and Spearman correlation analysis.
- `notebooks/segmented_regression.ipynb`: piecewise regression and plotting workflow.
- `data/raw/`: location for input workbooks; no raw data are included. See `data/raw/README.md`.
- `results/`: output location.

## Environment

The manuscript workflow reports Python 3.8.4, MGWR 2.2, ArcGIS Pro 2.5.2, and SmartPLS 4. Install the Python dependencies with:

```bash
python -m pip install -r requirements.txt
```

The optional TensorFlow/Keras import dependency is listed separately in `requirements-deep-learning-optional.txt`. Installing it does not add LSTM/CNN training functionality.

## Run

From the repository root, place the relevant authorized workbook in `data/raw/` with the filename listed above. Then run:

```bash
python src/machine_learning_analysis.py
python src/vif_spearman.py
```

Open `notebooks/segmented_regression.ipynb` in Jupyter and run its cells from the repository root. The scripts may require adjustment if your workbook columns or sheet layout differ from those expected in the code.

## Reproducibility scope

This package includes only the supplied scripts and notebook. It does not currently include the PLS-SEM, MGWR, LSTM, or CNN model implementation code, nor the raw input workbooks. Add the corresponding analysis code before describing those methods as reproducible from this repository.
