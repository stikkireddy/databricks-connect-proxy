from dataclasses import dataclass
import logging
import os
from concurrent import futures
from pathlib import Path
from typing import List, Optional
import grpc
import pyspark.sql.connect.proto.base_pb2_grpc as pb2_grpc
from grpc_channelz.v1 import channelz

from databricks_connect_proxy.config import DEFAULT_GRPC_MAX_MESSAGE_SIZE
from databricks_connect_proxy.logger import logger
from databricks_connect_proxy.security import BasicMetadataInterceptor

# Misc. Constants

class LoggingInterceptor(grpc.ServerInterceptor):
    def intercept_service(self, continuation, handler_call_details):
        # Log the incoming connection details
        method_name = handler_call_details.method
        peer = handler_call_details.invocation_metadata[0].value  # Peer info

        logging.debug(msg=f"Received connection for method {method_name} from {peer}")

        # Call the actual RPC method
        return continuation(handler_call_details)


class DatabricksConnectProxyServicer(pb2_grpc.SparkConnectServiceServicer):
    """A gRPC servicer that proxies requests to the Spark Connect server."""

    def __init__(self, stub):
        self.stub = stub

    def ExecutePlan(self, request, context):
        try:
            print(f"ExecutePlan request: {request}")
            print(f"ExecutePlan context: {context.invocation_metadata()}")
            metadata = [('x-databricks-cluster-id', '0709-132523-cnhxf2p6')]
            for response in self.stub.ExecutePlan(request=request, metadata=metadata):
                print(f"ExecutePlan response: {response}")
                yield response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def AnalyzePlan(self, request, context):
        try:
            print(f"AnalyzePlan request: {request}")
            metadata = [('x-databricks-cluster-id', '0709-132523-cnhxf2p6')]
            response = self.stub.AnalyzePlan(request=request, metadata=metadata)
            print(f"AnalyzePlan response: {response}")
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def Config(self, request, context):
        try:
            print(f"Config request: {request}")
            metadata = [('x-databricks-cluster-id', '0709-132523-cnhxf2p6')]
            response = self.stub.Config(request=request, metadata=metadata)
            print(f"Config response: {response}")
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def AddArtifacts(self, request, context):
        try:
            print(f"AddArtifacts request: {request}")
            metadata = [('x-databricks-cluster-id', '0709-132523-cnhxf2p6')]
            response = self.stub.AddArtifacts(request=request, metadata=metadata)
            print(f"AddArtifacts response: {response}")
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def ArtifactStatus(self, request, context):
        try:
            print(f"ArtifactStatus request: {request}")
            metadata = [('x-databricks-cluster-id', '0709-132523-cnhxf2p6')]
            response = self.stub.ArtifactStatus(request=request, metadata=metadata)
            print(f"ArtifactStatus response: {response}")
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def Interrupt(self, request, context):
        try:
            print(f"Interrupt request: {request}")
            metadata = [('x-databricks-cluster-id', '0709-132523-cnhxf2p6')]
            response = self.stub.Interrupt(request=request, metadata=metadata)
            print(f"Interrupt response: {response}")
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def ReattachExecute(self, request, context):
        try:
            print(f"ReattachExecute request: {request}")
            metadata = [('x-databricks-cluster-id', '0709-132523-cnhxf2p6')]
            for response in self.stub.ReattachExecute(request=request, metadata=metadata):
                print(f"ReattachExecute response: {response}")
                yield response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def ReleaseExecute(self, request, context):
        try:
            print(f"ReleaseExecute request: {request}")
            metadata = [('x-databricks-cluster-id', '0709-132523-cnhxf2p6')]
            response = self.stub.ReleaseExecute(request=request, metadata=metadata)
            print(f"ReleaseExecute response: {response}")
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

@dataclass
class DatabricksBackendConfig:
    host: str
    token: str
    cluster_id: Optional[str] = None

def serve(
        version: bool,
        spark_connect_server_url: str,
        port: int,
        wait: bool,
        databricks_backend_config: DatabricksBackendConfig = None,
        tls: Optional[List[str]] = None,
        enable_auth: bool = False,
        jwt_audience: Optional[str] = None,
        secret_key: Optional[str] = None,
        grpc_max_message_size: int = DEFAULT_GRPC_MAX_MESSAGE_SIZE,
):
    """Start the Spark Connect Proxy server."""

    arg_dict = locals()
    if arg_dict.pop("secret_key"):
        arg_dict["secret_key"] = "(redacted)"

    logger.info(
        msg=f"Initializing Spark Connect Proxy server - version: 0.0.1 - args: {arg_dict}")
    logger.info(msg=f"Proxying Spark Connect server at: {spark_connect_server_url}")

    from databricks.connect.auth import DatabricksChannelBuilder
    from databricks.sdk.core import Config
    channel_builder = DatabricksChannelBuilder(
        config=Config( ),
            user_agent="spark-connect-proxy")
    stub = pb2_grpc.SparkConnectServiceStub(channel=channel_builder.toChannel())

    interceptors = [LoggingInterceptor(), BasicMetadataInterceptor()]

    server = grpc.server(
        thread_pool=futures.ThreadPoolExecutor(max_workers=10),
        interceptors=interceptors,
        options=[
            ("grpc.max_send_message_length", grpc_max_message_size),
            ("grpc.max_receive_message_length", grpc_max_message_size)
        ],
    )

    # Add the proxy service
    proxy_servicer = DatabricksConnectProxyServicer(stub)
    pb2_grpc.add_SparkConnectServiceServicer_to_server(servicer=proxy_servicer, server=server)

    server_credentials = None
    if tls:
        tls_certfile = Path(tls[0])
        tls_keyfile = Path(tls[1])

        # Load server certificate and key
        with open(tls_certfile, "rb") as f:
            server_certificate = f.read()
        with open(tls_keyfile, "rb") as f:
            server_key = f.read()

        # Create SSL credentials for the server
        server_credentials = grpc.ssl_server_credentials(
            private_key_certificate_chain_pairs=[(server_key, server_certificate)]
        )
        logger.info(msg="TLS/SSL is enabled for client connections.")
    else:
        logger.warning(msg="TLS/SSL not enabled - client connections will be insecure.")

    if server_credentials:
        server.add_secure_port(address=f"[::]:{port}", server_credentials=server_credentials)
    else:
        server.add_insecure_port(address=f"[::]:{port}")

    channelz.add_channelz_servicer(server)

    logger.info(
        f"Starting SparkConnect Proxy server - version: 0.0.1 - listening on port: {port}")
    server.start()
    if wait:
        server.wait_for_termination()
    return server


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "15000"))
    serve(
        version=False,
        spark_connect_server_url="0.0.0.0",
        port=port,
        wait=True,
    )
