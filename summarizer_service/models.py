import uuid
from cassandra.cqlengine import columns
from cassandra.cqlengine.models import Model

class Summary(Model):
    __keyspace__ = "product"   # your keyspace
    __table_name__ = "summary"

    id = columns.UUID(primary_key=True, default=uuid.uuid4)
    status=columns.Boolean(default=False)
    input_text=columns.Text(required=True)
    output_text = columns.Text(required=False)
