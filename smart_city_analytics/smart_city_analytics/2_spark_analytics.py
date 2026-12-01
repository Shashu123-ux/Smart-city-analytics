import os
import json
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    avg, max, min, count, round as spark_round, when, desc, col
)
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import RandomForestRegressor
from pyspark.ml.evaluation import RegressionEvaluator

# ============================================================
# 1. SETUP & SPARK INITIALIZATION
# ============================================================

os.makedirs("output", exist_ok=True)

spark = SparkSession.builder \
    .appName("SmartCityBigDataAnalytics") \
    .master("local[*]") \
    .config("spark.driver.memory", "2g") \
    .config("spark.sql.shuffle.partitions", "8") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

print("=" * 70)
print("       SMART CITY ANALYTICS: DISTRIBUTED PYSPARK ENGINE")
print("=" * 70)

# ============================================================
# 2. INGESTION & DATA CLEANING
# ============================================================

input_path = "data/smart_city_large.csv"
if not os.path.exists(input_path):
    raise FileNotFoundError(f"Missing {input_path}! Please run 1_generate_data.py first.")

print("\n[1/5] Ingesting IoT Telemetry dataset...")
df = spark.read.csv(input_path, header=True, inferSchema=True)
initial_count = df.count()
print(f"      Initial record count: {initial_count:,}")

print("\n[2/5] Cleaning dataset (Deduplication & Null treatment)...")
df_clean = df.dropDuplicates().dropna()
clean_count = df_clean.count()
print(f"      Records after cleaning: {clean_count:,}")

# ============================================================
# 3. FEATURE ENGINEERING & RISK INDEX
# ============================================================

print("\n[3/5] Performing feature transformations & classification...")

# Traffic status
df_transformed = df_clean.withColumn(
    "traffic_status",
    when(col("traffic_level") >= 85, "Severe")
    .when(col("traffic_level") >= 70, "High")
    .when(col("traffic_level") >= 50, "Moderate")
    .otherwise("Low")
)

# Air quality status
df_transformed = df_transformed.withColumn(
    "pollution_status",
    when(col("pollution_level") >= 80, "Hazardous")
    .when(col("pollution_level") >= 65, "Poor")
    .when(col("pollution_level") >= 45, "Moderate")
    .otherwise("Good")
)

# Composite Municipal Risk Index: 40% Traffic + 40% Pollution + 20% Energy factor
df_transformed = df_transformed.withColumn(
    "risk_score",
    spark_round(
        (col("traffic_level") * 0.4) +
        (col("pollution_level") * 0.4) +
        ((col("energy_consumption") / 6.0) * 0.2),
        2
    )
)

# Risk Category
df_transformed = df_transformed.withColumn(
    "risk_category",
    when(col("risk_score") >= 72, "High Risk")
    .when(col("risk_score") >= 50, "Medium Risk")
    .otherwise("Low Risk")
)

# ============================================================
# 4. PYSPARK MLLIB PREDICTIVE MODELING
# ============================================================

print("\n[4/5] Training PySpark MLlib Random Forest Model...")

feature_cols = [
    "temperature",
    "humidity",
    "energy_consumption",
    "water_consumption",
    "waste_generated",
    "vehicle_count"
]

assembler = VectorAssembler(inputCols=feature_cols, outputCol="features")
ml_data = assembler.transform(df_transformed).select("features", "risk_score")

train_df, test_df = ml_data.randomSplit([0.8, 0.2], seed=42)

rf = RandomForestRegressor(
    featuresCol="features",
    labelCol="risk_score",
    numTrees=30,
    maxDepth=5,
    seed=42
)
model = rf.fit(train_df)
predictions = model.transform(test_df)

# Evaluate model performance
eval_r2 = RegressionEvaluator(labelCol="risk_score", predictionCol="prediction", metricName="r2")
eval_rmse = RegressionEvaluator(labelCol="risk_score", predictionCol="prediction", metricName="rmse")
eval_mae = RegressionEvaluator(labelCol="risk_score", predictionCol="prediction", metricName="mae")

r2_score = float(eval_r2.evaluate(predictions))
rmse_score = float(eval_rmse.evaluate(predictions))
mae_score = float(eval_mae.evaluate(predictions))

importances = [float(x) for x in model.featureImportances]
feature_importance_dict = dict(zip(feature_cols, importances))

print(f"      Model: PySpark MLlib RandomForestRegressor (30 trees)")
print(f"      R² Score  : {r2_score:.4f}")
print(f"      RMSE Score: {rmse_score:.4f}")
print(f"      MAE Score : {mae_score:.4f}")

# Save ML metrics for Streamlit Dashboard
metrics_payload = {
    "model_name": "PySpark MLlib Random Forest Regressor",
    "r2_score": round(r2_score, 4),
    "rmse": round(rmse_score, 4),
    "mae": round(mae_score, 4),
    "feature_importances": feature_importance_dict,
    "evaluated_records": test_df.count(),
    "training_records": train_df.count()
}

with open("output/model_metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics_payload, f, indent=4)
print("      Saved model metrics to output/model_metrics.json")

# ============================================================
# 5. DATA EXPORT (CSV & PARQUET)
# ============================================================

print("\n[5/5] Exporting analytics to storage layers...")

final_df = df_transformed.select(
    "city",
    "latitude",
    "longitude",
    "date",
    col("time"),
    "traffic_level",
    "traffic_status",
    "pollution_level",
    "pollution_status",
    "temperature",
    "humidity",
    "energy_consumption",
    "water_consumption",
    "waste_generated",
    "vehicle_count",
    "risk_score",
    "risk_category"
)

# Export processed CSV for Streamlit consumption
output_csv = "output/smart_city_processed.csv"
final_df.toPandas().to_csv(output_csv, index=False)
print(f"      ✅ Processed dataset saved: {output_csv}")

# Export Parquet format partitioned by city (Demonstrates Big Data Storage Best Practice)
output_parquet = "output/smart_city_processed.parquet"
try:
    final_df.write.mode("overwrite").partitionBy("city").parquet(output_parquet)
    print(f"      ✅ Parquet partitioned dataset created: {output_parquet}")
except Exception as e:
    print(f"      (Parquet export note: {e})")

# City KPI Summary
print("\n" + "=" * 70)
print("                  CITY-WISE SUMMARY BENCHMARKS")
print("=" * 70)
city_kpi = df_transformed.groupBy("city").agg(
    spark_round(avg("traffic_level"), 1).alias("avg_traffic"),
    spark_round(avg("pollution_level"), 1).alias("avg_pollution"),
    spark_round(avg("energy_consumption"), 1).alias("avg_energy"),
    spark_round(avg("risk_score"), 1).alias("avg_risk_score")
).orderBy(desc("avg_risk_score"))

city_kpi.show(10, truncate=False)

spark.stop()
print("=" * 70)
print("✅ DISTRIBUTED ANALYTICS PIPELINE FINISHED SUCCESSFULLY")
print("=" * 70)
