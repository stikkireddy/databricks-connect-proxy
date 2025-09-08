from dataclasses import dataclass
import logging
import os
from concurrent import futures
from pathlib import Path
from typing import List, Optional
from databricks.sdk.core import Config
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

def make_proxy_session_metadata(context):
    metadata = context.invocation_metadata()
    
    cluster_id = None
    session_id = None
    
    for key, value in metadata:
        if key == 'x-databricks-cluster-id':
            cluster_id = value
        elif key == 'x-databricks-session-id':
            session_id = value

    if not cluster_id and not session_id:
        raise ValueError("Cluster ID or session ID is required")

    if session_id:
        return [('x-databricks-session-id', session_id)]
    else:
        return [('x-databricks-cluster-id', cluster_id)]


class DatabricksConnectProxyServicer(pb2_grpc.SparkConnectServiceServicer):
    """A gRPC servicer that proxies requests to the Spark Connect server."""

    def __init__(self, stub):
        self.stub = stub

    def ExecutePlan(self, request, context):
        try:
            metadata = make_proxy_session_metadata(context)
            for response in self.stub.ExecutePlan(request=request, metadata=metadata):
                yield response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def AnalyzePlan(self, request, context):
        try:
            metadata = make_proxy_session_metadata(context)
            response = self.stub.AnalyzePlan(request=request, metadata=metadata)
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def Config(self, request, context):
        try:
            metadata = make_proxy_session_metadata(context)
            response = self.stub.Config(request=request, metadata=metadata)
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def AddArtifacts(self, request, context):
        try:
            metadata = make_proxy_session_metadata(context)
            response = self.stub.AddArtifacts(request=request, metadata=metadata)
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def ArtifactStatus(self, request, context):
        try:
            metadata = make_proxy_session_metadata(context)
            response = self.stub.ArtifactStatus(request=request, metadata=metadata)
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def Interrupt(self, request, context):
        try:
            metadata = make_proxy_session_metadata(context)
            response = self.stub.Interrupt(request=request, metadata=metadata)
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def ReattachExecute(self, request, context):
        try:
            metadata = make_proxy_session_metadata(context)
            for response in self.stub.ReattachExecute(request=request, metadata=metadata):
                yield response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def ReleaseExecute(self, request, context):
        try:
            metadata = make_proxy_session_metadata(context)
            response = self.stub.ReleaseExecute(request=request, metadata=metadata)
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def ReleaseSession(self, request, context):
        try:
            metadata = make_proxy_session_metadata(context)
            response = self.stub.ReleaseSession(request=request, metadata=metadata)
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())

    def FetchErrorDetails(self, request, context):
        try:
            metadata = make_proxy_session_metadata(context)
            response = self.stub.FetchErrorDetails(request=request, metadata=metadata)
            return response
        except grpc.RpcError as e:
            context.abort(e.code(), e.details())


def get_all_methods(servicer_class: type):
    """Get all methods of SparkConnectServiceServicer class"""
    import inspect
    # Get all methods from the class
    methods = []
    for name, method in inspect.getmembers(servicer_class, predicate=inspect.isfunction):
        # Skip private methods
        if not name.startswith('_'):
            methods.append(name)
    
    return sorted(methods)
    

def serve(
        spark_connect_server_url: str,
        port: int,
        wait: bool,
        databricks_backend_config: Config = None,
        tls: Optional[List[str]] = None,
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
    channel_builder = DatabricksChannelBuilder(
        config=databricks_backend_config,
        user_agent="databricks-connect-proxy")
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
    config = Config(
            host="<host here>",
            token="<token here>",
            # cluster_id="<cluster id here>" # none for no serverless
        )
    serve(
        version=False,
        spark_connect_server_url="0.0.0.0",
        port=port,
        databricks_backend_config=config,
        wait=True,
    )
