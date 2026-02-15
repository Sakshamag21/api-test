from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
from cassandra.cqlengine import connection
from cassandra.cqlengine.management import sync_table
from summarizer_service.models import Summary

CASSANDRA_HOSTS = ["127.0.0.1"]  
CASSANDRA_PORT = 9042
KEYSPACE = "product"

# auth_provider = PlainTextAuthProvider(
#     username="cassandra_user",
#     password="your_password"
# )

cluster = Cluster(
    contact_points=CASSANDRA_HOSTS,
    port=CASSANDRA_PORT
    # auth_provider=auth_provider
)

session = cluster.connect(KEYSPACE)

connection.register_connection("default", session=session)
connection.set_default_connection("default")

sync_table(Summary)

print("Connected to Cassandra!")
