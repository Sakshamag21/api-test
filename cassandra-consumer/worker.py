import time
import requests
from cassandra.cluster import Cluster
from cassandra.cqlengine import connection
from cassandra.query import SimpleStatement

API_X_URL = "http://127.0.0.1:8000"  # change to real URL
BATCH_SIZE = 50
SLEEP_INTERVAL = 5  # seconds between polling


def get_session():
    cluster = Cluster(["127.0.0.1"])
    session = cluster.connect("product")
    return session


def fetch_pending_records(session):
    query = SimpleStatement(
        "SELECT id, input_text FROM summary WHERE status = false LIMIT %s allow filtering",
        fetch_size=BATCH_SIZE
    )
    rows = session.execute(query, [BATCH_SIZE])
    return list(rows)


def send_batch_to_api(records):
    payload = {str(row.id): row.input_text for row in records}
    
    response = requests.post(API_X_URL, json=payload, timeout=10)

    if response.status_code == 200:
        print(response.json())
        print("Batch sent successfully")
        return response.json()
    else:
        print("Failed to send batch:", response.text)
        return False


def mark_as_processing(session, records):
    for row in records:
        session.execute(
            "UPDATE summary SET status = true WHERE id = %s",
            [row.id]
        )


def worker_loop():
    session = get_session()

    while True:
        records = fetch_pending_records(session)

        if not records:
            print("No pending records...")
            time.sleep(SLEEP_INTERVAL)
            continue

        result = send_batch_to_api(records)

        if result:
            for row in records:
                print(row)
                summary_text = result.get(str(row.id))

                if summary_text:
                    session.execute(
                        """
                        UPDATE summary
                        SET status = true,
                            output_text = %s
                        WHERE id = %s
                        """,
                        (summary_text, row.id)
                    )

        time.sleep(SLEEP_INTERVAL)



if __name__ == "__main__":
    worker_loop()
