import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier

# ---------------------------
# Load Excel file
# ---------------------------

file_path = "Student data.xlsx"  # your Excel file
df = pd.read_excel(file_path)

# ---------------------------
# Rule-based Pass/Fail
# ---------------------------
def pass_fail(student):
    avg_score = (student['MAD'] + student['ECD'] + student['ST'] + student['ML']) / 4
    if student['hours_studied'] >= 2 and student['attendance_percent'] >= 65 and avg_score >= 50:
        return "Pass"
    else:
        return "Fail"

df['Result'] = df.apply(pass_fail, axis=1)
df['Average_Score'] = df[['MAD', 'ECD', 'ST', 'ML']].mean(axis=1)

# ---------------------------
# Display Pass/Fail Table Only
# ---------------------------
print("Student Pass/Fail Analysis:\n")
print(df[['student_id', 'hours_studied', 'attendance_percent', 'Average_Score', 'Result']])

# ---------------------------
# Machine Learning: Feature Importance
# ---------------------------
features = ['hours_studied', 'attendance_percent', 'MAD', 'ECD', 'ST', 'ML']
X = df[features]
y = df['Result'].map({'Fail':0, 'Pass':1})  # encode for ML

clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X, y)
feat_importance = pd.Series(clf.feature_importances_, index=features).sort_values(ascending=False)

# Function to show and save plots
def show_save_plot(fig, filename):
    fig.savefig(filename)
    plt.show()
    input(f"Press Enter to continue to next graph (saved as '{filename}')...")

# ---------------------------
# 1. Feature Importance Barplot
# ---------------------------
fig, ax = plt.subplots(figsize=(8,5))
sns.barplot(x=feat_importance, y=feat_importance.index, color='mediumseagreen', ax=ax)
ax.set_title('Feature Importance in Predicting Pass/Fail')
ax.set_xlabel('Importance')
ax.set_ylabel('Feature')
show_save_plot(fig, 'Feature_Importance.png')

# ---------------------------
# 2. Pass vs Fail Count
# ---------------------------
fig, ax = plt.subplots(figsize=(6,4))
sns.countplot(data=df, x='Result', color='skyblue', ax=ax)
ax.set_title('Pass vs Fail Count')
show_save_plot(fig, 'Pass_Fail_Count.png')

# ---------------------------
# 3. Average Score Distribution
# ---------------------------
fig, ax = plt.subplots(figsize=(8,5))
ax.hist(df['Average_Score'], bins=10, color='lightcoral', edgecolor='black')
ax.set_title('Average Score Distribution')
ax.set_xlabel('Average Score')
ax.set_ylabel('Number of Students')
ax.grid(axis='y', alpha=0.75)
show_save_plot(fig, 'Average_Score_Distribution.png')

# ---------------------------
# 4. Hours Studied vs Average Score
# ---------------------------
fig, ax = plt.subplots(figsize=(8,5))
sns.scatterplot(data=df, x='hours_studied', y='Average_Score', hue='Result',
                palette={'Pass':'green','Fail':'red'}, s=100, ax=ax)
ax.set_title('Hours Studied vs Average Score')
ax.set_xlabel('Hours Studied')
ax.set_ylabel('Average Score')
ax.grid(True)
show_save_plot(fig, 'Hours_vs_Score.png')

# ---------------------------
# 5. Attendance Distribution
# ---------------------------
fig, ax = plt.subplots(figsize=(8,5))
ax.hist(df['attendance_percent'], bins=10, color='orange', edgecolor='black')
ax.set_title('Attendance Percentage Distribution')
ax.set_xlabel('Attendance (%)')
ax.set_ylabel('Number of Students')
ax.grid(axis='y', alpha=0.75)
show_save_plot(fig, 'Attendance_Distribution.png')

# ---------------------------
# 6. Subject-wise Performance
# ---------------------------
subjects = ['MAD', 'ECD', 'ST', 'ML']
fig, ax = plt.subplots(figsize=(10,6))
sns.boxplot(data=df[subjects], palette='Pastel1', ax=ax)
ax.set_title('Subject-wise Score Distribution')
ax.set_ylabel('Scores')
show_save_plot(fig, 'Subject_Wise_Performance.png')

# ---------------------------
# 7. Pass vs Fail Pie Chart
# ---------------------------
pass_count = df['Result'].value_counts()
fig, ax = plt.subplots(figsize=(6,6))
ax.pie(pass_count, labels=pass_count.index, autopct='%1.1f%%', colors=['#66b3ff','#ff9999'], startangle=140)
ax.set_title('Pass vs Fail Percentage')
show_save_plot(fig, 'Pass_Fail_Pie.png')

# ---------------------------
# 8. Correlation Heatmap
# ---------------------------
fig, ax = plt.subplots(figsize=(8,6))
sns.heatmap(df[['hours_studied', 'attendance_percent', 'MAD', 'ECD', 'ST', 'ML', 'Average_Score']].corr(),
            annot=True, cmap='coolwarm', ax=ax)
ax.set_title('Correlation Heatmap')
show_save_plot(fig, 'Correlation_Heatmap.png')

# ---------------------------
# Save results to Excel
# ---------------------------
df.to_excel("Student_Result.xlsx", index=False)
print("\nResults saved to 'Student_Result.xlsx'")