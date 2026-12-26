---
id: m1-serve-a-model
lang: en
title: "Serve a model as an API"
minutes: 180
outcomes:
  - "Wrap a trained model in a web service."
  - "Handle input validation and errors."
  - "Reproduce the training-time preprocessing at serving time."
kit: "lil-data-science-ml@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Achieng Otieno
**Subject:** Put the model where the app can call it

A model in a notebook helps no one. Wrap the late-shipment model in a small **API** the KFL portal can call: send a shipment's features, get back the late probability and a warning. Do it so serving matches training exactly — the classic place models silently break.

## Concept

**Serving** = load the trained model and expose a predict endpoint. Save the fitted **pipeline** (not just the model — preprocessing too) with `joblib`, then serve with **FastAPI**:

```python
import joblib
from fastapi import FastAPI
from pydantic import BaseModel
pipe = joblib.load("model.joblib")        # the whole Pipeline: preprocessing + model
app = FastAPI()
class Shipment(BaseModel):                 # validates input types
    distance_km: float; weight_kg: float; urgent: bool; route: str
@app.post("/predict")
def predict(s: Shipment):
    proba = float(pipe.predict_proba([[...from s...]])[0, 1])
    return {"late_probability": proba, "warn": proba >= 0.4}
```

Key points: **serve the exact same pipeline** you trained (same preprocessing) to avoid **training/serving skew**; **validate input** (pydantic) and return clear errors for bad requests; keep the **threshold** (the operating point you justified) in the service; version the model; never log personal data or secrets. Test it with `curl`/the docs UI FastAPI generates.

## Watch it done

Achieng saves her fitted classification pipeline, writes a FastAPI service with a validated `Shipment` input and a `/predict` returning probability + warn flag at her chosen threshold, and a `/health`. She calls it with `curl`: a good request returns a probability; a bad one (missing field) returns a clean 422. Serving uses the identical pipeline, so predictions match the notebook exactly.

## Lab

1. Save your fitted **pipeline** (preprocessing + model) with `joblib`.
2. Build a FastAPI service: a validated input model, a `/predict` returning the late probability and warn flag at your operating threshold, and a `/health`.
3. Ensure serving uses the exact training pipeline (no re-implemented preprocessing). Validate input; return clean errors. Test with curl / the auto docs.
4. Commit the service (no secrets; model file handled sensibly).

## Your variation

Add a check that the service's prediction for a known input matches the notebook's prediction exactly — an automated guard against training/serving skew.

## Workplace note

Serving the exact trained pipeline behind a validated API is where many ML projects quietly fail (re-implemented preprocessing drifts from training). A data scientist who ships a clean, validated, skew-free prediction service turns a model into something the business can actually use.
