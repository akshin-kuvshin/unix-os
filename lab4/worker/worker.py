# author: Danila "akshin_" Axyonov

import warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)

import pika
import pika.adapters.blocking_connection
import pika.spec

import os
import json
from typing import Any

RABBITMQ_HOST: str = os.getenv('RABBITMQ_HOST', 'localhost')
RABBITMQ_PORT: int = 5672

TASK_QUEUE: str    = 'prime_tasks'

def is_prime(number: int) -> bool:
    if number < 2:
        return False
    if number == 2:
        return True
    if number % 2 == 0:
        return False

    d: int = 3
    while d ** 2 <= number:
        if number % d == 0:
            return False
        d += 2
    return True

def process_task(
    channel:    pika.adapters.blocking_connection.BlockingChannel,
    method:     pika.spec.Basic.Deliver,
    properties: pika.spec.BasicProperties,
    body:       bytes) -> None:

    try:
        task: Any = json.loads(body)
        if not isinstance(task, dict):
            raise TypeError('task must be a JSON object')

        if 'number' not in task:
            raise KeyError('task must contain the \'number\' field')
        number: Any = task['number']
        if type(number) is not int:
            raise TypeError('the \'number\' field must be an integer')

        is_prime_: bool = is_prime(number)
        result: dict[str, int | bool] = {
            'number': number,
            'is_prime': is_prime_
        }
        status: str = 'prime' if is_prime_ else 'not prime'

        channel.basic_publish(
            exchange='',
            routing_key=properties.reply_to,
            body=json.dumps(result),
            properties=pika.BasicProperties(correlation_id=properties.correlation_id)
        )
        print(f'[worker] {number}: {status}')
        channel.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as error:
        print(f'[worker] Failed to process task: {error}')
        channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

def main() -> None:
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
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=TASK_QUEUE, on_message_callback=process_task)

    try:
        print('[worker] Waiting for tasks...')
        channel.start_consuming()
    except KeyboardInterrupt:
        print('\n[worker] Stopping...')
        channel.stop_consuming()
    finally:
        connection.close()

if __name__ == '__main__':
    main()
