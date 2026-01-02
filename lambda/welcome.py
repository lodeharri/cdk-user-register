import boto3
import os
from aws_lambda_powertools.utilities.idempotency import (
    idempotent, DynamoDBPersistenceLayer, IdempotencyConfig
)

persistence_layer = DynamoDBPersistenceLayer(table_name=os.environ["IDEMPOTENCY_TABLE_NAME"])

config = IdempotencyConfig(
    event_key_jmespath="detail.email"
)

@idempotent(persistence_store=persistence_layer, config=config)
def handler(event, context):
    
    data_user = event['detail']

    print(f"Welcome {data_user['name']}! Your registration is successful with email {data_user['email']}.")