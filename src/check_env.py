import os

from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()

client = bigquery.Client(project=os.environ["GCP_PROJECT_ID"])
print("Projeto:", client.project)
for ds in client.list_datasets():
    print("Dataset:", ds.dataset_id)