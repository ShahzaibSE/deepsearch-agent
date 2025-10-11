# src/telemetry/tracing.py
"""
Unified tracing and observability module integrating multiple providers
"""

import logging
from typing import Optional, Dict, Any
from functools import wraps
from contextlib import contextmanager

from config.langfuse_config import get_langfuse_manager, observe, langfuse_context
from config.settings import settings

logger = logging.getLogger(__name__)


class TracingManager:
    """
    Unified tracing manager that coordinates multiple observability providers.
    
    Currently supports:
    - Langfuse (LLM observability)
    - Custom logging
    
    Can be extended to support:
    - OpenTelemetry
    - DataDog
    - New Relic
    """
    
    def __init__(self):
        self.langfuse = get_langfuse_manager()
        logger.info(f"TracingManager initialized. Langfuse enabled: {self.langfuse.is_enabled}")
    
    @contextmanager
    def trace_agent_execution(
        self,
        agent_name: str,
        task: str,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """
        Trace agent execution with comprehensive metadata.
        
        Usage:
            with tracing.trace_agent_execution("orchestrator", "analyze_project"):
                # Agent execution code
                pass
        
        Args:
            agent_name: Name of the agent being executed
            task: Task description
            user_id: Optional user identifier
            session_id: Optional session identifier
            metadata: Optional additional metadata
        """
        trace_name = f"agent_execution_{agent_name}"
        trace_metadata = {
            "agent_name": agent_name,
            "task": task,
            "environment": settings.ENV_NAME,
            **(metadata or {})
        }
        
        logger.info(f"🔍 Starting trace: {trace_name}")
        
        with self.langfuse.trace(
            name=trace_name,
            user_id=user_id,
            session_id=session_id,
            metadata=trace_metadata,
            tags=[agent_name, "agent_execution"],
        ) as trace:
            try:
                yield trace
                logger.info(f"✅ Trace completed: {trace_name}")
            except Exception as e:
                logger.error(f"❌ Trace failed: {trace_name} - {e}")
                raise
    
    @contextmanager
    def trace_pipeline(
        self,
        pipeline_name: str,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """
        Trace entire pipeline execution.
        
        Usage:
            with tracing.trace_pipeline("project_analysis_pipeline"):
                # Pipeline execution code
                pass
        
        Args:
            pipeline_name: Name of the pipeline
            user_id: Optional user identifier
            session_id: Optional session identifier
            metadata: Optional additional metadata
        """
        trace_metadata = {
            "pipeline_name": pipeline_name,
            "environment": settings.ENV_NAME,
            **(metadata or {})
        }
        
        logger.info(f"🚀 Starting pipeline trace: {pipeline_name}")
        
        with self.langfuse.trace(
            name=f"pipeline_{pipeline_name}",
            user_id=user_id,
            session_id=session_id,
            metadata=trace_metadata,
            tags=[pipeline_name, "pipeline"],
        ) as trace:
            try:
                yield trace
                logger.info(f"✅ Pipeline trace completed: {pipeline_name}")
            except Exception as e:
                logger.error(f"❌ Pipeline trace failed: {pipeline_name} - {e}")
                raise
    
    def flush(self) -> None:
        """Flush all pending traces."""
        self.langfuse.flush()
    
    def shutdown(self) -> None:
        """Shutdown tracing and flush remaining traces."""
        self.langfuse.shutdown()


# Singleton instance
_tracing_manager: Optional[TracingManager] = None


def get_tracing_manager() -> TracingManager:
    """Get singleton tracing manager instance."""
    global _tracing_manager
    if _tracing_manager is None:
        _tracing_manager = TracingManager()
    return _tracing_manager


# Convenience function for decorator usage
def trace_agent(agent_name: str):
    """
    Decorator to automatically trace agent methods.
    
    Usage:
        @trace_agent("orchestrator")
        async def execute_task(self, task: str):
            # Agent logic
            pass
    
    Args:
        agent_name: Name of the agent
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            tracing = get_tracing_manager()
            task_name = func.__name__
            
            with tracing.trace_agent_execution(
                agent_name=agent_name,
                task=task_name,
                metadata={"function": func.__name__}
            ):
                return await func(*args, **kwargs)
        
        return wrapper
    return decorator


__all__ = [
    "TracingManager",
    "get_tracing_manager",
    "trace_agent",
    "observe",  # Re-export Langfuse decorator
    "langfuse_context",  # Re-export Langfuse context
]

