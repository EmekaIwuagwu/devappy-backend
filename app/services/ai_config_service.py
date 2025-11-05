"""AI Configuration service"""

from sqlalchemy.orm import Session
from app.models.ai_config import AIConfiguration
from app.schemas.ai_config import AIConfigCreate, AIConfigUpdate
from app.core.exceptions import NotFoundException
from typing import Optional


class AIConfigService:
    """AI Configuration service"""

    @staticmethod
    def get_user_config(db: Session, user_id: str) -> Optional[AIConfiguration]:
        """Get user's AI configuration"""
        return db.query(AIConfiguration).filter(
            AIConfiguration.user_id == user_id
        ).first()

    @staticmethod
    def create_config(
        db: Session,
        user_id: str,
        config_data: AIConfigCreate
    ) -> AIConfiguration:
        """Create AI configuration"""
        # Check if config already exists
        existing_config = AIConfigService.get_user_config(db, user_id)
        if existing_config:
            # Update existing config
            return AIConfigService.update_config(db, str(existing_config.id), user_id, AIConfigUpdate(**config_data.model_dump()))

        config = AIConfiguration(
            user_id=user_id,
            **config_data.model_dump()
        )

        db.add(config)
        db.commit()
        db.refresh(config)

        return config

    @staticmethod
    def update_config(
        db: Session,
        config_id: str,
        user_id: str,
        update_data: AIConfigUpdate
    ) -> AIConfiguration:
        """Update AI configuration"""
        config = db.query(AIConfiguration).filter(
            AIConfiguration.id == config_id,
            AIConfiguration.user_id == user_id
        ).first()

        if not config:
            raise NotFoundException(message="AI configuration not found")

        update_dict = update_data.model_dump(exclude_unset=True)

        for field, value in update_dict.items():
            setattr(config, field, value)

        db.commit()
        db.refresh(config)

        return config

    @staticmethod
    def delete_config(db: Session, config_id: str, user_id: str):
        """Delete AI configuration"""
        config = db.query(AIConfiguration).filter(
            AIConfiguration.id == config_id,
            AIConfiguration.user_id == user_id
        ).first()

        if not config:
            raise NotFoundException(message="AI configuration not found")

        db.delete(config)
        db.commit()
