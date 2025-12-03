from pyspark.sql import SparkSession
from pyspark.sql.functions import col, collect_set, explode
from itertools import combinations
from pyspark.sql.types import ArrayType, StructType, StructField, LongType, StringType
import os
import shutil
import glob

# ---------------------------
# 1. Spark session
# ---------------------------
spark = SparkSession.builder \
    .appName("GitHub Collaboration Graph") \
    .getOrCreate()

# ---------------------------
# 2. Path to JSON files
# ---------------------------
DATA_DIR = "/app/gharchive_data"
json_files = [os.path.join(DATA_DIR, f) for f in os.listdir(DATA_DIR) if f.endswith(".json.gz")]

if not json_files:
    print(f"No JSON files found in {DATA_DIR}")
    exit(1)

# Read all JSON files into one DataFrame
events_df = spark.read.json(json_files)

# ---------------------------
# 3. Filter PushEvent and select needed fields
# ---------------------------
push_df = events_df.filter(col("type") == "PushEvent") \
    .select(
        col("repo.id").alias("repo_id"),
        col("actor.id").alias("user_id"),
        col("actor.login").alias("user_name")
    )

# ---------------------------
# 4. Group users by repository
# ---------------------------
repo_users_df = push_df.groupBy("repo_id") \
    .agg(collect_set(
        col("user_id")
    ).alias("user_ids"),
         collect_set(
        col("user_name")
    ).alias("user_names"))

# ---------------------------
# 5. Generate user pairs with IDs and names
# ---------------------------
def generate_user_pairs(ids, names):
    id_name_map = dict(zip(ids, names))
    pairs = []
    for u1, u2 in combinations(sorted(ids), 2):
        pairs.append((u1, id_name_map[u1], u2, id_name_map[u2]))
    return pairs

pair_schema = ArrayType(
    StructType([
        StructField("user1_id", LongType()),
        StructField("user1_name", StringType()),
        StructField("user2_id", LongType()),
        StructField("user2_name", StringType())
    ])
)

from pyspark.sql.functions import udf
generate_pairs_udf = udf(generate_user_pairs, pair_schema)

pairs_df = repo_users_df.withColumn(
    "pairs", generate_pairs_udf(col("user_ids"), col("user_names"))
).select(explode(col("pairs")).alias("pair"))

# ---------------------------
# 6. Count weight (# of shared repos)
# ---------------------------
collab_df = pairs_df.groupBy(
    col("pair.user1_id"),
    col("pair.user1_name"),
    col("pair.user2_id"),
    col("pair.user2_name")
).count().withColumnRenamed("count", "weight")

# ---------------------------
# 7. Optional filter: weight >= 2
# ---------------------------
collab_df_filtered = collab_df.filter(col("weight") >= 2)

# ---------------------------
# 8. Save result as single CSV named graph.csv
# ---------------------------
OUTPUT_DIR = "/app/output"
os.makedirs(OUTPUT_DIR, exist_ok=True)
temp_dir = os.path.join(OUTPUT_DIR, "tmp_graph")

# Write to temp directory
collab_df_filtered.coalesce(1).write.csv(temp_dir, header=True, mode="overwrite")

# Find the part file and rename/move it to graph.csv
part_file = glob.glob(os.path.join(temp_dir, "part-*.csv"))[0]
final_file = os.path.join(OUTPUT_DIR, "graph.csv")
shutil.move(part_file, final_file)

# Remove temporary directory
shutil.rmtree(temp_dir)

print(f"Collaboration graph saved to {final_file}")

spark.stop()
