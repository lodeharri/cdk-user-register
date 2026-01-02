import aws_cdk as cdk
import aws_cdk.assertions as assertions
from user_register.user_register_stack import UserRegisterStack


def test_queues_created():
    app = cdk.App()

    app.node.set_context("dev", {
        "destroy-service": "destroy"
    })

    stack = UserRegisterStack(app, "user-register")
    template = assertions.Template.from_stack(stack)

    template.has_resource_properties("AWS::SQS::Queue", {
        "MessageRetentionPeriod": 345600
    })

def test_dynamodb_tables_created():
    app = cdk.App()

    app.node.set_context("dev", {
        "destroy-service": "destroy"
    })

    stack = UserRegisterStack(app, "user-register")
    template = assertions.Template.from_stack(stack)

    template.has_resource_properties("AWS::DynamoDB::Table", {
        "KeySchema": [
            {
                "AttributeName": "user_id",
                "KeyType": "HASH"
            }
        ],
        "AttributeDefinitions": [
            {
                "AttributeName": "user_id",
                "AttributeType": "S"
            }
        ]
    })

    template.has_resource_properties("AWS::DynamoDB::Table", {
        "KeySchema": [
            {
                "AttributeName": "id",
                "KeyType": "HASH"
            }
        ],
        "AttributeDefinitions": [
            {
                "AttributeName": "id",
                "AttributeType": "S"
            }
        ],
        "TimeToLiveSpecification": {
            "AttributeName": "expiration",
            "Enabled": True
        }
    })

def test_lambda_user_register():
    app = cdk.App()

    app.node.set_context("dev", {
        "destroy-service": "destroy"
    })

    stack = UserRegisterStack(app, "user-register")
    template = assertions.Template.from_stack(stack)

    template.has_resource_properties("AWS::Lambda::Function", {
        "Environment": {
            "Variables": {
                "TABLE_NAME": {
                    "Ref": "UserTableBD4BF69E"
                },
                "EVENT_BUS_NAME": {
                    "Ref": "UserEventBus1C6BA8FE"
                }
            }
        },
        "Handler": "user_register.handler",
        "Runtime": "python3.9"
    })