"""
Student Pass/Fail Analysis - Tkinter GUI Version
--------------------------------------------------
A desktop app wrapping the pass/fail analysis + ML feature importance +
visualizations, using Tkinter instead of console prints and input() prompts.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import pandas as pd
import matplotlib
matplotlib.use("Agg")  # render figures off-screen, then embed in Tkinter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier


class StudentAnalysisApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Pass/Fail Analysis")
        self.geometry("1000x650")

        self.df = None
        self.feat_importance = None
        self.figures = {}  # name -> matplotlib Figure

        self._build_top_bar()
        self._build_tabs()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_top_bar(self):
        bar = ttk.Frame(self, padding=10)
        bar.pack(side="top", fill="x")

        ttk.Button(bar, text="Load Excel File", command=self.load_file).pack(side="left")
        ttk.Button(bar, text="Run Analysis", command=self.run_analysis).pack(side="left", padx=5)
        ttk.Button(bar, text="Save Results to Excel", command=self.save_results).pack(side="left")

        self.file_label = ttk.Label(bar, text="No file loaded")
        self.file_label.pack(side="left", padx=15)

    def _build_tabs(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Table tab
        self.table_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.table_frame, text="Pass/Fail Table")
        self.tree = ttk.Treeview(self.table_frame, show="headings")
        vsb = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Chart tabs
        self.chart_tabs = {}
        chart_names = [
            "Feature Importance",
            "Pass vs Fail Count",
            "Average Score Distribution",
            "Hours vs Score",
            "Attendance Distribution",
            "Subject-wise Performance",
            "Pass vs Fail Pie",
            "Correlation Heatmap",
        ]
        for name in chart_names:
            frame = ttk.Frame(self.notebook)
            self.notebook.add(frame, text=name)
            self.chart_tabs[name] = frame

    # ------------------------------------------------------------------
    # Data loading & analysis
    # ------------------------------------------------------------------
    def load_file(self):
        path = filedialog.askopenfilename(
            title="Select Student Data Excel File",
            filetypes=[("Excel files", "*.xlsx *.xls")]
        )
        if not path:
            return
        try:
            self.df = pd.read_excel(path)
            self.file_label.config(text=path.split("/")[-1])
            messagebox.showinfo("File Loaded", "File loaded. Click 'Run Analysis' to continue.")
        except Exception as e:
            messagebox.showerror("Error Loading File", str(e))

    def run_analysis(self):
        if self.df is None:
            messagebox.showwarning("No File", "Please load an Excel file first.")
            return

        required_cols = {'MAD', 'ECD', 'ST', 'ML', 'hours_studied', 'attendance_percent', 'student_id'}
        missing = required_cols - set(self.df.columns)
        if missing:
            messagebox.showerror("Missing Columns", f"File is missing columns: {', '.join(missing)}")
            return

        try:
            self._compute_results()
            self._populate_table()
            self._build_all_charts()
            self.notebook.select(self.table_frame)
            messagebox.showinfo("Done", "Analysis complete. Browse the tabs above for charts.")
        except Exception as e:
            messagebox.showerror("Analysis Error", str(e))

    def _compute_results(self):
        df = self.df

        def pass_fail(student):
            avg_score = (student['MAD'] + student['ECD'] + student['ST'] + student['ML']) / 4
            if student['hours_studied'] >= 2 and student['attendance_percent'] >= 65 and avg_score >= 50:
                return "Pass"
            return "Fail"

        df['Result'] = df.apply(pass_fail, axis=1)
        df['Average_Score'] = df[['MAD', 'ECD', 'ST', 'ML']].mean(axis=1)

        features = ['hours_studied', 'attendance_percent', 'MAD', 'ECD', 'ST', 'ML']
        X = df[features]
        y = df['Result'].map({'Fail': 0, 'Pass': 1})

        clf = RandomForestClassifier(n_estimators=100, random_state=42)
        clf.fit(X, y)
        self.feat_importance = pd.Series(
            clf.feature_importances_, index=features
        ).sort_values(ascending=False)

    def _populate_table(self):
        df = self.df
        cols = ['student_id', 'hours_studied', 'attendance_percent', 'Average_Score', 'Result']

        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = cols
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=140, anchor="center")

        for _, row in df[cols].iterrows():
            values = [round(v, 2) if isinstance(v, float) else v for v in row]
            tag = "pass" if row["Result"] == "Pass" else "fail"
            self.tree.insert("", "end", values=values, tags=(tag,))

        self.tree.tag_configure("pass", background="#e6ffe6")
        self.tree.tag_configure("fail", background="#ffe6e6")

    # ------------------------------------------------------------------
    # Charts
    # ------------------------------------------------------------------
    def _embed_figure(self, fig, frame):
        for widget in frame.winfo_children():
            widget.destroy()
        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def _build_all_charts(self):
        df = self.df

        # 1. Feature Importance
        fig, ax = plt.subplots(figsize=(7, 4.5))
        sns.barplot(x=self.feat_importance, y=self.feat_importance.index, color='mediumseagreen', ax=ax)
        ax.set_title('Feature Importance in Predicting Pass/Fail')
        ax.set_xlabel('Importance')
        ax.set_ylabel('Feature')
        fig.tight_layout()
        self._embed_figure(fig, self.chart_tabs["Feature Importance"])
        self.figures["Feature_Importance"] = fig

        # 2. Pass vs Fail Count
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.countplot(data=df, x='Result', color='skyblue', ax=ax)
        ax.set_title('Pass vs Fail Count')
        fig.tight_layout()
        self._embed_figure(fig, self.chart_tabs["Pass vs Fail Count"])
        self.figures["Pass_Fail_Count"] = fig

        # 3. Average Score Distribution
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.hist(df['Average_Score'], bins=10, color='lightcoral', edgecolor='black')
        ax.set_title('Average Score Distribution')
        ax.set_xlabel('Average Score')
        ax.set_ylabel('Number of Students')
        ax.grid(axis='y', alpha=0.75)
        fig.tight_layout()
        self._embed_figure(fig, self.chart_tabs["Average Score Distribution"])
        self.figures["Average_Score_Distribution"] = fig

        # 4. Hours Studied vs Average Score
        fig, ax = plt.subplots(figsize=(7, 4.5))
        sns.scatterplot(data=df, x='hours_studied', y='Average_Score', hue='Result',
                         palette={'Pass': 'green', 'Fail': 'red'}, s=100, ax=ax)
        ax.set_title('Hours Studied vs Average Score')
        ax.set_xlabel('Hours Studied')
        ax.set_ylabel('Average Score')
        ax.grid(True)
        fig.tight_layout()
        self._embed_figure(fig, self.chart_tabs["Hours vs Score"])
        self.figures["Hours_vs_Score"] = fig

        # 5. Attendance Distribution
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.hist(df['attendance_percent'], bins=10, color='orange', edgecolor='black')
        ax.set_title('Attendance Percentage Distribution')
        ax.set_xlabel('Attendance (%)')
        ax.set_ylabel('Number of Students')
        ax.grid(axis='y', alpha=0.75)
        fig.tight_layout()
        self._embed_figure(fig, self.chart_tabs["Attendance Distribution"])
        self.figures["Attendance_Distribution"] = fig

        # 6. Subject-wise Performance
        subjects = ['MAD', 'ECD', 'ST', 'ML']
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.boxplot(data=df[subjects], palette='Pastel1', ax=ax)
        ax.set_title('Subject-wise Score Distribution')
        ax.set_ylabel('Scores')
        fig.tight_layout()
        self._embed_figure(fig, self.chart_tabs["Subject-wise Performance"])
        self.figures["Subject_Wise_Performance"] = fig

        # 7. Pass vs Fail Pie Chart
        pass_count = df['Result'].value_counts()
        fig, ax = plt.subplots(figsize=(5.5, 5.5))
        ax.pie(pass_count, labels=pass_count.index, autopct='%1.1f%%',
               colors=['#66b3ff', '#ff9999'], startangle=140)
        ax.set_title('Pass vs Fail Percentage')
        fig.tight_layout()
        self._embed_figure(fig, self.chart_tabs["Pass vs Fail Pie"])
        self.figures["Pass_Fail_Pie"] = fig

        # 8. Correlation Heatmap
        fig, ax = plt.subplots(figsize=(7, 5.5))
        sns.heatmap(df[['hours_studied', 'attendance_percent', 'MAD', 'ECD', 'ST', 'ML', 'Average_Score']].corr(),
                    annot=True, cmap='coolwarm', ax=ax)
        ax.set_title('Correlation Heatmap')
        fig.tight_layout()
        self._embed_figure(fig, self.chart_tabs["Correlation Heatmap"])
        self.figures["Correlation_Heatmap"] = fig

    # ------------------------------------------------------------------
    # Saving
    # ------------------------------------------------------------------
    def save_results(self):
        if self.df is None or "Result" not in self.df.columns:
            messagebox.showwarning("Nothing to Save", "Run the analysis first.")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile="Student_Result.xlsx"
        )
        if not path:
            return

        try:
            self.df.to_excel(path, index=False)
            save_charts = messagebox.askyesno(
                "Save Charts Too?",
                "Results saved. Also save all chart images (.png) alongside it?"
            )
            if save_charts:
                folder = path.rsplit("/", 1)[0] if "/" in path else "."
                for name, fig in self.figures.items():
                    fig.savefig(f"{folder}/{name}.png")
            messagebox.showinfo("Saved", f"Results saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("Save Error", str(e))


if __name__ == "__main__":
    app = StudentAnalysisApp()
    app.mainloop()