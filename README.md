## Problem

Applications can have numerous services with their own metrics, logs, and alerts. This project attempts to centralize this information and generate alerts before incidents even occur.


## Setup
### Windows

1. Start up Docker Desktop
2. Copy `.env.example` and rename to `.env` on local computer
3. Run `docker compose up`
4. Visit `localhost:8080` in your browser

### Linux

1. Copy `.env.example` and rename to `.env` on local computer
2. Run `docker compose up`
3. Visit `localhost:8080` in your browser

## Kafka

Transactions are added to both the banking database and the Kafka topic `transactions`. The fraud detection service consumes the transaction messages and publishes to the Kafka topic `alerts`. To view these alerts run the following command:\
`docker compose exec kafka /opt/kafka/bin/kafka-console-consumer.sh   --bootstrap-server kafka:19092 --topic alerts --from-beginning`

By default, 1 in 10 transactions are flagged as fraud. In the future, a notification service will subscribe to the `alerts`.