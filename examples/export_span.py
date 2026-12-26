"""Send a real OTLP/HTTP protobuf span to a local BuildTrace demo run."""

import argparse

from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.trace import StatusCode

parser = argparse.ArgumentParser()
parser.add_argument("run_id")
parser.add_argument("--port", type=int, default=8000)
args = parser.parse_args()
provider = TracerProvider()
exporter = OTLPSpanExporter(
    endpoint=f"http://127.0.0.1:{args.port}/v1/traces",
    headers={"X-BuildTrace-Run-ID": args.run_id},
)
provider.add_span_processor(SimpleSpanProcessor(exporter))
with provider.get_tracer("demo").start_as_current_span("billing.query") as span:
    span.set_status(StatusCode.ERROR, "SQLSTATE 42P01: relation invoices does not exist")
provider.shutdown()
