import pandas as pd
from sklearn.linear_model import LogisticRegression

# load existing survey data with text feedback and map to binary targets (1 = positive, 0 = negative)
df = pd.read_csv("survey_responses.csv").dropna(subset=["additional_feedback"])
neg = ("difficult", "frustrating", "clunky", "tiring", "rushed", "annoying", "okay")
df["label"] = df["additional_feedback"].apply(
    lambda t: 0 if any(w in str(t).lower() for w in neg) else 1
)

# train classifier on NASA-TLX score columns alone
cols = [
    "mental_demand",
    "physical_demand",
    "temporal_demand",
    "performance",
    "effort",
    "frustration",
]
model = LogisticRegression(max_iter=1000).fit(df[cols], df["label"])

# predict binary labels (1 / 0) and class probabilities on the existing survey rows
probs = model.predict_proba(df[cols])
pos_idx = list(model.classes_).index(1)
neg_idx = list(model.classes_).index(0)

# build table combining NASA-TLX scores, actual 1/0 labels, predicted 1/0 labels,
# both class probabilities (prob_positive and prob_negative), and feedback
# to average dimensions in pivot tables and charts
excel_df = df[cols].copy()
excel_df["label"] = df["label"]
excel_df["predicted_label"] = model.predict(df[cols])
excel_df["prob_positive"] = probs[:, pos_idx].round(4)
excel_df["prob_negative"] = probs[:, neg_idx].round(4)
excel_df["additional_feedback"] = df["additional_feedback"]

# create a sheet called 'Survey_Predictions' in a new Excel workbook
with pd.ExcelWriter("nasa_tlx_analysis.xlsx", engine="openpyxl") as writer:
    excel_df.to_excel(writer, sheet_name="Survey_Predictions", index=False)