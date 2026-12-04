# Capstone II Dashboard — model-specific findings update

This version keeps the six original pages, graphs, sidebar, and approved summary counts: Experiment 1 (407) and Experiment 2 (171). It adds **which reviewing LLM reported the most potential issues within each academic field**, including Psychology: Claude 34 (Experiment 1) and Copilot 17 (Experiment 2).

Important: In Experiment 1, model-level data do not reconcile with summary totals in Chemistry (104 vs 87) and Mathematics & Physics (76 vs 74). The app keeps the summary totals intact and clearly distinguishes these detailed source counts. Do not call model review counts the number of hallucinations authored by a model.

To update Codespaces, replace `streamlit_app.py` and keep the two CSV files alongside it. `requirements.txt` requires streamlit, pandas, plotly. Save, restart the app if needed, and refresh the browser. Changes are not automatically deployed to a public URL unless committed and pushed to the linked repository.
