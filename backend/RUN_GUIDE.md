# GrowthMitra Data & ML Execution Guide (Windows PowerShell)

All commands assume **Python 3.11+** and should be run from the `backend` directory (`d:\GrowthMitra\backend`). Every script resolves paths relative to `backend/` via `pathlib.Path`.

## 0. Environment Setup

```powershell
Set-Location d:\GrowthMitra\backend
Copy-Item .env.example .env -Force
pip install -r requirements.txt
```

## 1. Synthetic Dataset Generation (All 21 CSVs, >= 30,000 rows each)

```powershell
Set-Location d:\GrowthMitra\backend
python -m ml.data_generation.run_generation
```

Optional custom row count / seed (for quick dev smoke checks):

```powershell
python -m ml.data_generation.run_generation --rows 32000 --seed 42
```

## 2. Public Dataset Ingestion & Provenance Recording

```powershell
Set-Location d:\GrowthMitra\backend
python -m ml.pipelines.run_ingestion
```

## 3. Dataset Validation

```powershell
Set-Location d:\GrowthMitra\backend
python -m ml.validation.validate_datasets --min-rows 30000
```

## 4. Preprocessing (All 8 Domains + Public Datasets)

```powershell
Set-Location d:\GrowthMitra\backend
python -m ml.pipelines.run_preprocessing
```

## 5. Feature Engineering & Account-Graph Scoring

```powershell
Set-Location d:\GrowthMitra\backend
python -m ml.pipelines.run_feature_engineering
```

## 6. Model Training

Skips retraining if valid `model_v1.0` artifacts already exist:

```powershell
Set-Location d:\GrowthMitra\backend
python -m ml.pipelines.run_training
```

Force retraining all models:

```powershell
Set-Location d:\GrowthMitra\backend
python -m ml.pipelines.run_training --force-retrain
```

## 7. Model & Fairness Evaluation

```powershell
Set-Location d:\GrowthMitra\backend
python -m ml.pipelines.run_evaluation
```

## 8. Complete End-to-End Pipeline

```powershell
Set-Location d:\GrowthMitra\backend
python -m ml.pipelines.run_all
```

With full regeneration, public ingestion attempt, and forced retraining:

```powershell
Set-Location d:\GrowthMitra\backend
python -m ml.pipelines.run_all --regenerate --include-ingestion --force-retrain
```

## 9. Automated Verification Tests

```powershell
Set-Location d:\GrowthMitra\backend
pytest tests/test_ml_foundation.py -v
```
