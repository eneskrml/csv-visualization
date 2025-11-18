import matplotlib
matplotlib.use("Agg")
from flask import Flask, request, render_template
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import base64
from io import BytesIO, StringIO
import os

app = Flask(__name__)

UPLOAD_PATH = "static/uploads/latest.csv"

@app.route("/", methods=["GET", "POST"])
def index():
    df = None
    error = None
    plot_data = None
    numeric_cols = []
    graph_types = ["bar", "line", "scatter", "box"]

    if request.method == "POST":

        # CSV import
        uploaded_file = request.files.get("file")
        if uploaded_file and uploaded_file.filename.endswith(".csv"):
            uploaded_file.save(UPLOAD_PATH)

        # CSV check
        if not os.path.exists(UPLOAD_PATH):
            return render_template(
                "index.html",
                describe_html=None,
                info_text=None,
                error="No CSV file uploaded yet.",
                plot_url=None,
                columns=[],
                graph_types=graph_types,
            )

        # CSV read
        try:
            df = pd.read_csv(UPLOAD_PATH)
            numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
            
        except Exception as e:
            error = f"Could not read CSV file: {e}"
            df = None

        # Grafik oluşturma
        col_x = request.form.get("col_x")
        col_y = request.form.get("col_y")
        graph_type = request.form.get("graph_type")

        if df is not None and col_x and col_y and graph_type:
            try:
                fig, ax = plt.subplots(figsize=(10, 6))
                sns.color_palette("tab10")
                sns.set_theme(style="whitegrid")

                # X axis: index or selected column
                x_values= df.index if col_x == "row_index" else df[col_x]

                # Y axis: selected column
                y_values = df.index if col_y == "row_index" else df[col_y]

                if graph_type == "bar":
                    sns.barplot(x=x_values, y=y_values, ax=ax)
                elif graph_type == "line":
                    sns.lineplot(x=x_values, y=y_values, ax=ax)
                elif graph_type == "scatter":
                    sns.scatterplot(x=x_values, y=y_values, ax=ax)
                elif graph_type == "box":
                    sns.boxplot(x=x_values, y=y_values, ax=ax)
                ax.set_xlabel(col_x)
                ax.set_ylabel(col_y)
                ax.set_title(f"{col_x} vs {col_y} ({graph_type})")
                buf = BytesIO()
                fig.savefig(buf, format="png", bbox_inches='tight')
                buf.seek(0)
                plot_data = base64.b64encode(buf.getvalue()).decode("utf-8")
                plt.close(fig)

            except Exception as e:
                error = f"Could not create graph: {e}"

    # CSV varsa summary göster
    if df is not None:
        df_html = df.describe().to_html(classes="table table-bordered")
        s = StringIO()
        df.info(buf=s)
        df_info_html = f"<pre>{s.getvalue()}</pre>"
    else:
        df_html = None
        df_info_html = None

    return render_template(
        "index.html",
        describe_html=df_html,
        info_text=df_info_html,
        error=error,
        plot_url=plot_data,
        columns=numeric_cols,
        graph_types=graph_types,
    )

if __name__ == "__main__":
    app.run(debug=True)
