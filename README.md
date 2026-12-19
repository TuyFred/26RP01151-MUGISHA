# 26RP01151 MUGISHA — UNSUPERVISED MACHINE LEARNING

One Streamlit testing site for both unsupervised projects.

1. **Project 1:** Isoko Customer Segmentation
2. **Project 2:** Rwanda Healthcare Facility Clustering

## Streamlit Community Cloud

- **Name:** `26RP01151-MUGISHA-UNSUPERVISED`
- **Main file:** `app.py`
- **Local app:** http://localhost:8501
- **GitHub:** https://github.com/TuyFred/26RP01151-MUGISHA

## How it works

The start page shows two project cards.  
You open one project and test the trained model.  
**Back** returns you to the cards so you can open the other project.  
Inside each project you see a green banner at the top: **This deployed model / Trained**, plus the notebook match.

## How to test

1. Open the app.
2. Choose a project card.
3. Change a record and click **Test this record**.
4. Use **Back** to choose the other project.

You can also upload a CSV to score many records.

## Run locally

```bash
pip install -r requirements.txt
python scripts/train_models.py
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub: [https://github.com/TuyFred/26RP01151-MUGISHA](https://github.com/TuyFred/26RP01151-MUGISHA)
2. Sign in at [https://share.streamlit.io](https://share.streamlit.io)
3. Create an app named `26RP01151-MUGISHA-UNSUPERVISED` with repository `TuyFred/26RP01151-MUGISHA`, branch `main`, and main file `app.py`.

## Trained models

- `models/isoko_pipeline.joblib` matches Question 1 notebook labels (`k = 4`, silhouette `0.540`).
- `models/health_pipeline.joblib` matches Question 2 notebook labels (`k = 2`, silhouette `0.421`).
- Saved pipelines are loaded by the app. The app does not retrain when you test a record.

## Notes

- Question 2 uses a simulated teaching dataset. It is not official Ministry of Health data.
- Cluster names are planning labels based on the notebook profile tables.
