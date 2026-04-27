"""
Application Insights Telemetry Configuration for Incident Management System

Provides OpenTelemetry instrumentation for FastAPI application with:
- Automatic request/response tracking
- Database query tracing
- Custom business metrics
- Exception tracking
"""

import os
import logging
from typing import Optional

# OpenTelemetry and Azure Monitor imports are optional to allow running a
# lightweight development environment without installing the full telemetry
# stack. When unavailable, TelemetryService becomes a no-op implementation.
try:
    from azure.monitor.opentelemetry import configure_azure_monitor
    from opentelemetry import trace, metrics
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
    from opentelemetry.instrumentation.requests import RequestsInstrumentor
    _TELEMETRY_AVAILABLE = True
except Exception:
    configure_azure_monitor = None
    trace = None
    metrics = None
    FastAPIInstrumentor = None
    SQLAlchemyInstrumentor = None
    RequestsInstrumentor = None
    _TELEMETRY_AVAILABLE = False


logger = logging.getLogger(__name__)


class TelemetryService:
    """Initialize and manage OpenTelemetry instrumentation"""
    
    _initialized = False
    _tracer: Optional[object] = None
    _meter: Optional[object] = None
    
    @classmethod
    def initialize(cls):
        """Initialize Azure Monitor OpenTelemetry instrumentation"""
        if cls._initialized:
            logger.info("Telemetry already initialized")
            return
        
        connection_string = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
        if not connection_string:
            logger.warning(
                "APPLICATIONINSIGHTS_CONNECTION_STRING not set. "
                "Telemetry will not be enabled. "
                "Set this environment variable to enable Application Insights monitoring."
            )
            return
        if not _TELEMETRY_AVAILABLE:
            logger.warning("Telemetry packages not installed; running with no-op telemetry")
            return

        try:
            # Configure Azure Monitor with the connection string
            configure_azure_monitor(connection_string=connection_string)

            # Get tracer and meter for custom metrics
            cls._tracer = trace.get_tracer(__name__)
            cls._meter = metrics.get_meter(__name__)

            # Instrument FastAPI
            FastAPIInstrumentor.instrument()

            # Instrument SQLAlchemy for database tracing
            SQLAlchemyInstrumentor.instrument()

            # Instrument requests library
            RequestsInstrumentor.instrument()

            cls._initialized = True
            logger.info("✓ Azure Monitor OpenTelemetry initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize telemetry: {e}", exc_info=True)
    
    @classmethod
    def get_tracer(cls):
        """Get the OpenTelemetry tracer"""
        if not cls._initialized:
            cls.initialize()
        return cls._tracer
    
    @classmethod
    def get_meter(cls):
        """Get the OpenTelemetry meter for custom metrics"""
        if not cls._initialized:
            cls.initialize()
        return cls._meter
    
    @classmethod
    def track_incident_analysis(cls, incident_id: str, severity: str, duration_ms: float):
        """Track incident analysis event"""
        if not cls._initialized:
            return
        
        try:
            tracer = cls.get_tracer()
            with tracer.start_as_current_span("incident_analysis") as span:
                span.set_attribute("incident.id", incident_id)
                span.set_attribute("incident.severity", severity)
                span.set_attribute("duration_ms", duration_ms)
                logger.info(f"Tracked incident analysis: {incident_id} ({severity})")
        except Exception as e:
            logger.error(f"Error tracking incident analysis: {e}")
    
    @classmethod
    def track_notification_sent(cls, incident_id: str, notification_type: str, success: bool):
        """Track notification delivery"""
        if not cls._initialized:
            return
        
        try:
            tracer = cls.get_tracer()
            with tracer.start_as_current_span("notification_sent") as span:
                span.set_attribute("incident.id", incident_id)
                span.set_attribute("notification.type", notification_type)
                span.set_attribute("notification.success", success)
                logger.info(f"Tracked {notification_type} notification for incident {incident_id}")
        except Exception as e:
            logger.error(f"Error tracking notification: {e}")
    
    @classmethod
    def track_ai_agent_execution(cls, incident_count: int, duration_ms: float, error: Optional[str] = None):
        """Track AI agent workflow execution"""
        if not cls._initialized:
            return
        
        try:
            tracer = cls.get_tracer()
            with tracer.start_as_current_span("ai_agent_workflow") as span:
                span.set_attribute("incident.count", incident_count)
                span.set_attribute("duration_ms", duration_ms)
                if error:
                    span.set_attribute("error", error)
                    span.set_status(trace.Status(trace.StatusCode.ERROR))
                logger.info(f"Tracked AI agent workflow: {incident_count} incidents processed")
        except Exception as e:
            logger.error(f"Error tracking agent workflow: {e}")
    
    @classmethod
    def track_exception(cls, exception: Exception, context: Optional[dict] = None):
        """Track exceptions with context"""
        if not cls._initialized:
            return
        
        try:
            tracer = cls.get_tracer()
            with tracer.start_as_current_span("exception") as span:
                span.set_attribute("exception.type", type(exception).__name__)
                span.set_attribute("exception.message", str(exception))
                if context:
                    for key, value in context.items():
                        span.set_attribute(f"context.{key}", str(value))
                span.set_status(trace.Status(trace.StatusCode.ERROR))
                logger.error(f"Tracked exception: {exception}", exc_info=True)
        except Exception as e:
            logger.error(f"Error tracking exception: {e}")
