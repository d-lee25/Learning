from fastapi import FastAPI, Request
from elasticapm.contrib.starlette import ElasticAPM, make_apm_client
import elasticapm
import logging
import time
import asyncio
import requests
import uuid
import psutil
from typing import Dict, Any, Optional, Callable, Union
from functools import wraps
from .config import get_settings


settings = get_settings()
# Initialize logging

logger = logging.getLogger(settings.logger_names.get("apm"))
logger.setLevel(settings.elastic_log_level)
handler = logging.StreamHandler()
handler.setFormatter(
    logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
)
logger.addHandler(handler)
logger.propagate = False


# Global APM client instance
_APM_CLIENT = None


class APMUtil:
    """Utility class for Elastic APM functionality"""

    def __init__(self, client=None, enabled=False):
        """Initialize the APM utility"""
        self.client = client
        self.enabled = enabled and client is not None

    # ============ Transaction Management ============
    def start_transaction(
        self, name: str, transaction_type: str = "custom"
    ) -> Optional[Any]:
        """Start a custom transaction ONLY for non-HTTP operations"""
        if not self.enabled or not self.client:
            return None

        # Check if we're already in a transaction
        current_transaction = elasticapm.get_transaction_id()
        if current_transaction:
            logger.debug(f"Not starting transaction {name} - already in a transaction")
            return None

        try:
            transaction = self.client.begin_transaction(transaction_type)
            self.client.name_transaction(name)
            logger.debug(f"Started transaction: {name} ({transaction_type})")
            return transaction
        except Exception as e:
            logger.error(f"Failed to start transaction {name}: {str(e)}")
            return None

    def end_transaction(
        self, result: Optional[str] = None, status_code: Optional[int] = None
    ) -> None:
        """End the current transaction ONLY if we started it manually"""
        if not self.enabled or not self.client:
            return

        # Only end if we have a transaction
        transaction = elasticapm.get_transaction_id()
        if not transaction:
            return

        try:
            if status_code:
                self.client.set_transaction_result(f"HTTP {status_code}")
            elif result:
                self.client.set_transaction_result(result)
            self.client.end_transaction()
            logger.debug("Ended transaction")
        except Exception as e:
            logger.error(f"Failed to end transaction: {str(e)}")

    # ============ Span Decorator ============
    def span(
        self,
        name: str,
        span_type: str = "app",
        span_subtype: Optional[str] = None,
        skip_if_disabled: bool = True,
    ) -> Callable:
        """Decorator to create custom spans for functions"""

        def decorator(func: Callable) -> Callable:
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                if not self.enabled and skip_if_disabled:
                    return await func(*args, **kwargs)

                with elasticapm.capture_span(
                    name, span_type=span_type, span_subtype=span_subtype
                ):
                    logger.debug(f"Starting span: {name} ({span_type})")
                    start_time = time.time()
                    try:
                        result = await func(*args, **kwargs)
                        duration = time.time() - start_time
                        logger.debug(f"Completed span: {name} in {duration:.4f}s")
                        return result
                    except Exception as e:
                        if self.enabled and self.client:
                            self.client.capture_exception()
                        logger.error(f"Error in span {name}: {str(e)}")
                        raise e

            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                if not self.enabled and skip_if_disabled:
                    return func(*args, **kwargs)

                with elasticapm.capture_span(
                    name, span_type=span_type, span_subtype=span_subtype
                ):
                    logger.debug(f"Starting span: {name} ({span_type})")
                    start_time = time.time()
                    try:
                        result = func(*args, **kwargs)
                        duration = time.time() - start_time
                        logger.debug(f"Completed span: {name} in {duration:.4f}s")
                        return result
                    except Exception as e:
                        if self.enabled and self.client:
                            self.client.capture_exception()
                        logger.error(f"Error in span {name}: {str(e)}")
                        raise e

            return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper

        return decorator

    # ============ Context Management ============
    def set_user_context(
        self,
        user_id: str,
        username: Optional[str] = None,
        email: Optional[str] = None,
        extra: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Set user context for the current transaction"""
        if not self.enabled:
            return

        # Don't set user context if there's no active transaction
        if not elasticapm.get_transaction_id():
            logger.debug("Not setting user context - no active transaction")
            return

        try:
            user_context = {"user_id": user_id}

            if username:
                user_context["username"] = username
            if email:
                user_context["email"] = email
            if extra:
                user_context.update(extra)

            elasticapm.set_user_context(**user_context)
            logger.debug(f"Set user context for user ID: {user_id}")
        except Exception as e:
            logger.error(f"Failed to set user context: {str(e)}")

    def set_custom_context(self, context: Dict[str, Any]) -> None:
        """Set custom context for the current transaction"""
        if not self.enabled:
            return

        # Don't set custom context if there's no active transaction
        if not elasticapm.get_transaction_id():
            logger.debug("Not setting custom context - no active transaction")
            return

        try:
            elasticapm.set_custom_context(context)
            logger.debug(f"Context: {context if context else None}")
        except Exception as e:
            logger.error(f"Failed to set custom context: {str(e)}")

    def set_label(self, key: str, value: Union[str, bool, int, float]) -> None:
        """Set a label for the current transaction"""
        if not self.enabled:
            return

        # Don't set label if there's no active transaction
        if not elasticapm.get_transaction_id():
            logger.debug("Not setting label - no active transaction")
            return

        try:
            elasticapm.label(**{key: value})
            logger.debug(f"Set label: {key}={value}")
        except Exception as e:
            logger.error(f"Failed to set label: {str(e)}")

    # ============ Error Tracking ============
    def capture_exception(self, exc_info=None) -> Optional[str]:
        """Capture an exception"""
        if not self.enabled or not self.client:
            return None

        try:
            # Use client method, not global function
            error_id = self.client.capture_exception(exc_info=exc_info)
            logger.debug(f"Captured exception with ID: {error_id}")
            return error_id
        except Exception as e:
            logger.error(f"Failed to capture exception: {str(e)}")
            return None

    def capture_message(self, message: str, level: str = "error") -> Optional[str]:
        """Capture a message"""
        if not self.enabled or not self.client:
            return None

        try:
            # Use client method, not global function
            message_id = self.client.capture_message(message, level=level)
            logger.debug(f"Captured message with ID: {message_id}")
            return message_id
        except Exception as e:
            logger.error(f"Failed to capture message: {str(e)}")
            return None

    # ============ External API Calls ============
    def make_api_call(
        self,
        url: str,
        method: str = "GET",
        headers: Optional[Dict[str, str]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        timeout: int = 10,
    ) -> requests.Response:
        """Make an external API call with APM tracking"""
        if not headers:
            headers = {}

        # Add distributed tracing headers if we have a transaction
        if self.enabled and elasticapm.get_transaction_id():
            try:
                trace_headers = elasticapm.get_trace_parent_header()
                headers.update(trace_headers)
            except Exception as e:
                logger.error(f"Failed to add tracing headers: {str(e)}")

        with elasticapm.capture_span(
            name=f"External API: {method} {url}",
            span_type="external",
            span_subtype="http",
            labels={"url": url, "method": method},
        ):
            try:
                start_time = time.time()
                response = requests.request(
                    method=method,
                    url=url,
                    headers=headers,
                    json=json_data,
                    params=params,
                    timeout=timeout,
                )
                duration = time.time() - start_time

                # Add context to current transaction if one exists
                if self.enabled and elasticapm.get_transaction_id():
                    self.set_custom_context(
                        {
                            "external_api": {
                                "url": url,
                                "method": method,
                                "status_code": response.status_code,
                                "duration": duration,
                            }
                        }
                    )

                return response
            except Exception as e:
                if self.enabled and self.client:
                    self.client.capture_exception()
                logger.error(f"API call error: {str(e)}")
                raise e

    # ============ Distributed Tracing ============
    def get_trace_headers(self) -> Dict[str, str]:
        """Get trace headers for distributed tracing"""
        if not self.enabled or not elasticapm.get_transaction_id():
            return {}

        try:
            return elasticapm.get_trace_parent_header()
        except Exception as e:
            logger.error(f"Failed to get trace headers: {str(e)}")
            return {}

    # ============ Resource Utilization ============
    def track_resource_utilization(self) -> None:
        """Track system resource utilization"""
        if not self.enabled:
            return

        try:
            # We'll just log resource utilization instead of using metrics
            cpu_percent = psutil.cpu_percent(interval=None)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage("/")

            # Add custom context with resource info
            if elasticapm.get_transaction_id():
                self.set_custom_context(
                    {
                        "system_resources": {
                            "cpu_percent": cpu_percent,
                            "memory_percent": memory.percent,
                            "disk_percent": disk.percent,
                        }
                    }
                )

            logger.debug(
                f"Resource utilization - CPU: {cpu_percent}%, Memory: {memory.percent}%, Disk: {disk.percent}%"
            )
        except Exception as e:
            logger.error(f"Failed to track resource utilization: {str(e)}")


# ============ FastAPI Middleware ============
def create_apm_middleware(apm_util: APMUtil):
    """Create APM middleware for FastAPI"""

    async def apm_middleware(request: Request, call_next):
        """Middleware to track requests and add context"""
        # Skip middleware processing if APM is disabled
        if not apm_util.enabled:
            return await call_next(request)

        # Generate request ID
        request_id = str(uuid.uuid4())
        start_time = time.time()

        # Track resource utilization
        apm_util.track_resource_utilization()

        # Set custom context (middleware has already created the transaction)
        if elasticapm.get_transaction_id():
            elasticapm.set_custom_context(
                {
                    "request_id": request_id,
                    "user_agent": request.headers.get("user-agent", "unknown"),
                }
            )

        # Add user context if available
        user_id = request.headers.get("X-User-ID")
        if user_id and elasticapm.get_transaction_id():
            elasticapm.set_user_context(
                user_id=user_id,
                username=request.headers.get("X-Username", user_id),
                email=request.headers.get("X-User-Email", f"{user_id}@example.com"),
            )

        try:
            # Execute request
            response = await call_next(request)

            # Record metrics
            duration = time.time() - start_time
            status_code = response.status_code

            # Log request completion
            logger.info(
                f"Request completed: {request.method} {request.url.path} - {status_code} in {duration:.4f}s",
                extra={
                    "request_id": request_id,
                    "duration": duration,
                    "status_code": status_code,
                    "method": request.method,
                    "path": request.url.path,
                },
            )

            return response
        except Exception as e:
            # Capture exception
            if apm_util.enabled and apm_util.client:
                apm_util.client.capture_exception()

            logger.error(
                f"Request error: {request.method} {request.url.path} - {str(e)}",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "error": str(e),
                },
                exc_info=True,
            )

            raise e

    return apm_middleware


# ============ Check if middleware is already added ============
def has_apm_middleware(app: FastAPI) -> bool:
    """Check if APM middleware is already added to the app"""
    for middleware in app.user_middleware:
        if hasattr(middleware, "cls") and middleware.cls == ElasticAPM:
            return True
    return False


# ============ Setup APM Function ============
def setup_apm(
    app: FastAPI,
    enabled: bool = False,
    service_name: str = "FastAPI APM",
    server_url: str = "http://localhost:8200",
    environment: str = "development",
    secret_token: str = "",
    sample_rate: float = 1.0,
    additional_config: Optional[Dict[str, Any]] = None,
) -> APMUtil:
    """
    Set up Elastic APM for a FastAPI application
    """
    global _APM_CLIENT

    # Set up logging integration
    # setup_apm_logging("language_id APM Logger")

    # Return early if APM is disabled
    if not enabled:
        logger.info("Elastic APM is disabled")
        return APMUtil(enabled=False)

    # Check if already initialized
    if _APM_CLIENT is not None:
        logger.warning("Elastic APM is already initialized - reusing existing client")
        return APMUtil(client=_APM_CLIENT, enabled=True)

    try:
        # Basic configuration
        config = {
            "SERVICE_NAME": service_name,
            "SERVER_URL": server_url,
            "ENVIRONMENT": environment,
            "SECRET_TOKEN": secret_token,
            "TRANSACTION_SAMPLE_RATE": sample_rate,
            "CAPTURE_BODY": "errors",  # Only capture request bodies for errors
            "CAPTURE_HEADERS": True,
            "METRICS_INTERVAL": "15s",
            "CENTRAL_CONFIG": True,
            "CLOUD_PROVIDER": "auto",
            "DISTRIBUTED_TRACING_ORIGINS": ["*"],
            "DEBUG": False,  # Enable debug mode for verbose logging
        }

        # Add additional configuration if provided
        if additional_config:
            config.update(additional_config)

        logger.info(f"Initializing APM client with config: {config}")

        # Initialize APM client
        apm_client = make_apm_client(config)
        _APM_CLIENT = apm_client

        # Add APM middleware to FastAPI ONLY if not already added
        if not has_apm_middleware(app):
            logger.debug("Adding ElasticAPM middleware")
            app.add_middleware(ElasticAPM, client=apm_client)
        else:
            logger.warning("ElasticAPM middleware already exists in FastAPI app")

        # Create the APM utility
        apm_util = APMUtil(client=apm_client, enabled=True)

        # Add custom middleware for additional context
        if not has_apm_middleware(app):
            app.middleware("http")(create_apm_middleware(apm_util))

        logger.info(f"Elastic APM initialized successfully for service: {service_name}")

        return apm_util

    except Exception as e:
        logger.exception(f"Failed to initialize Elastic APM: {str(e)}")
        return APMUtil(enabled=False)


def setup_apm_logging(service_name: str) -> None:
    """Set up logging integration with APM for log correlation"""
    try:
        from elasticapm.handlers.logging import LoggingHandler

        # Configure root logger format for APM correlation
        apm_logger = logging.getLogger("apm-logger")
        apm_logger.propagate = False
        apm_logger.setLevel = logging.INFO
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - "
            "[trace.id=%(elasticapm_trace_id)s span.id=%(elasticapm_span_id)s] - %(message)s"
        )

        # Add Elastic APM handler for log correlation
        apm_handler = LoggingHandler(service_name=service_name)
        apm_handler.setFormatter(formatter)
        apm_logger.addHandler(apm_handler)

        logger.info("APM logging integration set up successfully")
    except Exception as e:
        logger.error(f"Failed to set up APM logging integration: {str(e)}")
