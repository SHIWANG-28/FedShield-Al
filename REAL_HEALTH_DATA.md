# UCI Heart Disease research model

The active dashboard uses a centrally trained logistic regression model and reports measured results from a held-out test set. It does not connect hospitals, perform federated learning, calculate a privacy score, or forecast outbreaks.

## Dataset and training

The four processed files in the [UCI Heart Disease dataset](https://archive.ics.uci.edu/dataset/45/heart+disease) are combined. Missing feature values are median-imputed, using medians calculated from training rows only; standardization is also fitted only on training rows. The binary target is zero versus any nonzero disease label. A reproducible, stratified 80/20 train/test split uses random seed 42. The model and evaluation metrics are saved under `backend/models/` and the dataset archive and processed data under `backend/data/` (these generated files are ignored by Git). The saved metrics include the archive SHA-256 and source counts. The archive is downloaded from UCI if absent.

Dataset attribution: Janosi, A., Steinbrunn, W., Pfisterer, M., & Detrano, R. (1989). Heart Disease [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C52P4X. License: CC BY 4.0.

```powershell
cd backend
python -m pip install -r requirements.txt
python train.py
python -m unittest test_real_data
python server.py
```

Start the frontend separately with `npm install` and `npm run dev` in `frontend`.

## Limitations

This historical dataset is small and not representative of every population. The held-out split is an internal evaluation, not independent external validation. The model's raw output is not calibrated as clinical risk. This research and education tool is not a medical device, diagnosis, treatment plan, or substitute for a qualified clinician. Actual hospital connections, federated training, privacy guarantees and outbreak forecasts would require separate real data sources, implementation, evaluation and appropriate authorization.
