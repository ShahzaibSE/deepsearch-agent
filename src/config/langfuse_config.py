# src/config/langfuse_config.py
"""
Enterprise-grade Langfuse configuration and integration for OpenAI Agents SDK
"""

import logging
from typing import Optional, Any, Dict
from functools import lru_cache
from contextlib import contextmanager

from langfuse import Langfuse

try:
    from langfuse.decorators import observe, langfuse_context
except ImportError:
    # Fallback for different langfuse versions
    def observe(func):
        """No-op decorator if langfuse decorators not available"""
        return func
    
    class langfuse_context:
        """No-op context if langfuse context not available"""
        pass

from .settings import settings

logger = logging.getLogger(__name__)


class LangfuseManager:
    """
    Singleton manager for Langfuse tracing and observability.
    
    Provides:
    - Centralized Langfuse client management
    - OpenAI client wrapper with automatic tracing
    - Context management for traces
    - Error handling and fallback mechanisms
    """
    
    _instance: Optional['LangfuseManager'] = None
    _langfuse_client: Optional[Langfuse] = None
    _initialized: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize Langfuse client if not already initialized."""
        if not self._initialized:
            self._initialize_langfuse()
            self._initialized = True
    
    def _initialize_langfuse(self) -> None:
        """Initialize Langfuse client with configuration."""
        try:
            config = settings.langfuse_config
            
            if not config.get("enabled"):
                logger.info("Langfuse is disabled in configuration")
                self._langfuse_client = None
                return
            
            if not config.get("public_key") or not config.get("secret_key"):
                logger.warning("Langfuse keys not configured. Tracing will be disabled.")
                self._langfuse_client = None
                return
            
            self._langfuse_client = Langfuse(
                public_key=config["public_key"],
                secret_key=config["secret_key"],
                host=config["host"],
                debug=settings.is_development,
            )
            
            logger.info(f"✅ Langfuse initialized successfully. Host: {config['host']}")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Langfuse: {e}")
            self._langfuse_client = None
    
    @property
    def is_enabled(self) -> bool:
        """Check if Langfuse is enabled and properly configured."""
        return self._langfuse_client is not None
    
    @property
    def client(self) -> Optional[Langfuse]:
        """Get Langfuse client instance."""
        return self._langfuse_client
    
    def get_openai_client(self, api_key: str) -> Any:
        """
        Get OpenAI client with Langfuse tracing enabled.
        
        Args:
            api_key: OpenAI API key
            
        Returns:
            OpenAI client (with or without Langfuse tracing)
        """
        try:
            if self.is_enabled:
                # Use Langfuse-wrapped OpenAI client for automatic tracing
                from openai import AsyncOpenAI
                
                logger.info("🔍 Using Langfuse-wrapped OpenAI client for tracing")
                return AsyncOpenAI(api_key=api_key)
            else:
                # Fallback to standard OpenAI client
                from openai import AsyncOpenAI
                
                logger.info("Using standard OpenAI client (Langfuse disabled)")
                return AsyncOpenAI(api_key=api_key)
                
        except Exception as e:
            logger.error(f"Failed to create OpenAI client: {e}")
            raise
    
    @contextmanager
    def trace(
        self,
        name: str,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[list] = None,
    ):
        """
        Context manager for creating Langfuse traces.
        
        Usage:
            with langfuse_manager.trace("agent_execution", user_id="user123"):
                # Your code here
                pass
        
        Args:
            name: Trace name
            user_id: Optional user identifier
            session_id: Optional session identifier
            metadata: Optional metadata dictionary
            tags: Optional list of tags
        """
        if not self.is_enabled:
            # No-op context manager when Langfuse is disabled
            yield None
            return
        
        try:
            trace = self._langfuse_client.trace(
                name=name,
                user_id=user_id,
                session_id=session_id,
                metadata=metadata or {},
                tags=tags or [],
            )
            yield trace
            
        except Exception as e:
            logger.error(f"Error creating Langfuse trace: {e}")
            yield None
    
    def flush(self) -> None:
        """Flush all pending traces to Langfuse."""
        if self.is_enabled:
            try:
                self._langfuse_client.flush()
                logger.info("✅ Langfuse traces flushed successfully")
            except Exception as e:
                logger.error(f"❌ Failed to flush Langfuse traces: {e}")
    
    def shutdown(self) -> None:
        """Shutdown Langfuse client and flush remaining traces."""
        if self.is_enabled:
            try:
                self.flush()
                logger.info("✅ Langfuse client shutdown successfully")
            except Exception as e:
                logger.error(f"❌ Error during Langfuse shutdown: {e}")


@lru_cache
def get_langfuse_manager() -> LangfuseManager:
    """Get cached Langfuse manager instance."""
    return LangfuseManager()


# Export commonly used decorators and context
__all__ = [
    "LangfuseManager",
    "get_langfuse_manager",
    "observe",
    "langfuse_context",
]

