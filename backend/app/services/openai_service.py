"""OpenAI service for LLM interactions."""
from openai import AsyncOpenAI
from app.config import get_settings
from typing import List, Dict, Any
from core.langfuse_client import langfuse, log_generation

settings = get_settings()

client = AsyncOpenAI(api_key=settings.openai_api_key)


class OpenAIService:
    """OpenAI service wrapper."""
    
    @staticmethod
    async def chat_completion(
        messages: List[Dict[str, str]],
        model: str = "chatgpt-4o-latest",
        temperature: float = 0.7,
        max_tokens: int = 4000
    ) -> str:
        """Call OpenAI chat completion with Langfuse tracing."""
        
        # Create trace
        trace = langfuse.trace(name="chat_completion")
        
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            result = response.choices[0].message.content
            tokens_used = response.usage.total_tokens if response.usage else None
            
            # Log to Langfuse
            log_generation(
                name="chat_completion",
                model=model,
                input_data=str(messages),
                output_data=result,
                metadata={
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
                tokens_used=tokens_used
            )
            
            trace.update(
                output=result[:500],
                metadata={"tokens": tokens_used}
            )
            
            return result
            
        except Exception as e:
            trace.update(
                level="ERROR",
                status_message=str(e)
            )
            raise
        finally:
            langfuse.flush()
    
    @staticmethod
    async def create_embedding(text: str, model: str = "text-embedding-3-small") -> List[float]:
        """Create embedding with Langfuse tracing."""
        
        trace = langfuse.trace(name="create_embedding")
        
        try:
            response = await client.embeddings.create(
                model=model,
                input=text
            )
            
            embedding = response.data[0].embedding
            tokens_used = response.usage.total_tokens if response.usage else None
            
            # Log to Langfuse
            log_generation(
                name="create_embedding",
                model=model,
                input_data=text[:200],
                output_data=f"Vector of length {len(embedding)}",
                metadata={"embedding_model": model},
                tokens_used=tokens_used
            )
            
            trace.update(
                output=f"Embedding created: {len(embedding)} dimensions",
                metadata={"tokens": tokens_used}
            )
            
            return embedding
            
        except Exception as e:
            trace.update(
                level="ERROR",
                status_message=str(e)
            )
            raise
        finally:
            langfuse.flush()
    
    @staticmethod
    async def create_embeddings_batch(texts: List[str], model: str = "text-embedding-3-small") -> List[List[float]]:
        """Create embeddings in batch with Langfuse tracing."""
        
        trace = langfuse.trace(
            name="create_embeddings_batch",
            metadata={"batch_size": len(texts)}
        )
        
        try:
            response = await client.embeddings.create(
                model=model,
                input=texts
            )
            
            embeddings = [item.embedding for item in response.data]
            tokens_used = response.usage.total_tokens if response.usage else None
            
            # Log to Langfuse
            log_generation(
                name="create_embeddings_batch",
                model=model,
                input_data=f"Batch of {len(texts)} texts",
                output_data=f"{len(embeddings)} embeddings created",
                metadata={
                    "embedding_model": model,
                    "batch_size": len(texts)
                },
                tokens_used=tokens_used
            )
            
            trace.update(
                output=f"Created {len(embeddings)} embeddings",
                metadata={"tokens": tokens_used}
            )
            
            return embeddings
            
        except Exception as e:
            trace.update(
                level="ERROR",
                status_message=str(e)
            )
            raise
        finally:
            langfuse.flush()
