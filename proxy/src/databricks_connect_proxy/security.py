import grpc


class BasicMetadataInterceptor(grpc.ServerInterceptor):
    """A gRPC interceptor that adds basic metadata to the request."""
    def intercept_service(self, continuation, handler_call_details):
        """Intercept the incoming request and adds basic metadata to the request."""
        metadata = dict(handler_call_details.invocation_metadata)
        print(f"BasicMetadataInterceptor metadata: {metadata}")
        return continuation(handler_call_details)
