"""CustomBase repository interface"""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional, Dict, Any

ModelType = TypeVar("ModelType")


class BaseRepository(ABC, Generic[ModelType]):
    """Abstract base repository"""
    
    @abstractmethod
    async def create(self, obj_in: Dict[str, Any]) -> ModelType:
        """Create a new object"""
        pass
    
    @abstractmethod
    async def get(self, id: int) -> Optional[ModelType]:
        """Get object by ID"""
        pass
    
    @abstractmethod
    async def get_multi(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        """Get multiple objects with pagination"""
        pass
    
    @abstractmethod
    async def update(self, id: int, obj_in: Dict[str, Any]) -> Optional[ModelType]:
        """Update object by ID"""
        pass
    
    @abstractmethod
    async def delete(self, id: int) -> bool:
        """Delete object by ID"""
        pass
    
    @abstractmethod
    async def get_by_field(self, field: str, value: Any) -> Optional[ModelType]:
        """Get object by specific field"""
        pass
