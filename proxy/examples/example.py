import uuid


if __name__ == "__main__":
    from databricks.connect import DatabricksSession
    serverless_session_id = str(uuid.uuid4())
    spark = DatabricksSession.builder.remote(f"sc://0.0.0.0:15000/;x-databricks-session-id={serverless_session_id}").getOrCreate()

    print(spark.sql("SELECT current_user()").collect())
    