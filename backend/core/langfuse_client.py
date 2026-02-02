"""Langfuse integration for observability."""
from langfuse import Langfuse
from functools import wraps
from typing import Callable, Any
import os
from app.config import get_settings

settings = get_settings()

# Initialize Langfuse client
langfuse = Langfuse(
    public_key=settings.langfuse_public_key,
    secret_key=settings.langfuse_secret_key,
    host=settings.langfuse_host,
)


def trace_openai_call(agent_name: str = "default"):
    """Decorator to trace OpenAI API calls with Langfuse."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            # Create a trace
            trace = langfuse.trace(
                name=f"{agent_name}_{func.__name__}",
                metadata={
                    "agent": agent_name,
                    "function": func.__name__,
                }
            )
            
            try:
                result = await func(*args, **kwargs)
                trace.update(output=str(result)[:1000])  # Limit output size
                return result
            except Exception as e:
                trace.update(
                    level="ERROR",
                    status_message=str(e)
                )
                raise
            finally:
                langfuse.flush()
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            # Create a trace
            trace = langfuse.trace(
                name=f"{agent_name}_{func.__name__}",
                metadata={
                    "agent": agent_name,
                    "function": func.__name__,
                }
            )
            
            try:
                result = func(*args, **kwargs)
                trace.update(output=str(result)[:1000])  # Limit output size
                return result
            except Exception as e:
                trace.update(
                    level="ERROR",
                    status_message=str(e)
                )
                raise
            finally:
                langfuse.flush()
        
        # Return appropriate wrapper based on function type
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


def log_generation(
    name: str,
    model: str,
    input_data: str,
    output_data: str,
    metadata: dict = None,
    tokens_used: int = None,
):
    """Log a generation to Langfuse."""
    generation = langfuse.generation(
        name=name,
        model=model,
        input=input_data,
        output=output_data,
        metadata=metadata or {},
    )
    
    if tokens_used:
        generation.update(usage={"total": tokens_used})
    
    langfuse.flush()
