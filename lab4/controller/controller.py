# author: Danila "akshin_" Axyonov

import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)

import pika
import pika.adapters.blocking_connection
import pika.spec

import os
import json
import uuid
from typing import Any

RABBITMQ_HOST: str = os.getenv('RABBITMQ_HOST', 'localhost')
RABBITMQ_PORT: int = 5672

TASK_QUEUE: str    = 'prime_tasks'

def process_result(
    channel:    pika.adapters.blocking_connection.BlockingChannel,
    method:     pika.spec.Basic.Deliver,
    properties: pika.spec.BasicProperties,
    body:       bytes,
    pending:    dict[str, int]) -> None:

    try:
        correlation_id: str = properties.correlation_id
        if correlation_id not in pending:
            raise ValueError('unknown correlation_id')

        result: Any = json.loads(body)
        if not isinstance(result, dict):
            raise ValueError('result must be a JSON object')

        if 'number' not in result:
            raise KeyError('result must contain the \'number\' field')
        number: Any = result['number']
        if type(number) is not int:
            raise TypeError('the \'number\' field must be an integer')
        if number != pending[correlation_id]:
            raise ValueError('result does not match the requested task')

        if 'is_prime' not in result:
            raise KeyError('result must contain the \'is_prime\' field')
        is_prime: Any = result['is_prime']
        if type(is_prime) is not bool:
            raise TypeError('the \'is_prime\' field must be a boolean')
        status: str = 'prime' if is_prime else 'not prime'

        print(f'[controller] {number}: {status}')
        channel.basic_ack(delivery_tag=method.delivery_tag)

        del pending[correlation_id]
        if not pending:
            channel.stop_consuming()

    except Exception as error:
        print(f'[controller] Failed to process result: {error}')
        channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

def main() -> None:
    print('Enter numbers: ', end='')
    try:
        numbers: list[int] = list(map(int, input().split()))
    except ValueError:
        print('[controller] Error: expected integers separated by spaces')
        return
    if not numbers:
        print('[controller] No tasks to process')
        return

    credentials = pika.PlainCredentials('prime', 'prime')
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            credentials=credentials
        )
    )

    channel: pika.adapters.blocking_connection.BlockingChannel = connection.channel()
    channel.queue_declare(queue=TASK_QUEUE, durable=True)

    reply_queue: str = channel.queue_declare(queue='', exclusive=True).method.queue
    pending: dict[str, int] = {}
    def callback(
            channel,
            method,
            properties,
            body) -> None:
        process_result(channel, method, properties, body, pending)
    channel.basic_consume(queue=reply_queue, on_message_callback=callback)

    for number in numbers:
        correlation_id: str = str(uuid.uuid4())
        pending[correlation_id] = number
        channel.basic_publish(
            exchange='',
            routing_key=TASK_QUEUE,
            body=json.dumps({'number': number}),
            properties=pika.BasicProperties(
                delivery_mode=2,
                correlation_id=correlation_id,
                reply_to=reply_queue
            )
        )
    print(f'[controller] Submitted {len(numbers)} tasks')

    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print('\n[controller] Stopping...')
        channel.stop_consuming()
    finally:
        connection.close()

if __name__ == '__main__':
    main()
