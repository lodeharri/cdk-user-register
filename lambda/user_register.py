import boto3
import json
import os
from uuid import uuid4

TABLE_NAME = os.environ['TABLE_NAME']
EVENT_BUS_NAME = os.environ['EVENT_BUS_NAME']
dynamodb = boto3.resource('dynamodb')
eventDriven = boto3.client('events')


def handler(event, context):

    body = json.loads(event['body'])

    try:
        table = dynamodb.Table(TABLE_NAME)

        user = {
            'user_id': body['id'],
            'name': body['name'],
            'email': body['email']
        }

        table.put_item(Item=user)

        event_sent = eventDriven.put_events(
            Entries=[
                {
                    'Source': 'user.registered',
                    'DetailType': 'UserRegistered',
                    'Detail': json.dumps(user),
                    'EventBusName': EVENT_BUS_NAME
                }
            ]
        )

        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'User registered successfully', 'user_id': user['user_id'], "event_id": event_sent['Entries'][0]['EventId']})
        }
    except Exception as e:
        print(f"an error has occurred: {str(e)}")