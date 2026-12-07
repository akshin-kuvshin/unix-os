FROM gcc:latest

WORKDIR /app

COPY worker.c .

RUN gcc ./worker.c -o worker.out

CMD ["./worker.out"]
